"""Rephotograph the 4F hall with the project's current Renderer and World.

python3 -B Tests/Photo/retake.py --app KIX.app --scale both
Only the copied bundle's own Metal shader, cooked buffers and textures are used.
No game window, image warping, exposure normalization or per-image color matching.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
if __package__:
    from . import check
else:
    import check

HERE = Path(__file__).resolve().parent
ROOT = check.ROOT
WORK = ROOT/'build/photoaudit'
WIDTH,HEIGHT = check.WIDTH['nkh_6'],check.HEIGHT['nkh_6']
REGIONS = {
    'roof': (60,62,143,110),          # left exposed truss & liner
    'roof_right': (817,62,900,110),
    'membrane': (390,106,458,150),    # central diffuser, left of the suspension
    'front_left': (18,536,255,630),
    'front_center': (413,536,548,630),
    'front_right': (705,536,942,630),
    'hall': (0,506,960,640),          # composition differs here, not a material sample
}
REGION_LABELS = ('左侧屋架','右侧屋架','中央白膜','左侧前景','中部前景','右侧前景','下方全幅')
# Predefined half-widths of the pendant & shadow exclusion in 960px units.
# Use exactly the same exclusion for reference and every render. A membrane
# narrower than a mask cannot be measured and must not be clamped to its size.
MASK = {70:110,100:90,160:84,200:80,310:55}
THRESHOLDS = (180,195,205)


def compile_bundle(scratch, resources):
    """The real loader uses NSBundle.mainBundle, so give the test its own bundle."""
    contents = scratch/'KIXPhoto.app/Contents'
    executable = contents/'MacOS/KIXPhoto'
    executable.parent.mkdir(parents=True)
    target = contents/'Resources'
    target.mkdir()
    # APFS copy-on-write when available. No symlinks back to the shipped app.
    subprocess.run(['/bin/cp','-cR',str(resources)+'/',str(target)+'/'],check=True)
    packer=scratch/'kix-pack'
    subprocess.run(['xcrun','clang++','-std=c++20','-O3','-fobjc-arc','-I',ROOT/'Source',
                    ROOT/'Tools/Pack/main.mm','-framework','Foundation','-lcompression',
                    '-o',packer],check=True)
    if (target/'KIX.pack').is_file():
        subprocess.run([packer,'--extract',target/'KIX.pack','KIX.mesh',target/'KIX.mesh'],check=True)
    else:
        subprocess.run([packer,target,target/'KIX.pack'],check=True)
    info = dict(CFBundleIdentifier='local.kix.phototest',CFBundleExecutable=executable.name,
                CFBundlePackageType='APPL',LSBackgroundOnly=True)
    (contents/'Info.plist').write_bytes(plistlib.dumps(info))
    cmd = ['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-Wall','-Wextra',
           '-I',ROOT/'Source',HERE/'Retake.mm',ROOT/'Source/World/World.mm','-lcompression','-o',executable]
    for lib in ('AppKit','Metal','MetalKit','QuartzCore','CoreGraphics'):
        cmd += ['-framework',lib]
    subprocess.run(cmd,check=True,env=dict(os.environ,TMPDIR=str(scratch),
                                         CLANG_MODULE_CACHE_PATH=str(scratch/'cache')))
    return executable,target


def framing(camera, scale):
    # Native portrait frustum. frame() caps tan(FOVy/2) at .92 in this
    # aspect range. Verify the actual projection returned by Metal's caller.
    _,_,z,f,_,v = camera
    w,h = WIDTH*scale,round(2*.92*f*scale)
    top = round(h/2-v*scale)
    if z!=1.65 or w/h>.94 or top<0 or top+HEIGHT*scale>h:
        raise ValueError('The fitted image cannot be read from this native frustum')
    return w,h,top,HEIGHT*scale


def capture(executable, output, scale, fit):
    controls,checks,regressions,camera = fit
    cx,cy,cz,f,u,v = camera
    w,h,top,rows = framing(camera,scale)
    cmd = [executable,output,*map(str,(cx,cy,w,h,top,rows))]
    result = subprocess.run(cmd,check=True,stdout=subprocess.PIPE,text=True)
    meta = json.loads(next(l[7:] for l in result.stdout.splitlines() if l.startswith('RETAKE ')))
    actual = np.array([meta['fx'],meta['fy'],w/2,h/2-top])/scale
    if not meta['valid'] or meta['quality']!=2 or meta['frames']!=16 or meta['bias']!=0:
        raise ValueError(f'Unexpected renderer state {meta}')
    if np.max(np.abs(actual-[f,f,u,v]))>1.:
        raise ValueError(f'Native projection differs by more than one source pixel {actual}')
    # Deviations here are projected 3D point errors, not image feature
    # matches. Some far nodes can be occluded by the current counters.
    fx,fy,ux,vy = actual
    def residuals(points):
        return {name:float(np.linalg.norm([ux+fx*(x-cx)/(y-cy)-a,
                                           vy+fy*(cz-z)/(y-cy)-b]))
                for name,(x,y,z),(a,b) in points}
    meta.update(scale=scale,region=[0,top,w,rows],native_optics_1x=actual.tolist(),
                fit_xyz_f_u_v=list(map(float,camera)),control_px=residuals(controls),
                holdout_px=residuals(checks),diffuser_regression_px=residuals(regressions),
                lens_distortion='unknown, not corrected',
                metering='full frame before readback',simulation_time='fixed')
    return meta


def membrane_widths(luma,scale):
    """Evaluate central diffuser silhouettes in display pixels, never metres.

    Horizontal median removes thin ties. Locate both continuous edge crossings
    without the middle of the image, reject rows with no usable interior, then
    take the median over seven reference rows. The two extra thresholds test
    sensitivity to the brightness criterion, not statistical confidence.
    """
    widths,details = {},{}
    radius=2*scale
    for y,half in MASK.items():
        lo,hi=(WIDTH//2-half)*scale,(WIDTH//2+half)*scale
        band=luma[(y-3)*scale:(y+4)*scale]
        padded=np.pad(band,((0,0),(radius,radius)),mode='edge')
        windows=np.lib.stride_tricks.sliding_window_view(padded,2*radius+1,axis=1)
        lines=np.median(windows,axis=-1)
        spans={}
        detail={'excluded_x_1x':[lo/scale,hi/scale],'rows':len(lines),'samples':{}}
        for t in THRESHOLDS:
            marks=[]
            for row in lines:
                left=np.flatnonzero(row[:lo]<t)
                right=np.flatnonzero(row[hi:]<t)+hi
                if not len(left) or not len(right):
                    continue
                i,j=left[-1],right[0]
                if i>=lo-1 or j<=hi:
                    continue
                # Pixel centers are at i+0.5. Interpolate across the local
                # edge only. The original and the rendered image stay intact.
                a=i+.5+(t-row[i])/(row[i+1]-row[i])
                b=j+.5-(t-row[j])/(row[j-1]-row[j])
                marks.append((a/scale,b/scale,(b-a)/scale))
            sample={'valid_rows':len(marks)}
            if len(marks)>len(lines)/2:
                points=np.asarray(marks)
                left,right,span=np.median(points,axis=0)
                spread=np.percentile(points[:,2],[10,90])
                sample.update(left=float(left),right=float(right),width_p10_p90=spread.tolist())
                spans[str(t)]=float(span)
            detail['samples'][str(t)]=sample
        detail['complete']=len(spans)==len(THRESHOLDS)
        if detail['complete']:
            detail['threshold_range']=[min(spans.values()),max(spans.values())]
        widths[str(y)],details[str(y)]=spans,detail
    return widths,details


def measurements(image,scale):
    # Display-referred luma. The photo does not specify lens response or
    # exposure. Never interpret these as lux, physical luminance or albedo.
    rgb = np.asarray(image,dtype=np.float32)
    luma = .2126*rgb[:,:,0]+.7152*rgb[:,:,1]+.0722*rgb[:,:,2]
    regions = {}
    for name,bounds in REGIONS.items():
        x,y,r,b = [i*scale for i in bounds]
        regions[name] = dict(bounds_1x=bounds,
            rgb_median=np.median(rgb[y:b,x:r],axis=(0,1)).tolist(),
            luma_p10_p50_p90=np.percentile(luma[y:b,x:r],[10,50,90]).round(2).tolist())
    widths,details=membrane_widths(luma,scale)
    return dict(regions=regions,bright_span_1x=widths,width_details_1x=details)


def width_differences(meta):
    """Signed render-minus-photo width. Unmeasurable cases stay missing."""
    rows={}
    for y in map(str,MASK):
        a,b=[meta[k]['bright_span_1x'][y] for k in ('photo','render')]
        row={k:b[k]-a[k] for k in a if k in b}
        rows[y]=row
        if '195' not in row:
            print(f'  y={y} unavailable, no stable interior on both sides')
            continue
        spread=(f'[{min(row.values()):+.1f}, {max(row.values()):+.1f}]'
                if len(row)==len(THRESHOLDS) else 'partial')
        print(f"  y={y:>3}   photo {a['195']:.1f}   render {b['195']:.1f}   "
              f"delta {row['195']:+.1f} px   threshold sweep {spread}")
    return rows


def comparison(photo, render, meta, title, path):
    """A comparison plate. Render pixels are pasted exactly as read from Metal."""
    scale = meta['scale']
    if scale==2:
        photo=photo.resize(render.size,Image.Resampling.NEAREST)
    if photo.size!=render.size:
        raise ValueError('Image size mismatch')
    panel = Image.new('RGB',(1992*scale,1168*scale),'#f5f5f3')
    canvas = ImageDraw.Draw(panel)
    def label(x,y,s,size=19,color='#232831',bold=False):
        font=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',size*scale,index=int(bold))
        canvas.text((x*scale,y*scale),s,fill=color,font=font,anchor='lt')
    label(24,22,'关西国际机场 T1   /   四楼国际出发大厅',30,bold=True)
    label(1008,27,f'{title}    {meta["device"]}    原生 {scale}×    16 帧    曝光补偿 0 EV',21)
    label(24,74,'实拍   nkh_6   ·   960 × 640'+('   ·   整数像素放大' if scale==2 else ''),21,bold=True)
    label(1008,74,f'Metal 复拍   ·   {render.width} × {render.height}   ·   拟合机位可站立',21,bold=True)
    for x,img in ((24,photo),(1008,render)):
        panel.paste(img,(x*scale,110*scale))
    label(24,778,'中央白膜表观宽度   /   同源调参回归，单位为原图像素',22,bold=True)
    label(1008,778,'同一区域的图像亮度 Y′   /   第 10、50、90 百分位',22,bold=True)
    def line(xs,y,values,head=False):
        for x,t in zip(xs,values):
            label(x,y,t,17 if head else 19,'#555c65' if head else '#232831',not head)
    spans=[24,143,274,404,558]
    line(spans,822,['行号','照片','复拍','复拍减照片','改变阈值后的差值范围'],True)
    for index,y in enumerate(map(str,MASK)):
        a,b=[meta[k]['bright_span_1x'][y].get('195') for k in ('photo','render')]
        delta=meta['width_delta_1x'][y]
        interval=(f'{min(delta.values()):+.1f}  至  {max(delta.values()):+.1f}'
                  if len(delta)==len(THRESHOLDS) else '读数不足')
        numbers=[f'{n:.1f}' if n is not None else '—' for n in (a,b)]
        difference=f"{delta['195']:+.1f}" if '195' in delta else '—'
        line(spans,854+index*29,[y,*numbers,difference,interval])
    label(24,1006,'Y′ 阈值 195，另测 180、205。每处取相邻七行中位数，排除吊饰和细线。',17,'#555c65')
    colors=[1008,1220,1490,1760]
    line(colors,822,['区域','照片','复拍','中位数变化'],True)
    for index,(key,name) in enumerate(zip(REGIONS,REGION_LABELS)):
        a,b=[meta[k]['regions'][key]['luma_p10_p50_p90'] for k in ('photo','render')]
        values=['  /  '.join(str(round(v)) for v in region) for region in (a,b)]
        line(colors,854+index*29,[name,*values,f'{b[1]-a[1]:+.1f}'])
    fx,_,u,v=meta['native_optics_1x']
    cx,cy,cz,*_=meta['fit_xyz_f_u_v']
    hold=meta['holdout_px']
    silk=meta['diffuser_regression_px']
    groups='    '.join(f'{prefix}  {max(d for k,d in hold.items() if k.startswith(prefix)):.2f} px'
                       for prefix in 'LRY')
    label(24,1062,f'正厅 {len(hold)} 个结构留出点的最大投影偏差    {groups}        '
          f'另列 S1–S3 膜端回归    {max(silk.values()):.2f} px',19,bold=True)
    label(24,1099,f'机位 ({cx:.3f}, {cy:.3f}, {cz:.2f}) m    正向 +Y    焦距 {fx:.2f} px    主点 ({u:g}, {v:g}) px'
          '    未校正镜头畸变    自动曝光按裁切前画幅测光    复拍未调色、拉伸或透视变形',17)
    label(24,1132,'宽度为照片与复拍投影的比较。8 位亮度读数会受曝光、材质和前景陈设影响，不能据此推断现场照度、实际尺寸或 2026 年现状。',17,'#555c65')
    panel.save(path)


def run(args):
    resources = (args.resources or args.app/'Contents/Resources').resolve()
    if not any((resources/name).is_file() for name in ('KIX.mesh','KIX.pack')):
        raise FileNotFoundError(f'Missing cooked mesh in {resources}')
    out = args.out.resolve()
    if not any(out==p.resolve() or p.resolve() in out.parents for p in (WORK,ROOT/'build/photocheck')):
        raise ValueError('Use a run directory under build/photoaudit or build/photocheck')
    out.mkdir(parents=True,exist_ok=True)
    catalog = json.loads((ROOT/'References/catalog.json').read_text())
    source = ROOT/'References'/next(a['path'] for a in catalog['files'] if a['id']=='nkh_6')
    with Image.open(source) as im:
        photo = im.convert('RGB')
    if photo.size!=(WIDTH,HEIGHT):
        raise ValueError('Unexpected photo resolution. Check the original crop first')
    with tempfile.TemporaryDirectory(dir=out,prefix='metal-') as tmp:
        app,local=compile_bundle(Path(tmp),resources)
        mesh=check.Mesh(local)
        fit=check.hall_fit(mesh)
        files = (local/'KIX.mesh',local/'KIX.json',local/'Terminal.metal',
                 ROOT/'Source/Renderer/Renderer.mm',ROOT/'Source/World/World.mm',source)
        hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        checks=[]
        for scale in ((1,2) if args.scale=='both' else (int(args.scale),)):
            base=f'nkh_6-{scale}x'
            raw=out/f'{base}-metal.png'
            sheet=out/f'{base}-compare.png'
            meta=capture(app,raw,scale,fit)
            with Image.open(raw) as im:
                render=im.convert('RGB')
            meta.update(sha256=hashes,source=os.path.relpath(source,out),
                        resources=os.path.relpath(resources,out),
                        photo=measurements(photo,1),render=measurements(render,scale))
            hold=meta['holdout_px']
            print(f'{meta["device"]} {scale}× | valid | {meta["width"]}×{meta["height"]} '
                  f'crop {meta["region"]} | {len(hold)}-point projection max {max(hold.values()):.2f} px '
                  f'| diffuser regression {max(meta["diffuser_regression_px"].values()):.2f} px')
            meta['width_delta_1x']=width_differences(meta)
            for key in REGIONS:
                a,b=[meta[k]['regions'][key]['luma_p10_p50_p90'][1] for k in ('photo','render')]
                print(f'  {key:>12}   median luma {a:.1f} → {b:.1f}  ({b-a:+.1f})')
            title=resources.parent.parent.name if resources.parent.name=='Contents' else resources.name
            comparison(photo,render,meta,title,sheet)
            (out/f'{base}.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
            checks.append(max(meta['holdout_px'].values()))
            print(raw,sheet,sep='\n')
        check.require_hall(check.hall(mesh))
        if max(checks)>check.LIMIT*WIDTH:
            raise SystemExit('Native pixel rounding put a hall projection outside the 3% limit')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--app',type=Path,default=ROOT/'build/KIX.app')
    source.add_argument('--resources',type=Path,help='Bundle resource directory including Terminal.metal')
    parser.add_argument('--scale',choices=('1','2','both'),default='1')
    parser.add_argument('--out',type=Path,default=WORK/'retake')
    run(parser.parse_args())

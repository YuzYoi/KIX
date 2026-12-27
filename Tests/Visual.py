"""Compare two unaltered directories from KIX --capture (same quality/size).

python3 -B Tests/Visual.py --before build/before --after build/after --out build/visual

Add --refs to link local historical and modern reference photos in the HTML.
No photos are copied. The side-by-side PNG contains only the app's own frames.
The numbers describe encoded 8-bit pixels, not physical illumination or a
quality score. Material or layout changes can affect all of these measures.
"""
import argparse
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
from urllib.parse import quote

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
# These 21 cameras are the shared contract of the original and expanded route.
VIEWS = ('station crossing bridge up stair canyon overlook northView hall axis '
         'ceiling island security shops gate20 runway north shuttle ride south return').split()
HERO = {'hall': '4F  国际出发大厅', 'canyon': '2F  Canyon 中庭',
        'station': '2F  关西机场站', 'gate20': '2F  20 号登机口'}
# Normalized coordinates relative to the 16:10 capture, origin at top left.
# Rectangles are screen samples, not segmentation masks. Check them visually
# after moving geometry or changing a camera. See Tests/Photo for projection.
REGIONS = {
    'hall': {'膜顶': (.432,.03,.568,.312), '桁架': (.73,.11,.91,.292),
             '柜台区': (.333,.713,.44,.791)},
    'canyon': {'桥面': (.21,.685,.47,.737), '桥梁侧面': (.24,.793,.51,.857)},
    'station': {'站厅地面': (.39,.64,.58,.82), '吊顶': (.39,.055,.58,.30)},
    'gate20': {'窗外': (.024,.405,.172,.596), '座椅区': (.597,.642,.75,.71)},
    'overlook': {'天窗': (.376,.008,.72,.154), '一楼地面': (.62,.78,.82,.961)},
    'runway': {'机头': (.45,.453,.539,.51), '机坪': (.8,.465,.915,.57)},
    'shops': {'灯盘': (.695,.28,.85,.34), '木地板': (.71,.809,.905,.96)},
}
REFERENCES = {
    'hall': ('nkh_6', '拍摄日期待核，参考膜顶与桁架'),
    'overlook': ('daas01', '历史中庭，参考桥体、栏杆与电梯井'),
    'station': ('nkh_3', '参考站厅灯具、地砖与检票口'),
    'gate20': ('pop0_01', '参考候机席、玻璃和木地板'),
    'shops': ('phase4_5', '第四阶段开业实景，参考吊顶与商业空间'),
}


def percent(mask):
    return round(100 * float(mask.mean()), 4)


def statistics(path, key):
    with Image.open(path) as im:
        if im.format != 'PNG' or im.height != im.width*5//8:
            raise ValueError('画面尺寸或格式不符，需 KIX --capture 输出的 16∶10 PNG')
        if 'A' in im.getbands() and im.getchannel('A').getextrema()[0] != 255:
            raise ValueError('存在透明像素')
        frame = im.convert('RGB')
    # clipping is counted before any resize, in the delivered image.
    rgb = np.asarray(frame)
    lo, hi = rgb.min(2), rgb.max(2)
    y = frame.convert('L', (.2126, .7152, .0722, 0))
    values = np.asarray(y)
    stats = dict(size=list(frame.size), white=percent(lo == 255), black=percent(hi == 0),
                 near_white=percent(lo >= 252), near_black=percent(hi <= 3),
                 clipped_channel=percent(hi == 255), shadow=percent(values <= 16),
                 p01_p50_p99=np.percentile(values, [1,50,99]).tolist(), regions={})
    for label, rect in REGIONS.get(key, {}).items():
        x, t, r, b = (round(v*s) for v,s in zip(rect, frame.size*2))
        a = values[t:b, x:r]
        if not a.size:
            raise ValueError(f'分辨率过低，无法对{label}取样')
        stats['regions'][label] = dict(rect=rect, p10_p50_p90=np.percentile(a, [10,50,90]).tolist(),
                                      near_white=percent(lo[t:b,x:r] >= 252),
                                      near_black=percent(hi[t:b,x:r] <= 3))

    # Compare structure on a common grid. Low-pass first to suppress isolated
    # hot pixels and dithering. Large gradients may be halos, not real detail.
    small = y.resize((960, 600), Image.Resampling.LANCZOS)
    smooth = np.asarray(small.filter(ImageFilter.GaussianBlur(1.25)), dtype=np.float32)
    blocks = smooth.reshape(25,24,40,24)
    dy, dx = np.gradient(smooth)
    stats.update(local=round(float(np.median(blocks.std((1,3)))), 3),
                 edge=round(float(np.percentile(np.hypot(dx,dy), 95)), 3),
                 spread=round(float(blocks.mean((1,3)).std()), 3),
                 residual=round(float(np.median(np.abs(np.asarray(small)-smooth))), 3))
    return stats, sha256(rgb).digest()


def problems(stats):
    # Only clear capture failures stop the test. Deliberately permissive for
    # bright glass, dark interiors, or low-texture ceilings. Not a photo match.
    if stats['near_white'] > 55 or stats['near_black'] > 55:
        return '大面积近纯白或近纯黑'
    if stats['residual'] > 28:
        return '高频残差异常'
    if stats['spread'] < 3 or stats['edge'] < 1:
        return '画面近乎空白或缺少可辨结构'


def compare(before, after):
    flags = []
    if before['size'] != after['size']:
        flags.append('分辨率不同')
    if after['near_white'] > before['near_white']+3:
        flags.append('近白增加超过 3 个百分点')
    if after['near_black'] > before['near_black']+1:
        flags.append('近黑增加超过 1 个百分点')
    if after['edge'] < .55*before['edge'] or after['local'] < .45*before['local']:
        flags.append('边缘或局部对比大幅下降')
    if after['residual'] > max(4, 2*before['residual']):
        flags.append('高频残差增加，检查噪声或锯齿')
    for label, current in after['regions'].items():
        previous = before['regions'][label]
        if any(current[k] > previous[k]+12 for k in ('near_white', 'near_black')):
            flags.append(label+'取样区的近白或近黑显著增加')
    return flags


def collect(before, after):
    keys = VIEWS + sorted({p.stem for d in (before,after) for p in d.glob('*.png')}-set(VIEWS))
    rows, errors = {}, []
    seen = {'before': {}, 'after': {}}
    for key in keys:
        row = rows[key] = {}
        reference = None
        for label, folder in [('before',before), ('after',after)]:
            path = folder / (key+'.png')
            if label == 'before' and key not in VIEWS and not path.exists():
                continue  # a new location has no baseline
            try:
                stats, digest = statistics(path, key)
            except (OSError, ValueError) as e:
                errors.append(f'{path}  {e}')
                continue
            row[label] = stats
            if label == 'before':
                reference = digest
            elif reference is not None:
                row['identical'] = reference == digest
            problem = problems(stats)
            if problem:
                errors.append(f'{path}  {problem}')
            if digest in seen[label]:
                errors.append(f'{path}  与 {seen[label][digest]} 机位画面完全重复')
            seen[label][digest] = key
        if 'after' in row:
            row['review'] = compare(row['before'], row['after']) if 'before' in row else []
    return rows, errors


def font(size, bold=False):
    # Use the local CJK faces available on macOS. Never fetch fonts.
    for path, index in [('/System/Library/Fonts/Hiragino Sans GB.ttc', 2 if bold else 0),
                        ('/System/Library/Fonts/STHeiti Medium.ttc', 1),
                        ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 2)]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size, index=index)
    raise SystemExit('未找到中文字体，请在本机 macOS 运行')


def sheet(before, after, out, rows):
    # Both columns are resampled identically. No independent tone matching,
    # retouching, cropping, or overlays on the source pixels.
    w, h, pad, gap, head, row = 1040, 650, 48, 28, 172, 758
    width = 2*(w+pad)+gap
    height = head + row*len(HERO) + 50
    panel = Image.new('RGB', (width,height), '#10171d')
    pen = ImageDraw.Draw(panel)
    white, dim, accent = '#f3f6f8', '#b3c0ca', '#8bdecb'
    title, name, small, sub = font(50,True), font(32,True), font(25), font(27,True)
    pen.text((pad,68), 'KIX   /   关西国际机场 T1', white, title, anchor='lm')
    pen.text((width-pad,69), '固定机位光影对照     ·     Metal', dim, name, anchor='rm')
    pen.line((pad,116,width-pad,116), '#3a4853', width=2)
    for col, column in enumerate(('优化前','优化后')):
        pen.text((pad+col*(w+gap),158), column, accent, sub, anchor='lm')
    for i, (key, label) in enumerate(HERO.items()):
        y = head + row*i
        for col, (which, folder) in enumerate((('before',before),('after',after))):
            x = pad + col*(w+gap)
            pen.text((x,y+43), label, white, name, anchor='lm')
            regions = rows[key][which]['regions']
            info = '     '.join(f"{k}  {v['p10_p50_p90'][1]:.0f}" for k,v in regions.items())
            pen.text((x+w,y+43), info, dim, small, anchor='rm')
            with Image.open(folder/(key+'.png')) as image:
                panel.paste(image.convert('RGB').resize((w,h), Image.Resampling.LANCZOS), (x,y+82))
    pen.text((pad,height-37), '数字为对应区域的画面亮度中位数（0–255）。左右两列等比缩放，保留原始色调。',
             dim, small, anchor='lm')
    panel.save(out/'compare.png')


def pair(row, key, decimals=1):
    return ' → '.join(f'{row[s][key]:.{decimals}f}' for s in ('before','after') if s in row)


def region_lines(row):
    for label in row['after']['regions']:
        samples = [row[s]['regions'][label] for s in ('before','after') if s in row]
        readings = ' → '.join('/'.join(f'{n:.0f}' for n in m['p10_p50_p90']) for m in samples)
        near = ' → '.join(f"{m['near_white']:.2f}%" for m in samples)
        yield f'{label}　{readings}　近白 {near}'


def gallery(before, after, out, rows, refs):
    def url(path):
        return quote(os.path.relpath(path, out))

    photos = {}
    if refs:
        catalog = json.loads((ROOT/'References/catalog.json').read_text())
        photos = {f['id']:ROOT/'References'/f['path'] for f in catalog['files']}
    body = ['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>KIX · 固定机位复核</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:3vw;max-width:2200px;background:#10171d;color:#f2f6f9;
font:16px/1.55 -apple-system,system-ui,sans-serif;font-variant-numeric:tabular-nums}
h1,h2{letter-spacing:-.03em;margin:0 0 .4em}p,summary{color:#bdcbd3;margin:.45em 0}
a{color:#8bdecb;text-decoration:none}a:hover{text-decoration:underline}
section{border-top:1px solid #35414c;margin-top:2em;padding-top:1.4em}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.2vw}
.shot{display:block;position:relative;margin-top:.4em}img{width:100%;display:block}
.area{position:absolute;display:none;border:2px solid #51fada;color:white;font-size:12px;
text-shadow:0 1px 2px #000;background:#38efc518}
#boxes:checked~section .area{display:block}
summary,label{cursor:pointer}details img{max-width:760px;margin-top:.6em}
b{color:#ffc981}nav{line-height:2.2;word-spacing:1em}label{color:#8bdecb}
@media(max-width:780px){.pair{grid-template-columns:1fr}body{font-size:15px}}
</style><body><h1>KIX · 固定机位复核</h1>
<p>数值按优化前 → 优化后排列。点击画面查看原图。新增机位只列新版。</p>
<p>近白和近黑为 RGB 三通道同时 ≥252 或 ≤3 的像素占比。区域列出 8 位亮度的 P10 / P50 / P90。</p>
<p>局部对比和边缘统一在 960 × 600 像素低通图上计算，分别取 24 像素方块内亮度标准差的中位数和亮度梯度的 P95。光照、纹理和构图都会影响数值，需结合原图判断。</p>''',
            '<nav>'+' '.join(f'<a href="#s{i}">{escape(key)}</a>' for i,key in enumerate(rows))+'</nav>',
            '<input id="boxes" type="checkbox"><label for="boxes">显示屏幕取样区域</label>']
    for i,(key,row) in enumerate(rows.items()):
        body.append(f'<section id="s{i}"><h2>{escape(HERO.get(key, key))}</h2>')
        if row['review']:
            body.append('<b>'+' · '.join(row['review'])+'</b>')
        if row.get('identical'):
            body.append('<p>前后两张图的所有像素一致。</p>')
        body.append('<div class="pair">')
        for which,name,folder in [('before','优化前',before),('after','优化后',after)]:
            if which not in row:
                continue
            link = url(folder/(key+'.png'))
            w,h = row[which]['size']
            body.append(f'<div>{name}　{w} × {h}<a class="shot" href="{link}">'
                        f'<img loading="lazy" src="{link}" alt="{escape(key)} {name}">')
            for label,(x,y,r,b) in REGIONS.get(key, {}).items():
                body.append(f'<span class="area" style="left:{x:.2%};top:{y:.2%};width:{r-x:.2%};height:{b-y:.2%}">{label}</span>')
            body.append('</a></div>')
        body.append('</div>')
        body.append(f'<p>近白 (%)　{pair(row,"near_white",2)}　　近黑 (%)　{pair(row,"near_black",2)}'
                    f'　　局部对比　{pair(row,"local")}　　边缘　{pair(row,"edge")}</p>')
        body.extend(f'<p>{line}</p>' for line in region_lines(row))
        if refs and key in REFERENCES:
            source, note = REFERENCES[key]
            if source in photos and photos[source].is_file():
                link = url(photos[source])
                body.append(f'<details><summary>本地照片 · {source}　{note}。镜头和年代可能不同。</summary>'
                            f'<a href="{link}"><img loading="lazy" src="{link}" alt="{note}"></a></details>')
        body.append('</section>')
    (out/'index.html').write_text(''.join(body)+'</body></html>', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--refs', action='store_true', help='link local reference photos in HTML')
    args = parser.parse_args()
    before, after, out = (p.resolve() for p in (args.before,args.after,args.out))
    if not before.is_dir() or not after.is_dir():
        parser.error('请提供两组 --capture 截图目录')
    if out in (before, after) or any(p.suffix == '.app' for p in (out,*out.parents)):
        parser.error('请使用应用包和原始截图以外的独立输出目录')
    rows, errors = collect(before, after)
    report = dict(errors=errors, views=rows)
    out.mkdir(parents=True, exist_ok=True)
    (out/'metrics.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if errors:
        raise SystemExit('\n'.join(errors)+'\n未刷新对照图或页面，详情见 '+str(out/'metrics.json'))

    print('机位             近白 %            近黑 %          局部对比          边缘 P95')
    for key,row in rows.items():
        print(f'{key:12} {pair(row,"near_white",2):>15} {pair(row,"near_black",2):>15} '
              f'{pair(row,"local"):>15} {pair(row,"edge"):>15}', ' · '.join(row['review']))
        for line in region_lines(row):
            print('    '+line)
    sheet(before, after, out, rows)
    gallery(before, after, out, rows, args.refs)
    paired = sum('before' in row for row in rows.values())
    print(f'可比较 {paired} 个机位，新增 {len(rows)-paired} 个，'
          f'像素完全相同 {sum(bool(row.get("identical")) for row in rows.values())} 个，'
          f'待复核 {sum(bool(row["review"]) for row in rows.values())} 个。')
    print(out/'compare.png', out/'index.html', out/'metrics.json', sep='\n')


if __name__ == '__main__':
    main()

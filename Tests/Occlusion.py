"""A conservative renderer optimization has no authority to change any pixel.

Use the same Mac and same scene for both sides. Compare the displayed pixels,
not PNG metadata. Append --sweep for a full walk and rapid turns. The debug
switches disable work rejection and compact index buffers.
"""
from pathlib import Path
import subprocess
import re
import numpy as np
from PIL import Image

def capture(binary, folder, width, flags):
    folder.mkdir(parents=True,exist_ok=True)
    # Names include the travel states that are not standalone destinations.
    views=('station bridge canyon hall overlook security shops gate20 north south shuttle '
           'arrivals arcade crossing up stair northView axis island ceiling runway return '
           'liftLanding liftOpen liftTravel liftExit arrivalsStair northExit roofBearing checkIn '
           'ticketHall gallery concourse dutyFree stationGates underGlass bridgeHall nearBridge bay bearingDetail ride '
           'jrWide jrRoute jrDE jrLanterns jrDaylight jrFace2 jrNear jrGable jrSky t1Entry '
           'pairD pairE headerANA headerCA deskD deskE kioskC kioskAngle checkF20 kioskBlue '
           'tower towerA towerB towerHall towerT1 towerZoom gatePhoto gateProfile '
           'taxi1 rotate2 takeoff3 approach2 touchdown1 brake3 turn2').split()
    views.extend(f'spot{i:02d}' for i in (1,3,4,5,8,11,13,18,20,21,23,24,25,32,33,35,36))
    log=subprocess.run([str(binary),'--capture',str(folder),'1',str(width),','.join(views),*flags],
                       text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True).stdout
    (folder/'capture.log').write_text(log)
    result={}
    for name,ms,draw,tri,hidden in re.findall(r'^(\w+) ([\d.]+)ms (\d+) draws (\d+) triangles (\d+) occluded',log,re.M):
        result[name]=np.asarray((int(draw),int(tri),int(hidden)),dtype=int)
    if set(result)!=set(views):
        raise RuntimeError(f'Missing or unexpected views: {set(result)^set(views)}\n{log}')
    return result

def sweep(binary, path, width):
    layout=np.dtype([('tick','<u4'),('draws','<u4'),('tri','<u4'),('bgra','V32')])
    for motion in ('tour','turn'):
        result=[]
        for mode,flags in (('full',['--no-occlusion','--no-scissor','--no-spatial']),('clipped',[])):
            output=path/mode/(motion+'.bin')
            output.unlink(missing_ok=True)
            cmd=[binary,'--capture',output.parent,'1',str(width),'--sweep',*flags]
            if motion=='turn':cmd.append('--turn')
            with output.with_suffix('.log').open('w') as log:
                subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
            if not output.is_file():
                raise RuntimeError(f'Missing {output}. Rebuild the app with tour sweep support.')
            frames=np.fromfile(output,dtype=layout)
            if len(frames)<3 or output.stat().st_size!=len(frames)*layout.itemsize:
                raise RuntimeError(f'Incomplete record {output}')
            step=np.arange(len(frames))
            if not np.array_equal(frames['tick'],step//3*60+step%3):
                raise RuntimeError(f'Unexpected sample cadence {output}')
            result.append(frames)
        full,clipped=result
        if not np.array_equal(full['tick'],clipped['tick']):
            raise RuntimeError(f'{motion} diverged')
        changed=full['tick'][full['bgra']!=clipped['bgra']]
        if len(changed):
            raise RuntimeError(f'{motion} changed {len(changed)} frames at ticks {changed[:24]}')
        for metric in ('draws','tri'):
            a,b=full[metric].mean(),clipped[metric].mean()
            print(f'{motion} {len(full)} identical frames, mean {metric} {a:.1f} → {b:.1f}')
        if clipped['tri'].sum()>=full['tri'].sum():
            raise RuntimeError(f'{motion} failed to reduce geometry')

def compare(app, width, path, tour=False):
    binary=app/'Contents/MacOS/KIX'
    a,b=path/'full',path/'clipped'
    before=capture(binary,a,width,['--no-occlusion','--no-scissor','--no-spatial'])
    after=capture(binary,b,width,[])
    assert not any(t[2] for t in before.values())
    if tour:sweep(binary,path,width)
    failures=[]
    for name,t in after.items():
        diff=np.abs(np.asarray(Image.open(a/(name+'.png')),dtype=np.int16)-
                    np.asarray(Image.open(b/(name+'.png')),dtype=np.int16))
        changed=int(np.count_nonzero(diff.max(2)))
        maximum=int(diff.max())
        if changed:failures.append((name,changed,maximum))
        print(f'{name:16s} {before[name][0]:3d} / {t[0]:3d} draws  '
              f'{before[name][1]:7d} / {t[1]:7d} triangles  {t[2]:4d} hidden, {changed} changed pixels, max {maximum}')
    a,b=(np.sum(list(m.values()),axis=0) for m in (before,after))
    print(f'{len(before)} views. Removed {100*(1-b[0]/a[0]):.2f}% draws and {100*(1-b[1]/a[1]):.2f}% triangles. '
          f'{b[2]} hidden instances.')
    if failures:raise RuntimeError(f'Image mismatches {failures}')
    if b[2]<=0 or b[1]>=a[1]:raise RuntimeError('No geometry rejected')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app',type=Path,nargs='?',default=Path('build/KIX.app'))
    parser.add_argument('width',type=int,nargs='?',default=1152)
    parser.add_argument('path',type=Path,nargs='?',default=Path('build/occlusion'))
    parser.add_argument('--sweep',action='store_true')
    args=parser.parse_args()
    compare(args.app.resolve(),args.width,args.path,args.sweep)

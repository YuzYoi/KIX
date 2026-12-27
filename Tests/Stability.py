"""Compare visible tile luma over a full jitter cycle, then reverse exact depth ties.

Run python3 -B Tests/Stability.py [KIX.app] [--width 1568 --profile 2].
Capture time and camera are fixed. This is a rendering test, not a frame rate test.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import math
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageFilter

FLOORS = """station stationGates jrRoute jrLanterns jrDE jrDaylight t1Entry
bridge linkOblique crossing
canyon nearBridge overlook hall checkD12 deskE checkIn
security arrivals arcade shops gate20 north south shuttle liftLanding""".split()
SCENE = """station jrTunnel jrWide jrRoute jrLanterns jrBlade jrDE jrFace2
jrNear jrGable jrSky jrDaylight jrFacade t1Entry crossing bridge up stair canyon overlook northView
hall axis ceiling island security shops gate20 runway
north shuttle ride south return gatePhoto gatePole gateProfile
gateDesk arcade arrivals departureBoard trainPane stationGates tower towerA
towerB pairE pairD pairANA checkRow checkSide towerD towerE
deskD deskE kioskD kioskE dropD scaleE checkC15 checkD12
checkE18 checkF15 checkG12 kioskC middleRow deskC checkD15 checkF16
checkC17 pairB lineE lineG lineIn checkF20 pairCA headerCA
headerANA headerBag kioskA kioskBlue kioskAngle checkD21 checkH16 linkPane
linkOblique skylight towerHall towerT1 towerZoom liftLanding checkIn""".split()


def turn(w,h,i):
    # Headless::floorStudy rotates .67/h radians per frame with the eye fixed.
    # Transform output pixel centres into the turning source camera.
    s,c=math.sin(-.47),math.cos(-.47)
    a,b=math.sin(i*.67/h),math.cos(i*.67/h)
    k=np.array([[h/1.34,0,w/2],[0,-h/1.34,h/2],[0,0,1]])
    basis=k@np.array([[1,0,0],[0,c,-s],[0,s,c]])
    m=basis@np.array([[b,0,-a],[0,1,0],[a,0,b]])@np.linalg.inv(basis)
    return tuple((m/m[2,2]).flat[:8])


def floors(path,w):
    h=w*5//8
    if path.stat().st_size!=17*h*w:
        raise ValueError(f'{path.name}: expected one depth mask and 16 luma planes')
    seq=np.memmap(path,dtype=np.uint8,mode='r',shape=(17,h,w))
    # Ignore mixed silhouette samples, disocclusions and the moving frame border.
    visible=np.array(Image.fromarray(seq[0]).filter(ImageFilter.MinFilter(9)))==255
    visible[:h//6]=False
    visible[-10:]=False
    visible[:,:14]=visible[:,-14:]=False
    count=int(visible.sum())
    if count<1024:
        raise ValueError(f'{path.name}: only {count} floor samples')
    def measure(pixels,start):
        delta=np.diff(np.array(pixels,dtype=np.float32),axis=0)
        spread=np.ptp(pixels,axis=0)
        # A single bad HDR texel can spread into a small one-frame flash in
        # the floor reflection while the mean and even p99 stay nearly flat.
        # Require the same polarity and a contiguous 3x3 patch after alignment.
        up,down=delta>24,delta < -24
        for first,second in ((up,down),(down,up)):
            spikes=first[:-1]&second[1:]
            if spikes.sum()<9:
                continue
            patch=np.zeros((h,w),dtype=bool)
            for i,row in enumerate(spikes):
                patch[visible]=row
                columns=patch[2:]&patch[1:-1]&patch[:-2]
                hits=columns[:,2:]&columns[:,1:-1]&columns[:,:-2]
                if hits.any():
                    y,x=np.argwhere(hits)[0]+1
                    raise ValueError(f'{path.stem}: single-frame floor flash at ({x},{y}), frame {start+i+1}')
        return np.sqrt(np.mean(delta**2)), np.percentile(spread,99), 100*np.mean(spread>8)
    hold=measure(seq[1:9,visible],0)
    yaw=measure([np.asarray(Image.fromarray(frame).transform(
        (w,h),Image.Transform.PERSPECTIVE,turn(w,h,i),resample=Image.Resampling.BILINEAR))[visible]
        for i,frame in enumerate(seq[9:],1)],8)
    return count, *hold, *yaw


def ties(root,key):
    def pixels(folder):
        with Image.open(root/folder/(key+'.png')) as image:
            return np.asarray(image.convert('RGB'),dtype=np.int16)
    diff=np.abs(pixels('last')-pixels('first')).max(axis=2)
    hot=diff>12
    # Two depth planes meeting along a hard edge can quantize to the
    # same depth for a whole row. A shared surface has an interior, too.
    both=hot[:-1]&hot[1:]
    blocks=both[:,:-1]&both[:,1:]
    core=blocks[:-1]&blocks[1:]
    return diff.size, int(hot.sum()), int((diff>32).sum()), int(blocks.sum()), int((core[:,:-1]&core[:,1:]).sum())


def check(app,tmp,w,profile,only):
    def capture(folder,keys,*args):
        subprocess.run([app/'Contents/MacOS/KIX','--capture',tmp/folder,str(profile if folder=='tiles' else 2),str(w),
                        ','.join(keys),*args],check=True,stdout=subprocess.DEVNULL)
    failures=[]
    if only!='depth':
        capture('tiles', FLOORS, '--tiles')
        with ThreadPoolExecutor(3) as pool:
            rows=np.array(list(pool.map(lambda k:floors(tmp/'tiles'/(k+'.luma'),w),FLOORS)))
        print('Floor samples   hold: rms p99 %>8   turn: rms p99 %>8  (8-bit luma)')
        for key,s in zip(FLOORS,rows):
            print(f'{key:16} {s[0]:8.0f}',*(f'{x:6.3f}' for x in s[1:]))
            if s[1]>.75 or s[2]>5 or s[3]>.35 or s[4]>1.05 or s[5]>10 or s[6]>1.5:
                failures.append(key+' unstable floor')
        mean=rows.mean(axis=0)
        print(f'{len(rows)} views, {rows[:,0].sum():,.0f} pixels, mean RMS hold {mean[1]:.3f}, turn {mean[4]:.3f}')
        if mean[1]>.42 or mean[4]>.77:
            failures.append('aggregate floor stability')
    if only!='tiles':
        # Use a native 1:1 buffer without upsampling or jitter. A single
        # upsampled edge could falsely cover a 3x3 block. Different depths cannot be
        # affected by changing Greater to GreaterEqual. Subpixel corners
        # and contacting edges can still give isolated one-pixel differences.
        capture('first', SCENE, '--single-sample','--depth-test')
        capture('last', SCENE, '--single-sample','--depth-test','--depth-last')
        with ThreadPoolExecutor(3) as pool:
            result=np.array(list(pool.map(lambda k:ties(tmp,k),SCENE)))
        for key,(size,small,large,blocks,core) in zip(SCENE,result):
            if small>24 or blocks:
                print(f'{key:16} {small:5d} >12, {large:4d} >32, {blocks} 2x2, {core} 3x3 blocks')
            if core or blocks>max(20,w//64) or small>w*2:
                failures.append(key+' conflicting surfaces')
        n,a,b,blocks,core=result.sum(axis=0)
        print(f'{len(SCENE)} views, {n:,} pixels, {a} >12, {b} >32, {blocks} 2x2, {core} 3x3 on exact ties')
        if a>n*.000065 or blocks>n*.000002:
            failures.append('aggregate depth ties')
    if failures:
        raise SystemExit(', '.join(failures))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app',type=Path,nargs='?',default=Path('build/KIX.app'))
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--profile',type=int,choices=(1,2),default=1)
    parser.add_argument('--only',choices=('tiles','depth'))
    parser.add_argument('--keep',type=Path,help='keep diagnostic frames in this new directory')
    args=parser.parse_args()
    if not 1024<=args.width<=3024 or args.width%8:
        parser.error('use width 1024..3024 divisible by 8')
    if args.keep:
        args.keep.mkdir(parents=True)
        check(args.app.resolve(),args.keep,args.width,args.profile,args.only)
    else:
        with tempfile.TemporaryDirectory() as folder:
            check(args.app.resolve(),Path(folder),args.width,args.profile,args.only)

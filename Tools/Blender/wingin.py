"""International inbound galleries, boarding bridges and Wing Shuttle.

Coordinates are Blender metres. Arrival level U meets the two immigration
lobbies at |x|=129.6. All dimensions below refer to the visible reconstruction.

Evidence and limits
-------------------
* Kansai Airports' current passenger guide and the airline arrival sequence
  https://www.kansai-airport.or.jp/flight/route/t1_arr
  https://www.kansai-airport.or.jp/en/map
  https://www.jal.co.jp/jp/en/inter/airport/kix/info/
  https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/
  References/04_Station/ANA_International/02_jalt_27.png
  The airport's public map is digital and changes over time. These are not
  surveyed plans for the date of the flight board.
* Airport plan of the continuous 3F walking route alongside the two shuttles
  References/03_Renovation/01_JATA_2021.pdf p.27. Only the building and
  circulation are used. The temporary screening detour is obsolete.
  https://static.jata-net.or.jp/wp/wp-content/uploads/jotc/2110webinarbis/kansaiair.pdf#page=27
  References/01_Piano/Drawings/04_Details/p101_KAN__173.pdf (wing section)
  https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building/
  References/02_Engineering/04_IESJ_1995.pdf figs 13-14 give a typical
  3.8 m corridor and 7.2 m lamp spacing. Photometry is fitted, not measured.
  https://www.jstage.jst.go.jp/article/jieij1980/79/3/79_3_116/_pdf/-char/ja#page=4
* T. Nomura, Airport Review no.90 (1994), pp.143–146 figs 2, 3, 5:
  three cars on the same train, separate glass enclosures, two direct
  services. The then-current car order was the reverse of the renovated one.
  https://archiveservier-airportreview-s3.s3-ap-northeast-1.amazonaws.com/target/target4/1994%E5%B9%B490%E5%8F%B7/1994%E5%B9%B4_090%E5%8F%B7_%E3%80%8C%E3%82%A6%E3%82%A4%E3%83%B3%E3%82%B0%E3%82%B7%E3%83%A3%E3%83%88%E3%83%AB%E3%80%8D.pdf
  2024/2026 observations place arrivals in the two cars nearer the terminal.
  https://www.youtube.com/watch?v=POJJgF8N5kc
  https://www.youtube.com/watch?v=whr-0rY0SJ0
  The original fig.2 shows 9.575 / 9.0 / 9.575 m and twin 1.60 m doors.
  The simulation retains a 9.45 m pitch and a single wider working door
  per car to preserve the existing boarding interaction and sightlines.
  The flat platform's tracks have the opposite lateral order to fig.3,
  so the walking gallery follows the opposite flank. It wraps around
  the end stops without a crossing on the live guideway.
* Red escalator, glass balustrade, white ribs and integrated kiosks:
  https://pattayalife.net/archives/73027 (North Wing, April 2025)
  https://www.kansai-airport.or.jp/notices/4273
  https://www.kansai-airport.or.jp/en/notices/4273
  https://www.customs.go.jp/osaka/news/news_pdf/gyoseikon_shiryou2_kanshi.pdf#page=8
  https://voyage.pen-and.co.jp/br132-report/ (May 2026, Stop 2 and concourse)
  Local partitioning, individual gate assignments and machine counts are
  estimates. The board has no verified inbound stand assignments.
"""
from math import atan2, degrees
import kit
from kit import (batch, duplicate, box, beam, tube, quad, sign, lightbox,
                 walk, block, spot)
from airside import U, STOPS, STAIR_Y, TRACKS

ARRIVAL_OFFSETS = (-9.45, -18.90)
TRIGGERS = ((86.78, 88.99), (92.27, 94.47))
JOIN = 129.6
FRONT, BACK = 78.26, 82.06
STEEL = 'metal:C9CECC'
ALLOY = 'metal:8F9A9E'
WHITE = 'wall:EBEAE6'
MIST = 'wall:CACBC9'
CARBON = '292F34'
GLASS = 'glass:B9D9DF'
SEAL = '41494F'
LAMP = 'light:FFF8E9'
FLOOR = 'floor:B8B4AC'
SAFFRON = 'E9B33B'


def boarding_bridge(g, door):
    """Called at the fixed-link placement point in jetways.build()."""
    import wingin_bridges as bridge
    from wingin_stairs import landing
    if not door or not bridge.boarding_bridge(g,door):return False
    path=bridge.points(g,door)
    kit.world.setdefault('winginBridges',[]).append(dict(
        gate=g.number,sill=path[0],elbow=path[4],entry=path[-1],top=landing(g)))
    if g.number in (1,36):
        x,y,z=path[0]
        # Aim through the near chord. Aiming deeper into the sleeve
        # would send the first forward step towards the hood's side jamb.
        u,v,_=path[2]
        name='wingin_n_gate' if x<0 else 'wingin_s_gate'
        label=('北' if x<0 else '南')+f'翼国际到达 · {g.number} 号廊桥'
        spot(name,label,x,y,z,degrees(atan2(u-x,v-y)),-7)
    return True


def _deck(a,b,lo,hi,material=FLOOR,depth=.42):
    """A level walk without duplicate end faces at abutting cross sections."""
    a,b=sorted((a,b))
    kit.continuous_x(((a+b)/2,(lo+hi)/2,U-depth/2),(b-a,hi-lo,depth),material)
    walk(a,lo,b,hi,U)


def _screen(a,b,*,glass=True,base=0,top=3.07,thick=.09,ends=(True,True)):
    """Full-height partition or an infill above a balustrade. Footprints
    always follow the outer face of the channel, not the centre of a pane.
    """
    u,v=a
    x,y=b
    assert x==u or y==v
    if glass:
        bottom=base+.133
        quad((u,v,U+bottom),(x,y,U+bottom),(x,y,U+top-.054),(u,v,U+top-.054),GLASS)
        dt=.034/(abs(x-u)+abs(y-v))
        p,q=dt*(x-u),dt*(y-v)
        for h,d,m in ((base+.068,.136,ALLOY),(top-.03,.06,STEEL)):
            beam((u+p,v+q,U+h),(x-p,y-q,U+h),thick,d,m)
        n=max(1,round((abs(x-u)+abs(y-v))/2.34))
        for j in range(n+1):
            if (j==0 and not ends[0]) or (j==n and not ends[1]):continue
            t=j/n
            box((u+t*(x-u),v+t*(y-v),U+(base+top)/2),(.072,.072,top-base),
                STEEL,caps=(False,False))
        h=max(1.252,base+.26)
        beam((u+p,v+q,U+h+.0165),(x-p,y-q,U+h+.0165),.006,.033,'metal:7E9093')
    else:
        beam((u,v,U+(base+top)/2),(x,y,U+(base+top)/2),thick,top-base,WHITE)
        beam((u,v,U+base+.063),(x,y,U+base+.063),thick+.014,.126,ALLOY)
    if base==0:
        r=thick/2+.007
        block(min(x,u)-r,min(y,v)-r,max(x,u)+r,max(y,v)+r,U)


def _suspended(x,y,h,normal,width,key,ratio,*,back=None,roof=3.07):
    height=(width-.032)/ratio+.032
    lightbox((x,y,U+h),width,height,normal,key,back,depth=.104)
    nx,ny=normal
    for s in (-1,1):
        px,py=x-s*ny*width*.38,y+s*nx*width*.38
        end=roof(py) if callable(roof) else roof
        if end>h+height/2:
            tube((px,py,U+h+height/2),(px,py,U+end),.016,ALLOY,6,caps=(False,False))
            box((px,py,U+end-.009),(.085,.071,.032),STEEL,caps=(True,False))


def _platform_doors(side,index,branch):
    """A 2.40 m clear screen opening for each working car. At the first
    opening the existing map stays directly overhead. The second gets the
    photographed four-language notice. The two glass runs never span a door.
    """
    from airside import screen_rail, floor_mark, platform_sill
    stop=STOPS[index]
    f=1-2*branch
    y=TRACKS[branch]+f*1.58
    def coord(u):return side*(stop+u)
    a=-4.029
    for off in ARRIVAL_OFFSETS+(None,):
        b=off+1.20 if off else -24.66
        screen_rail((coord(a),y,0),(coord(b),y,0),U,2.31)
        l,r=sorted((coord(a),coord(b)))
        block(l,y-.103,r,y+.103,U)
        count=max(1,round((a-b)/2.15))
        for i in range(1,count):
            box((l+i*(r-l)/count,y,U+1.219),(.066,.115,2.438),STEEL)
        if off is None:break
        a=off-1.20
        x=coord(off)
        for k in (-1,1):
            px=x+k*1.226
            box((px,y,U+1.22),(.182,.174,2.44),'metal:657079')
            box((px,y+f*.096,U+1.16),(.136,.021,2.32),SEAL)
            box((px-k*.07,y+f*.098,U+1.117),(.021,.022,2.234),'B04038')
            box((px,y+f*.112,U+1.91),(.056,.014,.529),'light:A2C9B9')
            sign((x+k*1.543,y+f*.008,U+1.476),.231,.296,(0,f),'wingin_film_door')
            floor_mark(px,y+f*.954,U+.006,.046,1.019,SAFFRON)
            floor_mark(px+k*.134,y+f*1.449,U+.006,.31,.041,SAFFRON)
            block(px-.093,y-.124,px+.093,y+.124,U)
        box((x,y,U+2.246),(2.254,.175,.14),ALLOY)
        box((x,y+f*.071,U+2.16),(2.218,.074,.032),SEAL)
        platform_sill(x,TRACKS[branch],f)
        if index and off==ARRIVAL_OFFSETS[1]:
            direction='left' if side*f<0 else 'right'
            key='wingin_panel_'+('tip' if branch else 'mid')+'_'+direction
            lightbox((x,y+f*.146,U+2.59),2.76,.638,(0,f),key,depth=.084)
    end=coord(-24.66)
    mid=coord((-24.66-17.88)/2)
    kit.continuous_x((mid,y,U+2.44),(6.78,.14,.24),'394C5C')
    kit.continuous_x((coord((-24.66-17.86)/2),y+f*.297,U+.015),(6.8,.27,.03),SAFFRON)
    quad((end,y+f*.162,U),(end,y+f*.432,U),(end,y+f*.432,U+.03),(end,y+f*.162,U+.03),SAFFRON)
    for k in range(30):
        floor_mark(coord(-8.66-k*.535),y+f*.297,U+.032,.011,.252,'997E43')
    box((end,y,U+1.32),(.143,.164,2.64),ALLOY)
    block(end-.072,y-.083,end+.072,y+.083,U)


def _separation(side,index):
    """Isolate the stair void on three sides. Do not put a barrier across
    the landing: the full centre lane remains the original departure route.
    At each remote stop the unused face doubles as a screened return aisle.
    """
    x=side*STOPS[index]
    nose=x-4*side
    foot=x-16*side
    far=x+17.83*side
    low,high=STAIR_Y-1.42,STAIR_Y+1.42
    for edge,inner,branch in ((86.58,low,0),(94.67,high,1)):
        _screen((foot,inner),(nose,inner),base=1.09,ends=(False,False))
        if index in (0,branch+1):
            _screen((nose,edge),(nose,inner))
        else:
            _screen((nose,inner),(far,inner),ends=(True,False))
    _screen((foot,low),(foot,high),base=1.09)
    _screen((far,low if index==2 else 86.58),(far,high if index==1 else 94.67))


def _station(side,index):
    code=('n' if side<0 else 's')+str(index)
    stop=STOPS[index]
    x=stop*side
    c=STAIR_Y
    batch('wingin.platform.'+code,165)
    _separation(side,index)
    a=side*(stop-28.8)
    b=side*(stop-17.83)
    _deck(a,b,86.50,94.75,'floor:B5C2C7',.63)
    for branch,y in enumerate((86.58,94.67)):
        if index in (0,branch+1):
            _platform_doors(side,index,branch)
            u=side*(stop-24.66)
        else:
            u=b
        if index or branch:
            _screen((u,y),(a,y))
    if index:
        _screen((a,86.58),(a,94.67),glass=False)
    # The extra car occupies the terminal end of the old station. Match
    # the soffit without laying another face over the stock canopy.
    centre=x-side*(28.8+18.5)/2
    kit.continuous_x((centre,c,U+3.23),(10.3,15.68,.32),'roof:AAB6BA')
    for k in (-1,1):
        box((centre,c+k*7.74,U+2.997),(10.28,.34,.26),ALLOY)
        box((centre,c+k*7.74,U+2.823),(10.27,.22,.068),LAMP)
    if not index:
        _suspended(x-side*22.82,c,2.625,(side,0),4.032,'wingin_lit_transfer_up',8)
        spot('wingin_'+code[0]+'_main','北翼到达本馆站' if side<0 else '南翼到达本馆站',
             side*139.26,c,U,-90*side,4)
    else:
        # Stop 2 boards on the low-Y face, Stop 3 on the high-Y face.
        signnormal=1 if index==1 else -1
        y=88.75 if index==1 else 92.5
        label=('北' if side<0 else '南')+'翼到达'+('中间站' if index==1 else '先端站')
        spot('wingin_'+code[0]+('_mid' if index==1 else '_tip'),label,
             side*(stop-18.9),y,U,180 if index==1 else 0,7)
        # Reassurance on the waiting-room wall, clear of the door header.
        sx=a+side*.108
        block(a-.16,c-.82,a+.16,c+.82,U)
        box((a+side*.077,c,U+1.67),(.075,1.584,.933),CARBON)
        sign((sx+side*.012,c,U+1.67),1.509,.849,(side,0),'wingin_lcd_service')
        _suspended(x-side*20.54,c+signnormal*2.735,2.628,(side,0),2.257,
                   'wingin_way_arrive_'+('left' if signnormal*side>0 else 'right'),5.5)
    batch('wingin.ceiling.station.'+code,87)
    for t in (-1,1):
        for j in range(3):
            px=x-side*(19.53+3.62*j)
            box((px,c+t*2.12,U+3.029),(3.266,.249,.082),ALLOY)
            box((px,c+t*2.12,U+2.961),(3.203,.166,.054),LAMP)


def _return(side,index):
    """An enclosed turn past the buffer, then the screened side of the
    platform. Direct lines have no intermediate transfer between trains.
    """
    stop=STOPS[index]
    code=('n' if side<0 else 's')+str(index)
    batch('wingin.return.'+code,127)
    x=side*(stop+17.83)
    a=side*(stop+23.54)
    b=side*(stop+28.51)
    lo,hi=(STAIR_Y+1.42,94.67) if index==1 else (86.58,STAIR_Y-1.42)
    _deck(x,a,lo,hi)
    _deck(a,b,BACK,hi)
    _screen((x,lo),(a,lo),ends=(index==2,False))
    _screen((x,hi),(b,hi),ends=(index==1,True))
    _screen((a,BACK),(a,lo))
    _screen((b,BACK),(b,hi),glass=False)
    # Upper cove stops at the outside face of the existing roof fascia.
    p=side*(stop+18.50)
    kit.continuous_x(((p+a)/2,(lo+hi)/2,U+3.17),(abs(a-p),hi-lo,.20),MIST)
    kit.continuous_x(((a+b)/2,(BACK+hi)/2,U+3.17),(abs(a-b),hi-BACK,.20),MIST)
    _suspended((a+b)/2,BACK+.56,2.62,(0,-1),3.041,'wingin_way_arrive_up',5.5)
    _suspended((a+b)/2,(lo+hi)/2,2.60,(0,-1),2.735,
               'wingin_way_arrive_'+('left' if side>0 else 'right'),5.5)
    batch('wingin.lights.return.'+code,90)
    for t in (.23,.60,.9):
        box(((a+b)/2,BACK+(hi-BACK)*t,U+3.048),(2.077,.277,.044),LAMP)
    box(((a+x)/2,(lo+hi)/2,U+3.046),(2.91,.166,.048),LAMP)


def build():
    """Place after airside and the apron, before terminal clearance."""
    import wingin_stairs, wingin_galleries, wingin_lifts
    kit.world['shuttle'].update(arrivalOffsets=ARRIVAL_OFFSETS,arrivalTriggerY=TRIGGERS)
    for side in (-1,1):
        for i in range(3):
            _station(side,i)
            if i:_return(side,i)
    wingin_stairs.build()
    wingin_galleries.build()
    wingin_lifts.build()

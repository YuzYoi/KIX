"""Separate international connection from the apron promenade to 2F retail.

International transfers pass a dedicated security check before the airside
shops. The entrance and the white wall of information screens are based on
the operator's photo sequence and the new floor plan at
https://locally.matcha-jp.com/en/27026
https://www.mlit.go.jp/koku/content/001982331.pdf#page=7
https://www.kansai-airport.or.jp/en/flight/route/transit_t1 .
The dog-leg, public-facing checkpoint furniture and short 3F-2F shaft are
a fitted reconstruction. No accurate dimensioned public section was found
for that connection. The 3F cross passage runs below the upper end of the
north DEPARTURE stair without joining its landing or the passport hall.
"""
import kit
from kit import batch, box, tube, quad, beam, block, sign
from ingress_fit import (F2, F3, SIDES, SILVER, METAL, TRIM, PEARL, PLASTER, CLOUD,
                         GLASS, deck, board, panel, segment, patch, slot,
                         ceiling, dots, decal)
from ingress_stairs import TRANSFER, T_BOTTOM, T_TOP

A, B, X = -50.4, -40.8, -45.6
L, R = -75.6, -70.2
NEAR, FAR = 63.7, 65.8
TOP = F3+3.48
LOW = F3+2.46
BASE = F2+3.10
MIST = 'wall:D7D6D2'
BLUE = 'metal:33526C'
CHARCOAL = '292F34'


def _wall(x,y,u,v,z,h,base=True):
    """Full-height closure in the correct floor's collision set."""
    panel(x,y,u,v,z,h,MIST)
    block(x-.013,y-.013,u+.013,v+.013,z)
    if base:
        # Stop each kick plate at the inside face of a return.
        dx,dy=(-.004,.004) if u-x>v-y else (.004,-.004)
        panel(x-dx,y-dy,u+dx,v+dy,z,z+.126,METAL,(False,True))


def _arch(x,y,s):
    # Display-only public check lane. The visible bags path is a ribbed
    # roller table with a box opening, lift-off trays and a return shelf.
    for k in SIDES:
        u=x+k*.764
        box((u,y,F3+1.141),(.14,.617,2.282),PEARL,caps=(False,False))
        box((u,y+.309,F3+1.172),(.093,.018,2.154),BLUE)
        box((u,y+.322,F3+1.993),(.044,.011,.271),'light:6CCBAB')
        box((u,y,F3+.036),(.216,.782,.072),METAL,caps=(False,True))
        block(u-.108,y-.391,u+.108,y+.391,F3)
    box((x,y,F3+2.341),(1.673,.626,.142),BLUE)
    box((x,y+.318,F3+2.34),(.321,.016,.065),'172830')
    for j in range(5):
        box((x+(j-2)*.055,y+.329,F3+2.343),(.037,.008,.027),'light:77CB8D')
    u=x+1.58*s
    block(u-.623,y-3.045,u+.623,y+3.045,F3)
    for h,w,d,m in ((.218,.918,.145,METAL),(.665,1.137,.091,SILVER)):
        box((u,y,F3+h),(w,6.08,d),m)
    for k in SIDES:
        for j in (-2.82,-.95,.95,2.82):
            box((u+.393*k,y+j,F3+.319),(.077,.077,.634),METAL,caps=(False,False))
        box((u+.556*k,y,F3+.770),(.044,6.086,.157),SILVER)
        for j in range(14):
            v=y+k*(1.061+j*.142)
            tube((u-.543,v,F3+.751),(u+.543,v,F3+.751),.058,METAL,7,caps=(False,False))
        box((u+k*.539,y,F3+1.115),(.155,1.977,.881),PEARL)
        box((u+k*.541,y+.995,F3+1.135),(.123,.026,.782),BLUE)
    box((u,y,F3+1.616),(1.235,1.994,.146),PEARL)
    box((u,y,F3+.796),(.932,1.968,.04),CHARCOAL)
    for j in range(12):
        box((u+(j-5.5)*.077,y+.9,F3+1.185),(.074,.041,.713),TRIM)
    v=y+2.311
    for j in range(4):
        # Stacked, with a single full-height lip on the visible top tray.
        h=F3+.806+j*.046
        high=.084 if j==3 else .046
        box((u,v,h+.013),(.666,.48,.026),'707E89')
        for k in SIDES:
            box((u+k*.345,v,h+high/2),(.024,.517,high),'8896A2')
            box((u,v+k*.25,h+high/2),(.664,.020,high),'9DA9B1')
    # Glazed ends and a low middle rail keep both entrances intelligible
    # from the gallery. The circulation surfaces end at the occupied posts.
    a,b=sorted((u+s*.608, (A+.08 if s<0 else B-.08)))
    for z in (.14,1.18):
        box(((a+b)/2,y,F3+z),(b-a,.077,.06),SILVER)
    segment(a,y,b,y,F3+.17,F3+1.15,GLASS)
    # Shallow tray storage on the wall side of the return roller table.
    # This closes the slit between the cabinet and the main roof bearing.
    for k in SIDES:
        v=y+k*1.521
        box(((a+b)/2,v,F3+.421),(b-a-.026,2.91,.842),PEARL,caps=(False,True))
        box(((a+b)/2,v,F3+.861),(b-a-.018,2.927,.038),SILVER)
    block(a,y-3.04,b,y+3.04,F3)
    for dy in (-2.9,0,2.9):
        p=x-.834*s
        tube((p,y+dy,F3),(p,y+dy,F3+1.025),.043,METAL,8,caps=(False,True))
    for h in (.22,1.01):
        box((x-.834*s,y,F3+h),(.048,5.807,.051),SILVER)
    block(x-.834*s-.048,y-2.947,x-.834*s+.048,y+2.947,F3)


def _fids():
    """Six independently framed LCDs with six inset cells of a common image."""
    x=X
    y=NEAR+.160
    box((x,NEAR+.081,F3+2.825),(2.641,.026,.356),TRIM)
    board(x,NEAR+.14,F3+2.825,2.966,.633,(0,1),'way_gates',depth=.114)
    for i in range(3):
        for j in range(2):
            u=x+(1-i)*1.377
            z=F3+2.081-j*.791
            box((u,y-.033,z),(1.373,.106,.788),TRIM)
            sign((u,y+.023,z),1.342,.754,(0,1),'ingress_lcd_transfer')
            kit.cur.uv[len(kit.cur.f)-1]=[
                ((i+a)/3,1-(j+b)/2) for a,b in
                ((.005,.99),(.995,.99),(.995,.01),(.005,.01))]
    for d in SIDES:
        u=x+d*2.037
        box((u,y-.017,F3+.502),(.056,.047,.788),SILVER)
    block(x-2.60,NEAR+.13,x+2.60,NEAR+.214,F3)
    for dy in (.12,.188):
        tube((x-2.58,NEAR+dy,F3+.119),(x+2.58,NEAR+dy,F3+.119),.018,SILVER,8)
    for i in range(-2,3):
        u=x+i*1.17
        tube((u,NEAR+.074,F3+.119),(u,NEAR+.18,F3+.119),.015,SILVER,8,caps=(False,False))
    block(x-2.089,NEAR+.077,x+2.089,NEAR+.2,F3)


def _room():
    batch('ingress.transit.gallery',126)
    deck(A,NEAR,B,94.50)
    ceiling(A,NEAR,B,94.5,TOP)
    # The portal is never backed by a wall. Jamb width is carried down
    # to the toe plate so both equipment bays stay outside the passage.
    _wall(A,NEAR,A+.084,NEAR+.082,F3,TOP)
    _wall(A,FAR,A+.086,94.5,F3,TOP)
    _wall(B-.08,NEAR,B,94.5,F3,TOP)
    _wall(A+.084,NEAR,B-.08,NEAR+.078,F3,TOP)
    for a,b in ((A+.086,X-2.854),(X+2.854,B-.08)):
        _wall(a,94.325,b,94.5,F3,TOP)
    panel(X-2.854,94.327,X+2.854,94.496,F3+2.75,TOP,'wall:DFDDDA',(True,False))
    panel(A,94.38,B,94.46,TOP,F3+7.1,'wall:DDDEDB')
    for s in SIDES:
        # The back of this sign points into the separate, screened room.
        u=X+s*3.73
        box((u,94.796,F3+1.469),(.347,.584,2.938),TRIM,caps=(False,True))
        block(u-.178,94.5,u+.178,95.089,F3)
        key='ingress_panel_transfer_'+('left' if s==1 else 'right')
        sign((u+s*.176,94.796,F3+1.711),.551,1.264,(s,0),key)
        _arch(X+s*1.855,79.29,s)
    panel(X-1.08,79.23,X+1.08,79.35,F3,F3+1.094,PEARL,(False,True))
    segment(X-1.06,79.29,X+1.06,79.29,F3+1.094,F3+1.818,GLASS)
    box((X,79.29,F3+1.836),(2.16,.065,.036),SILVER)
    block(X-1.08,79.23,X+1.08,79.35,F3)
    # The roof support on the boundary is shared with the north hall.
    # Interior seams and high-impact hinges match the plain transfer lobby.
    for x in (A+.092,B-.086):
        for j in range(15):
            box((x,66.14+j*1.957,F3+1.781),(.009,.008,3.291),'A2A29F')
    board(X,94.568,F3+3.107,3.151,.675,(0,1),'way_transfer',depth=.146)
    board(X,82.976,F3+2.84,2.481,.692,(0,1),'way_security',TOP)
    _fids()
    # Flat grilles and a small closed ceiling mount visible beside the LCDs.
    for x in (X-3.6,X+3.6):
        for y in (66.6,75.0,88.3):
            box((x,y,TOP-.011),(.562,.562,.022),SILVER,caps=(True,False))
            box((x,y,TOP-.037),(.508,.508,.032),PLASTER)
        tube((x,65.17,TOP),(x,65.17,TOP-.097),.117,PEARL,10)
        tube((x,65.17,TOP-.097),(x,65.17,TOP-.196),.082,TRIM,10)
    dots('transit.room',[(X+dx,66.24+3.24*i,TOP)
                         for dx in (-3.0,0,3.0) for i in range(9)])


def _passage():
    batch('ingress.transit.dogleg',103)
    deck(L,T_TOP,R,FAR)
    deck(R,NEAR,A,FAR)
    ceiling(L,T_TOP,R,FAR,TOP)
    ceiling(R,NEAR,A,FAR,LOW)
    # The north 4F carrier descends toward smaller Y. At y=63.70 the
    # previous contact skin is ~2.65 m above 3F, so use a lowered 2.46 m
    # cross passage below that one run. Both ends have continuous lintels.
    for x in (A,R):
        segment(x,NEAR,x,FAR,LOW,TOP,MIST)
    _wall(L,T_TOP,L+.083,FAR,F3,TOP)
    _wall(R-.116,T_TOP,R-.074,NEAR+.079,F3,TOP)
    _wall(R-.074,NEAR,A,NEAR+.079,F3,LOW)
    _wall(L+.083,FAR-.07,R-.004,FAR,F3,TOP)
    _wall(R,FAR-.07,A,FAR,F3,LOW)
    for i in range(10):
        x=R+.99+1.98*i
        box((x,NEAR+.081,F3+1.284),(.009,.011,2.288),'999A97')
        box((x,FAR-.074,F3+1.284),(.009,.012,2.288),'999A97')
    # A flush wall arrow at the second turn, outside the low soffit.
    box((L+.095,64.39,F3+1.448),(.047,2.032,.279),TRIM)
    board(L+.157,64.39,F3+1.448,2.283,.506,(1,0),'way_gates_left',depth=.11)
    block(L+.083,63.24,L+.214,65.54,F3)
    for s in SIDES:
        decal(TRANSFER+s*.95,T_TOP+1.847,F3+.007,1.199,.236,(0,-1),'film_tactile')
    batch('ingress.ceiling.underpass',97)
    for i in range(6):
        x=R+3.30*i
        slot(x+.09,64.743,x+3.212,64.743,LOW,width=.097)
    dots('transit.landing',[(TRANSFER+s*1.367,54.3+i*3.188,TOP)
                            for s in SIDES for i in range(4)])


def _lower():
    batch('ingress.transit.link',104)
    # The landlord's x=-70.2 wall already has the 36.60...40.80 aperture
    # below 3.10 and owns the full 2F landing east of that threshold.
    deck(L,35.8,R,T_BOTTOM,z=F2,material='floor:D3CABD')
    ceiling(L,35.8,R,T_BOTTOM,BASE)
    _wall(L,35.8,L+.084,T_BOTTOM,F2,BASE)
    _wall(L+.084,35.8,R-.011,35.889,F2,BASE)
    for a,b in ((35.889,36.60),(40.80,T_BOTTOM)):
        _wall(R-.121,a,R-.018,b,F2,BASE)
    for y in (36.6,40.8):
        v=y+(.042 if y<39 else -.042)
        panel(R-.128,v-.042,R-.010,v+.042,F2,BASE,SILVER)
        block(R-.128,v-.042,R-.010,v+.042,F2)
    for x in (L+.079,R-.119):
        quad((x,T_BOTTOM,F2),(x,T_TOP,F3),(x,T_TOP,TOP),(x,T_BOTTOM,BASE),PLASTER)
    quad((L,T_BOTTOM,BASE),(L,T_TOP,TOP),(R,T_TOP,TOP),(R,T_BOTTOM,BASE),CLOUD)
    box((TRANSFER,35.895,F2+1.84),(2.355,.029,.328),TRIM)
    board(TRANSFER,35.953,F2+1.84,2.649,.596,(0,1),'way_gates_left',depth=.113)
    block(TRANSFER-1.325,35.889,TRANSFER+1.325,36.012,F2)
    # Narrow split-line trim at the previous threshold, on our side only.
    patch(R-.138,36.685,R,40.715,F2+.004,SILVER)
    for s in SIDES:
        x=TRANSFER+s*1.874
        beam((x,T_BOTTOM,BASE-.059),(x,T_TOP,TOP-.059),.062,.057,SILVER)
    batch('ingress.ceiling.transit.link',108)
    for i in range(5):
        t=.105+i*.194
        y=T_BOTTOM+(T_TOP-T_BOTTOM)*t
        z=BASE+(TOP-BASE)*t-.064
        slot(TRANSFER-1.744,y,TRANSFER+1.744,y,z)
        # Small steel feet touch the inclined liner at both ends.
        for d in SIDES:
            box((TRANSFER+1.693*d,y,z+.039),(.067,.063,.085),SILVER)
    for x in (TRANSFER-1.364,TRANSFER+1.364):
        slot(x,36.337,x,40.723,BASE)


def build():
    _room()
    _passage()
    _lower()

"""T1 3F north and south mezzanines above the departure gates.

The split in each plan is visible on the operator's March release and the
handout photographed before the South name change. The north service pocket
and the transition from solid wall to glazing use the *later* floor guide:
https://prtimes.jp/main/html/rd/p/000000369.000045236.html
https://ci159.com/kansai-airport-202605/  (IMG_1519-2)
https://neopoint-travel.com/airportlounge/kix-airside-lounge
The terminal report confirms two independent stepped, airfield-side plans
outside the arrivals circulation. Its diagram is not a dimension drawing:
https://kar.or.jp/review/wp-content/uploads/2026/11/スライド30-scaled.png
https://b0y0.com/blog/articles/76  (south window and end elevation)
https://blog.ruikorea.com/kixlounge/  (north window mullions)
Roof reference: References/01_Piano/Drawings/04_Details/p101_KAN__173.pdf
and wing_details.diaphragm. Main overhead rib underside goes from +2.54 m
to +2.28 m over the last 1.05 m. The apron head is splayed to stay within
the steelwork. Glazing divisions, bearing lines, casework and soffit joints
are reconstructions, not surveyed physical details.
"""
from math import ceil, floor
from random import Random
from kit import batch, quad, box, block, tube, beam, duplicate, prototype
from card_fit import (F2, F3, LAND, WINDOW, N_LENGTH, CEILING, SILL, REVEAL,
                      SIDES, NORTH, SATIN, STEEL, DARK, CHROME, GLASS,
                      WHITE, LAMP, patch, deck, panel, screen)

STONE='floor:949493'
EDGE='metal:C8C9C6'
SOFFIT='wall:E5E4DC'
PLINTH='metal:9C988F'


def _weft(key,w,h):
    """Flecks in the coffee-coloured pile in the opening-season photographs.
    See https://averylives.com/kansai-airport-north-lounge-jcb-review/
    Each pale stitch is inset into its course, sharing the floor plane.
    """
    rng=Random(318+key)
    ground='floor:493C39'
    wool=('68504C','6C5751','796053','8E7568','9A8371','715B54')
    rows=round(h/.164)
    for j in range(rows):
        y=h*j/rows
        v=y+.023+rng.random()*.015
        x=0.
        u=.039+rng.random()*.13
        while u<w-.081:
            patch(x,y,u,v,0,ground)
            x=u+rng.uniform(.033,.064)
            patch(u,y,x,v,0,'floor:'+rng.choice(wool))
            u=x+rng.uniform(.161,.234)
        patch(x,y,w,v,0,ground)
        patch(0,v,w,h*(j+1)/rows,0,ground)


def _north_finish(s):
    """Unbroken carpet and tiles. No overlay extends beyond the shell notch."""
    left=s.span[0]
    for k,(x,y,u,v,n,m) in enumerate((
            (0.,4.00,6.80,9.60,3,2),(6.80,0.,12.60,9.60,3,4),
            (12.60,4.75,30.95,9.60,8,2),(30.95,5.70,N_LENGTH,9.60,2,2))):
        key='card.floor.carpet.north.'+str(k)
        prototype(key)
        w,h=(u-x)/n,(v-y)/m
        _weft(k,w,h)
        for i in range(n):
            for j in range(m):
                duplicate(key,(left+x+w*i,LAND+y+h*j,F3),96)
    def tile(x,y,u,v,m):
        patch(left+x,LAND+y,left+u,LAND+v,F3,'floor:'+m)
    batch('card.floor.carpet.north.office',91)
    tile(25.14,0.,30.95,4.65,'94857A')
    batch('card.slab.stone.north',99)
    tile(12.60,0.,25.14,4.75,'827770')
    tile(25.14,4.65,30.95,4.75,'827770')
    tile(30.95,0.,N_LENGTH,5.70,'827770')


def _roof(a,b,x1):
    """The head of the frame tucks under the white wing rib."""
    h,k=F3+CEILING,F3+SILL
    for lo,hi,l,r in ((b,REVEAL,h,h),(REVEAL,WINDOW,h,k)):
        quad((a,lo,l),(a,hi,r),(x1,hi,r),(x1,lo,l),SOFFIT)
        quad((a,lo,l+.046),(x1,lo,l+.046),(x1,hi,r+.046),(a,hi,r+.046),EDGE)
        for x in (a,x1):
            quad((x,lo,l),(x,hi,r),(x,hi,r+.046),(x,lo,l+.046),EDGE)
    for y,z in ((b,h),(WINDOW,k)):
        quad((a,y,z),(x1,y,z),(x1,y,z+.046),(a,y,z+.046),EDGE)
    # Narrow return conceals the heads of the window liners. It is part of
    # the frame, clear of lamp housings and the adjacent pitched ceiling.
    panel(a,WINDOW-.126,x1,WINDOW-.048,k-.004,k+.029,EDGE)


def _wall(a,b,u,v,*,sloped=False):
    """All four physical faces lie within the room's 10 cm structural band."""
    h=F3+CEILING
    if not sloped:
        panel(a,b,u,v,F3,h,'wall:D2D1CC',caps=(False,False))
    else:
        # A cut gable as the end of the vault, not a rectangular wall
        # projecting through the shallow cap at the luggage counter.
        panel(a,b,u,REVEAL,F3,h,'wall:D5D4CF',caps=(False,False))
        for x in (a,u):
            quad((x,REVEAL,F3),(x,v,F3),(x,v,F3+SILL),(x,REVEAL,h),WHITE)
        quad((a,v,F3),(u,v,F3),(u,v,F3+SILL),(a,v,F3+SILL),WHITE)
    block(a,b,u,v,F3)


def _window(a,b,first):
    """Slim anodized cap and low transom, apron sight line clear at eye level.
    No second opaque skin is added behind the existing curved terminal glass.
    """
    h=F3+SILL
    lo=F3+.111
    m=WINDOW-.047
    xs=[a]+[first+j*1.80 for j in range(-6,32) if a+.20<first+j*1.8<b-.20]+[b]
    for x,u in zip(xs,xs[1:]):
        quad((x,m,lo),(u,m,lo),(u,m,h-.039),(x,m,h-.039),GLASS)
    for j,x in enumerate(xs):
        large=abs((x-first)/7.2-round((x-first)/7.2))<.001
        w=.083 if large or j in (0,len(xs)-1) else .037
        if j==0:x+=w*.5
        if j==len(xs)-1:x-=w*.5
        box((x,m,F3+.5*SILL),(w,.085,SILL),STEEL,caps=(False,False))
        box((x,m-.046,F3+1.142),(.012,.006,1.994),SATIN)
    panel(a,WINDOW-.098,b,WINDOW,F3,lo,PLINTH,caps=(False,True))
    panel(a,WINDOW-.089,b,WINDOW-.004,h-.040,h,DARK,caps=(True,False))
    panel(a,WINDOW-.092,b,WINDOW-.002,F3+.604,F3+.635,STEEL)
    block(a,WINDOW-.100,b,WINDOW,F3)


def _envelope(s):
    a,b=s.span
    k=s.notch
    q=a+k if s is NORTH else b-k
    split=LAND+s.cut
    # The two rectangles meet along a single longitudinal cut. The footprint
    # is identical across BRep, material and walking surface.
    batch('card.slab.'+s.key,203)
    lo,hi=(q,b) if s is NORTH else (a,q)
    end0,end1=(a,q) if s is NORTH else (q,b)
    deck(lo,LAND,hi,WINDOW)
    deck(end0,split,end1,WINDOW)
    if s is NORTH:
        _north_finish(s)
    batch('card.shell.'+s.key,201)
    _roof(lo,LAND,hi)
    _roof(end0,split,end1)
    _wall(lo,LAND,hi,LAND+.093)
    _wall(end0,split,end1,split+.093)
    if s is NORTH:
        _wall(a,split+.093,a+.092,WINDOW,sloped=True)
        _wall(q,LAND+.093,q+.092,split)
        # Smoke-room and the end booth shown as a solid, apronside bay.
        u=a+7.86
        panel(a+.092,WINDOW-.095,u,WINDOW,F3,F3+SILL,'wall:C4C2BA',caps=(False,False))
        block(a,WINDOW-.099,u,WINDOW,F3)
        _window(u,b,a+12.7)
    else:
        _wall(b-.092,split+.093,b,WINDOW,sloped=True)
        _wall(q-.092,LAND+.093,q,split)
        _window(a,b-.092,a+5.0)
    # Solid landside elevation. The apron wall parallels the arrival hall,
    # with no accidental door into its border-control queues.
    for x,y,u in ((lo,LAND,hi),(end0,split,end1)):
        for k in range(1,ceil((u-x)/1.80)):
            r=x+k*1.8
            box((r,y-.004,F3+1.23),(.007,.008,2.438),'999994')
        panel(x,y-.015,u,y,F3,F3+.101,PLINTH,caps=(False,True))
    _under(s,lo,LAND,hi,'main')
    _under(s,end0,split,end1,'end')


def _under(s,a,y,b,tag):
    """Lintels and pale two-way service ceiling seen from the gate desks."""
    bottom=F3-.44
    batch('card.bearers.'+s.key+'.'+tag,115)
    span=b-a
    for v in (y+.123,WINDOW-.137):
        box(((a+b)*.5,v,bottom-.049),(span,.233,.098),EDGE,caps=(True,False))
        box(((a+b)*.5,v,bottom-.098),(span,.165,.013),SATIN)
    # The actual gate furniture occupies two rows. Landing supports are
    # deliberately on the clear side, with ties on the window side.
    for j in range(ceil((a+.24)/7.2),floor((b-.24)/7.2)+1):
        x=7.2*j
        beam((x,y+.246,bottom-.046),(x,WINDOW-.258,bottom-.046),.177,.092,STEEL)
        p=WINDOW+.034
        tube((x,p,bottom+.141),(x,p,F3+2.339),.036,CHROME,7)
        box((x,p-.041,bottom+.154),(.144,.146,.143),STEEL)
        if j%2==0 and y==LAND and abs(x)>112 and abs(x-144)>.1:
            _post(x,101.094)
    # Slim strips between bearer bays rather than luminous floor polygons.
    batch('card.lights.under.'+s.key+'.'+tag,103)
    count=ceil(span/4.4)
    for i in range(count):
        x=a+(i+.5)*span/count
        if abs(x-round(x/7.2)*7.2)<.91:
            x+=.94
        if x>b-.79:
            x-=1.87
        for v in ([y+1.74,WINDOW-1.72] if y==LAND else [y+2.92]):
            panel(x-.683,v-.076,x+.683,v+.076,bottom-.039,bottom,DARK,caps=(True,False))
            panel(x-.633,v-.056,x+.633,v+.056,bottom-.051,bottom-.038,LAMP,caps=(True,False))


def _post(x,y,cap=.531):
    """Circular collar and sleeve, both bearing on the original 2F slab."""
    top=F3-cap
    for a,b,r,mat in ((F2,F2+.083,.244,CHROME),(F2+.083,F2+.187,.21,SATIN),
                      (F2+.187,top-.175,.169,WHITE),(top-.175,top-.04,.209,SATIN),
                      (top-.04,top,.253,STEEL)):
        tube((x,y,a),(x,y,b),r,mat,14,caps=(False,True))
    block(x-.246,y-.246,x+.246,y+.246,F2)


def _porch(s):
    """Open elevator/stair vestibules. Keep the shaft void out of the slab."""
    a,b=s.porch
    l,d,r,t=s.shaft
    batch('card.landing.'+s.key,181)
    if s is NORTH:
        deck(a,LAND,b,WINDOW,F3,STONE)
        deck(l,t,r,WINDOW,F3,STONE)
        screen((a+.052,WINDOW-.059),(r-.067,WINDOW-.059),F3,1.775,hand=-1)
        screen((r-.067,WINDOW-.059),(r-.067,t+.028),F3,1.775,hand=-1,post_a=False)
        screen((b-.060,s.stair_y+.981),(b-.060,d-.029),F3,1.772,hand=1)
    else:
        deck(a,LAND,b,d,F3,STONE)
        deck(r,d,b,WINDOW,F3,STONE)
        screen((a+.061,LAND+.058),(a+.061,s.stair_y-.980),F3,1.773,hand=-1)
        screen((r+.056,t-.007),(r+.056,WINDOW-.063),F3,1.759,hand=-1)
        screen((r+.056,WINDOW-.063),(b-.059,WINDOW-.063),F3,1.759,hand=-1,post_a=False)
        # No usable lane behind the back of the lift shaft.
        screen((a+.058,s.stair_y+.981),(a+.058,d-.036),F3,1.764,hand=-1)
        screen((a+.058,d-.036),(l-.037,d-.036),F3,1.764,hand=-1,post_a=False)
        _post(125.65,101.095,.44)
    # The exterior soffit floats on the two stair stringers and the frame
    # of the lift bank. This lip is the edge of the deck, below walking level.
    box(((a+b)*.5,LAND+.069,F3-.219),(b-a,.145,.424),EDGE)
    batch('card.lights.lobby.'+s.key,88)
    for x in (a+.88,b-.88):
        for y in (LAND+2.03,LAND+5.35):
            box((x,y,F3-.464),(.669,.122,.048),DARK,caps=(True,False))
            box((x,y,F3-.493),(.604,.069,.011),LAMP,caps=(True,False))


def _reading_drops():
    # Shared site equipment with wing_details.waiting_areas(). These six
    # reading lights are carried by the mezzanine, so the feeds are clipped
    # at its underside rather than carried through it to the curved roof.
    batch('card.reading.feeds',60)
    for left in (-122.4,136.8,158.4):
        for x,y in ((left,108.13),(left+7.2,104.73)):
            box((x,y,F3-.466),(.141,.167,.052),'metal:93A3A7',caps=(True,False))
            for side in (-1,1):
                beam((x+side*.023,y,F2+3.377),(x+side*.043,y,F3-.487),
                     .012,.012,'metal:9B9E96')


def build():
    _reading_drops()
    for s in SIDES:
        _envelope(s)
        _porch(s)

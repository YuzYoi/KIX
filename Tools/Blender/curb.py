"""T1 public frontage, 13 August 2026 operating arrangement.

https://www.kansai-airport.or.jp/access/from-airport/bus
https://www.kansai-airport.or.jp/faq/216
https://www.kansai-airport.or.jp/access/from-airport/taxi
https://www.kansai-airport.or.jp/access/t2
KATE and ANA plans put the bus pavement immediately outside A–H, one
carriageway from the taxi island. Transfer to T2 remains at Aeroplaza.
For diagram registration, plan changes and photography see the component
modules. The 14.4 m grid, door and porch datums of this reconstruction
control all joints. Exact sizes and finishes are photographic estimates.
"""
from math import ceil
from kit import (batch, block, box, duplicate, lightbox, prototype, quad, spot,
                 tube, walk)
from terminal import B, DOORS, F1, F2, WALL, CHROME, GLASS, solid_intervals
from station import BUS_LINK
from curb_paving import BUS, TAXI, SILL, level
from underpass import PIERS
import curb_departure, curb_paving, curb_stairs, curb_stands, curb_tickets

SILL_CAP='metal:81878A'
LIGHT='light:FFF2D8'
STEEL='metal:B8BEBB'


def _doors():
    # See arrivals.bus_portal and glazing_e for the retracting leaves.
    # The 1F curtain wall stops at each frame, including the currency
    # window beside E. One sheet per light, even above the exit.
    batch('curb.arrivals.glass',273)
    openings=[]
    gaps=[]
    for i,x in enumerate(DOORS):
        e=i==4
        w=2.976 if e else 3.401
        a,b=x-w,x+(5.956 if e else w)
        openings.append((a,b))
        h=F1+(3.365 if e else 3.645)
        quad((a,-26.984,h),(b,-26.984,h),
             (b,-26.984,F2-.895),(a,-26.984,F2-.895),GLASS)
        for u in (x-w,x+w):
            box((u,-26.991,F1+3.002),(.105,.233,6.004),SILL_CAP,caps=(False,False))
        inner,outer=(.401,1.92) if e else (.423,2.024)
        for s in (-1,1):
            p,q=sorted((x+s*inner,x+s*outer))
            gaps.append((p,q))
            walk(p,SILL,q,-26.50,F1)
    for a,b in solid_intervals(-WALL,WALL,openings):
        # Divide long panes at the 2.4 metre mullions, not across the
        # siderooms on less than a full bay close to a sliding door.
        n=ceil((b-a)/2.4)
        for j in range(n):
            l=a+j*(b-a)/n
            r=a+(j+1)*(b-a)/n
            quad((l,-26.984,F1),(r,-26.984,F1),
                 (r,-26.984,F2-.895),(l,-26.984,F2-.895),GLASS)
            if j and abs(l-round(l/(B*2))*B*2)>.28:
                tube((l,-27.,F1),(l,-27.,F2-.895),.075,CHROME,8,caps=(False,False))
        box(((a+b)/2,-27.025,F1+.106),(b-a,.124,.212),SILL_CAP,caps=(False,True))
        box(((a+b)/2,-27.039,F1+1.088),(b-a,.093,.036),'metal:788F8D')
    for a,b in solid_intervals(-WALL,WALL,gaps):
        block(a,-27.11,b,-26.603,F1)
    for i in range(-5,6):
        u=i*2*B
        block(u-.324,-27.33,u+.324,-26.67,F1)
    # The mint returns and the two dark detector windows above the tracks
    # are seen in the wide view of exit B (PIXTA, Live Japan, a2001026).
    for i,x in enumerate(DOORS):
        e=i==4
        w=2.976 if e else 3.401
        batch('curb.arrivals.'+'ABCDEFGH'[i],155)
        box((x,-27.067,F1+(2.976 if e else 3.037)),
            (w*2-.096,.139,.778 if e else 1.221),'wall:A1C5B9')
        for s in (-1,1):
            u=x+s*(w-.16)
            box((u,-27.036,F1+1.219),(.227,.226,2.438),'wall:97BEB4',caps=(False,True))
            box((u,-27.037,F1+.07),(.231,.232,.14),SILL_CAP,caps=(False,True))
            u=x+s*(1.14 if e else 1.227)
            box((u,-27.11,F1+(2.355 if e else 2.451)),(.282,.146,.103),'293139')
            box((u,-27.186,F1+(2.352 if e else 2.448)),(.058,.008,.017),'light:63C7AF')
        box((x,-27.019,F1+(2.461 if e else 2.443)),(2*w-.271,.225,.241 if e else .152),SILL_CAP)
        # Denote the arrival level on entry, bus and rail on the reverse.
        lightbox((x,-27.211,F1+(2.975 if e else 3.053)),2.894,.69,(0,-1),
                 'arr_lit_landing1',depth=.135,trim=.022)
    _vinyl()


def _vinyl():
    # https://kaigai-note.com/kansai-airport-terminal1-map/
    # Real cut letters keep the centre panes optically clear. Use the
    # same type and stroke construction as the upper departures doors.
    try:
        import bpy
    except ImportError:
        return
    face=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf',check_existing=True)
    for label in ('1F',*'ABCDEFGH'):
        curve=bpy.data.curves.new('1F cut vinyl','FONT')
        curve.body=label
        curve.font=face
        curve.resolution_u=3
        ob=bpy.data.objects.new('1F cut vinyl',curve)
        bpy.context.collection.objects.link(ob)
        for n in (0,1):
            curve.offset=.013*n
            bpy.context.view_layer.update()
            m=ob.to_mesh()
            if not n:
                l,b=(min(v.co[k] for v in m.vertices) for k in range(2))
                r,t=(max(v.co[k] for v in m.vertices) for k in range(2))
            large=label=='1F'
            w,h=(.471,.343) if large else (.272,.33)
            z=F1+(1.588 if large else 1.112)
            key='curb.arrivals.film.'+label+str(n)
            prototype(key)
            for i,c in enumerate('ABCDEFGH'):
                if not large and label!=c:continue
                for normal in ((-1,) if c=='E' else (-1,1)):
                    y=(-26.665 if c=='E' else -26.843)+normal*(.019-n*.005)
                    pts=[(DOORS[i]-normal*w*((v.co.x-l)/(r-l)-.5),y,z+h*((v.co.y-b)/(t-b)-.5))
                         for v in m.vertices]
                    ids=[tuple(f.vertices) for f in m.polygons if f.normal.z>.9]
                    if ids:
                        import kit
                        kit.cur.add(pts,ids,'FAF8EB' if n else '17202C')
            duplicate(key,(0,0,0),97)
            ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(curve)


def _existing():
    # Ground contacts on existing station shelters and link columns.
    # Keep seats, side rails and all eight prototype bus-pier collars solid.
    batch('curb.contact',141)
    for s in (-1,1):
        for u in PIERS:
            x=s*u
            r=.623 if u==PIERS[0] else .808
            block(x-r,-41.66-r,x+r,-41.66+r,BUS)
        x=28*s
        block(x-2.819,-41.41,x+2.819,-40.863,BUS)
        for v in (-3.6,3.6):
            block(x+v-.185,-41.447,x+v+.185,-41.077,BUS)
        x=BUS_LINK+s*2.398
        for y in (-42.438,-39.42):
            block(x-.123,y-.123,x+.123,y+.123,BUS)
        tube((x,-39.42,BUS),(x,-39.42,BUS+.0205),.119,SILL_CAP,10,caps=(False,True))


def _beams():
    # Looking north from 8: painted beams, seats, recessed square lamps,
    # serrated liners and shallow exposed trays, visible in
    # https://quinniesodyssey.com/kix-to-kyoto-limousine-bus/
    # The 2F deck bottom belongs to forecourt.bridges, at F2 - 1.12 m.
    key='curb.lights.canopy'
    prototype(key)
    h=F2-1.12
    for x in (-3.6,3.6):
        box((x,-32.046,h-.176),(.294,9.85,.352),'wall:B3B6AE',caps=(True,False))
        box((x,-32.046,h-.385),(.412,9.85,.067),'metal:A2A7A4')
        for y in (-29.36,-34.817):
            box((x,y,h-.461),(.323,.354,.085),'metal:5F6667')
            box((x,y,h-.509),(.247,.277,.013),LIGHT,caps=(True,False))
    for y in (-30.743,-35.683):
        box((0,y,h-.287),(14.399,.105,.114),'metal:979F9D')
        box((0,y-.135,h-.303),(14.399,.081,.07),'metal:778687')
        for x in (-6,-2,2,6):
            box((x,y-.057,h-.135),(.041,.197,.273),STEEL,caps=(False,False))
    for x in (-7.123,-.06,7.122):
        box((x,-31.945,h-.054),(.087,9.81,.108),'metal:8F9595',caps=(True,False))
    for i in range(-9,9):
        duplicate(key,((i+.5)*B,0,0),131)


def _bridge_guides():
    # https://kaigai-note.com/kansai-airport-terminal1-map/
    # https://note.com/juicy_carp8036/n/n4ee452d8c12f
    # The split bridge has a distinct, forward-readable blade for each
    # descent. Keep it out of the through lane. Support details are inferred.
    # The ferries depart from the port; take bus 12 there from the pavement.
    for side,door in ((-1,'D'),(1,'E')):
        batch('curb.bridge.'+door,135)
        x,y=side*9.708,-41.157
        lightbox((x,y,F2+2.775),1.719,.625,(0,-1),
                 'curb_way_bridge_bus'+door,depth=.122,trim=.013)
        u=side*11.118
        box((u,y,F2+1.582),(.075,.086,3.164),SILL_CAP,caps=(False,False))
        box((side*10.986,y,F2-.174),(.339,.143,.353),STEEL)
        box((side*10.033,y,F2+3.189),(2.253,.097,.057),SILL_CAP)
        for i in (-1,1):
            t=x+i*.615
            tube((t,y,F2+3.087),(t,y,F2+3.161),.014,STEEL,8,caps=(False,False))


def build():
    _doors()
    curb_paving.build()
    _existing()
    _beams()
    curb_tickets.build()
    curb_stairs.build()
    _bridge_guides()
    curb_stands.build()
    curb_departure.build()
    spot('curbTickets','1F · 巴士售票处',-33.88,-32.53,level(-32.53),-9.,1.)
    # Keep the top of the 8 and both destinations in frame from both
    # the 0.825 m avatar eye and the 1.65 m visitor eye.
    spot('curbBus','1F · 机场巴士站',-24.03,-40.63,BUS,114.,17.)
    spot('curbTaxi','1F · 出租车乘车点',-23.87,-54.01,TAXI,-94.,2.)

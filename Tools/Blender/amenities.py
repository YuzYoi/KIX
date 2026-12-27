"""T1's landside 3F service gallery and the 4F CIQ exhibition room.

https://fooddiversity.today/en/article_1412.html reproduces the 2025-06
public plan. North to south: smoking, nursery, WC, 2F/4F escalators,
three bookable rooms, prayer, lift and WC. Landside floor -5.00 is an
existing project datum. All room backs end before Y=10.2. No crossing to
the separate passport deck at -4.80, even where the elevations are close.

The photographic evidence for the north vestibule and room is IMG_8020
and 8021, Aug 2025, https://invest.kenchiqoo.net/?p=2601 . Compare also
https://smopia.com/smoking-area/kansai-airport/ section T1 3F. The metal
grille, frosted panel, tan floor, tall round table and cylindrical receptacle
are visible. The room size, count of fixtures and open position of the door
are estimates. The south lift is shown at its closed landing. The operable
glass lift and its stops remain owned by lift.py, not by this module.
"""
from math import cos, pi, sin
import kit
from kit import batch, block, box, quad, tube
from terminal import B
from amenities_shell import (
    Z,H,FRONT,INNER,STEEL,CHARCOAL,SATIN,REVEAL,BASE,OVERLAY,LINER,PAPER,
    BLACK,shell,fascia,label,wall,part,downlight,diffuser,floor_skin,
)
import amenities_stairs
import amenities_family
import amenities_waiting
import amenities_prayer
import amenities_ciq

F = Z+OVERLAY
BRONZE = 'metal:8D8178'


def _drum(x,y):
    # Thin keg-shaped receptacle, clamped with four floor anchors.
    for r,a,b,col in ((.204,0,.013,BRONZE),(.182,.013,.041,SATIN),
                      (.151,.041,.815,'metal:A99782'),(.157,.815,.865,BRONZE),
                      (.152,.865,.874,SATIN),(.135,.874,.877,'302F2D')):
        tube((x,y,F+a),(x,y,F+b),r,col,20,caps=(False,True))
    for j in range(4):
        u,v = .185*cos(j*pi*.5),.185*sin(j*pi*.5)
        tube((x+u,y+v,F+.013),(x+u,y+v,F+.021),.009,CHARCOAL,6,caps=(False,True))
    for j in range(-3,4):
        half = (.135**2-(j*.035)**2)**.5
        tube((x+j*.035,y-half,F+.882),(x+j*.035,y+half,F+.882),.006,SATIN,6)
    tube((x-.137,y,F+.889),(x+.137,y,F+.889),.006,SATIN,6)
    block(x-.204,y-.204,x+.204,y+.204,Z)


def _table(x,y):
    """Splayed chrome feet, circular low foot rail and recessed dark top."""
    for j in range(3):
        a = j*2*pi/3
        u,v = cos(a),sin(a)
        p,q = x+u*.413,y+v*.413
        tube((p,q,F),(p,q,F+.017),.028,CHARCOAL,8,caps=(False,True))
        tube((p,q,F+.017),(x+u*.241,y+v*.241,F+1.031),.016,STEEL,10)
    pts = [(x+.377*cos(i*pi/12),y+.377*sin(i*pi/12),F+.226) for i in range(24)]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        tube(a,b,.012,SATIN,6,caps=(False,False))
    tube((x,y,F+1.021),(x,y,F+1.062),.425,'452E25',32)
    tube((x,y,F+1.062),(x,y,F+1.065),.41,'503729',32,caps=(False,True))
    block(x-.443,y-.427,x+.443,y+.427,Z)


def _cross_door():
    # At the inner door the room-side wood return ends in a steel grille.
    # Hang the leaf against the right jamb so the clear route remains open.
    a,b = -126.49,-125.28
    wall(-127.98,5.415,a,5.565,'wall:A4714C')
    wall(b,5.415,-124.12,5.565,'wall:AB764B')
    part(a,5.415,b,5.565,Z+2.255,H-2.255,BRONZE,caps=(True,False))
    for u in (a+.023,b-.023):
        wall(u-.023,5.393,u+.023,5.587,BRONZE,2.255)
    x = a-.346
    box((x,5.489,Z+1.144),(.626,.211,2.279),BRONZE)
    box((x,5.489,Z+1.144),(.555,.227,2.211),'302D2B')
    for y in (5.366,5.612):
        for j in range(57):
            box((x,y,Z+.088+j*.0376),(.553,.019,.018),'metal:534E4B')
    # Tuck the overlapping channel into solid metal on both sides.
    block(x-.313,5.355,x+.313,5.624,Z)
    x,y,w = b-.083,5.488,1.139
    for u in (y+.069,y+w-.069):
        box((x,u,F+1.1),(.067,.138,2.20),BRONZE)
    for h in (.073,2.127):
        box((x,y+w*.5,F+h),(.067,w-.276,.146),BRONZE)
    # Frosted grey core and narrow perimeter gaskets, visible on both sides.
    box((x,y+w*.5,F+1.1),(.028,w-.276,1.908),'wall:B8CDCD')
    for side in (-1,1):
        t = x+side*.021
        for u in (y+.146,y+w-.146):
            box((t,u,F+1.1),(.018,.018,1.908),STEEL)
        for h in (.154,2.046):
            box((t,y+w*.5,F+h),(.018,w-.310,.016),STEEL)
        u = y+w-.079
        for h in (.812,1.241):
            tube((x+side*.033,u,F+h),(x+side*.111,u,F+h),.012,STEEL,10)
        tube((x+side*.111,u,F+.795),(x+side*.111,u,F+1.26),.014,STEEL,10)
    block(x-.034,y,x+.034,y+w,Z)
    block(x-.126,y+w-.095,x+.126,y+w-.063,Z)
    # Translucent-looking notice on the glass, no invented brand or logo.
    box((x-.016,y+.555,F+1.521),(.004,.277,.391),PAPER)
    kit.sign((x-.020,y+.555,F+1.521),.268,.378,(-1,0),'service_print_smoke')


def _smoking():
    a,b = -129.6,-122.4
    door = -126.22
    shell('smoking',a,b,9.57)
    fascia(a,b,[(door,1.82)])
    label(door-.91,'smoke',side=-1)
    # Compact vestibule around the louvre, lined with a low metal bumper.
    for l,r in ((a+.12,-127.98),(-124.12,b-.12)):
        wall(l,INNER,r,9.57,'wall:BCA88F')
    for l,r in ((-127.98,-127.31),(-125.10,-124.12)):
        wall(l,INNER,r,5.415,LINER)
    for l,r in ((a+.041,door-.924),(door+.924,b-.041)):
        box(((l+r)*.5,FRONT-.049,Z+.342),(r-l,.055,.047),SATIN)
        box(((l+r)*.5,FRONT-.033,Z+.281),(r-l,.037,.074),BASE)
        part(l+.026,FRONT-.0145,r-.026,FRONT,Z+.26,.048,REVEAL)
        block(l,FRONT-.0765,r,FRONT,Z)
    _cross_door()
    floor_skin('veneer.smoking',-127.98,5.492,-124.12,9.57,'BD8F66')
    batch('service.smoking.room',50)
    part(-127.98,9.522,-124.12,9.57,Z,H,'wall:BFA98F')
    part(-127.98,9.504,-124.12,9.522,Z,.078,BRONZE)
    for x in (-127.98,-124.139):
        part(x,5.565,x+.019,9.504,Z,.078,BRONZE)
    # Impact guard and brass outlet next to the door.
    box((-124.138,6.021,F+.302),(.036,.086,.104),SATIN)
    for dy in (-.014,.014):
        box((-124.158,6.021+dy,F+.302),(.005,.005,.016),BLACK)
    _drum(-127.598,8.181)
    _table(-125.19,8.148)
    block(-127.98,9.517,-124.12,9.57,Z)
    block(-124.162,5.975,-124.12,6.067,Z)
    batch('service.ceiling.smoking',64)
    downlight(-126.16,4.598,Z+H)
    for x in (-127.146,-125.01):
        for y in (6.438,8.495):
            downlight(x,y,Z+H)
    diffuser(-126.28,7.592,Z+H)


def _south_lift():
    # On the June map the south landing is just north of the WC.
    # https://www.kansai-airport.or.jp/taxonomy/term/4756 specifically
    # names the D/E passages for wheelchair access to 3F. The southern
    # symbol doesn't document destinations. Keep its doors shut.
    x = 126.
    batch('service.south.lift',92)
    fascia(122.4,129.6,[(x,1.71)])
    label(x+.855,'lift')
    wall(x-.809,3.923,x+.809,3.987,CHARCOAL,2.256)
    for s in (-1,1):
        u = x+s*.403
        box((u,3.899,Z+1.139),(.798,.048,2.222),SATIN)
        box((u-s*.394,3.872,Z+1.139),(.008,.006,2.222),STEEL)
        for z in (.222,2.067):
            box((u,3.873,Z+z),(.78,.004,.012),REVEAL)
    # Closed centre joint, stainless scuff plate and low call buttons.
    box((x-1.066,FRONT-.015,Z+1.083),(.176,.030,.578),REVEAL)
    for z,d in ((1.011,-1),(1.154,1)):
        u,v = x-1.066,FRONT-.054
        tube((u,FRONT-.03,Z+z),(u,v,Z+z),.043,CHARCOAL,12)
        kit.tri((u-.019,v-.001,Z+z-d*.012),(u+.019,v-.001,Z+z-d*.012),
                (u,v-.001,Z+z+d*.018),'E9E8D9')
    block(x-1.16,FRONT-.056,x-.97,FRONT,Z)


def _column():
    # The structural coral piers remain exposed above the soffit. Wrap just
    # the three sides seen from the gallery, inside their existing blockers.
    for a,b,r,mat in ((0,.018,.663,CHARCOAL),(.018,.233,.670,BASE),
                      (.233,H,.659,'wall:E3E4DE')):
        corners = [(r,-.65),(r,r),(-r,r),(-r,-.65)]
        for (x,y),(u,v) in zip(corners,corners[1:]):
            quad((x,y,a),(u,v,a),(u,v,b),(x,y,b),mat)
        if mat == BASE:
            # Return the shallow cap of the shoe to the white liner.
            for (x,y),(u,v) in zip(corners,corners[1:]):
                s = .659/r
                quad((x,y,b),(u,v,b),(u*s,v*s,b),(x*s,y*s,b),SATIN)


def _directory():
    # https://nicklee.tw/754/kansai-airport/ photo 3-1. The reader faces
    # south, between E and F, with the first room still ahead on the left.
    # Infer the nearest preceding structural pier. Keep the reinstated
    # extinguisher stand below the printed legend and out of the aisle.
    kit.prototype('service.gallery.liner')
    _column()
    for i in range(-4,5):
        kit.duplicate('service.gallery.liner',(2*B*i,.36,Z),139)
    x = 2*B-.659
    y = .36
    batch('service.gallery.directory',67)
    box((x-.012,y,Z+1.686),(.024,1.138,1.808),REVEAL)
    kit.sign((x-.027,y,Z+1.686),1.102,1.767,(-1,0),'service_panel_directory3')
    batch('service.gallery.rack',30)
    u = x-.167
    # The shaded back plate, tray, button fasteners and folded label holder
    # are estimated from the photo. No invented service dates or brand text.
    box((x-.047,y,Z+.368),(.032,.323,.736),STEEL,caps=(False,True))
    box((u,y,Z+.021),(.292,.342,.042),CHARCOAL,caps=(False,True))
    box((u,y,Z+.046),(.287,.337,.008),SATIN)
    box((u,y,Z+.746),(.298,.341,.020),REVEAL)
    box((x-.312,y,Z+.689),(.013,.341,.094),SATIN)
    for s in (-1,1):
        tube((x-.319,y+s*.158,Z+.692),(x-.325,y+s*.158,Z+.692),.007,STEEL,8)
    kit.sign((x-.321,y,Z+.689),.265,.088,(-1,0),'service_print_extinguisher')
    red = 'metal:B12D28'
    for r,a,b,c in ((.085,.050,.087,CHARCOAL),(.079,.087,.427,red),
                    (.075,.427,.449,red),(.061,.449,.462,red),
                    (.038,.462,.481,red),(.021,.481,.515,'metal:AE9252')):
        tube((u,y,Z+a),(u,y,Z+b),r,c,18,caps=(False,True))
    tube((u,y-.085,Z+.255),(u,y-.085,Z+.379),.012,BLACK,8)
    hose = [(-.085,.35),(-.115,.429),(-.12,.471),(-.104,.499),(-.079,.515),(0,.505)]
    for (a,b),(c,d) in zip(hose,hose[1:]):
        tube((u,y+a,Z+b),(u,y+c,Z+d),.009,BLACK,8,caps=(False,False))
    for z in (.507,.544):
        kit.beam((u,y-.031,Z+z),(u,y+.11,Z+z-.015),.029,.014,CHARCOAL)
    tube((u,y,Z+.514),(u-.038,y,Z+.514),.025,'metal:CFB06D',14)
    tube((u-.038,y,Z+.514),(u-.041,y,Z+.514),.020,'E2DED1',14,caps=(False,True))
    tube((u,y,Z+.507),(u,y,Z+.591),.009,'E8AF36',8)
    block(x-.325,y-.171,x-.031,y+.171,Z)


def build():
    amenities_stairs.build()
    _directory()
    _smoking()
    amenities_family.build()
    amenities_waiting.build()
    amenities_prayer.build()
    _south_lift()
    amenities_ciq.build()

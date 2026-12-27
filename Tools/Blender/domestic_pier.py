"""T1 domestic south pier in Blender metres. Windows face -Y.

Gates 41 to 40, the short window passage, 39 and the opposing 38:
https://saitoshika-west.com/blog-entry-8334.html (33–49)
https://tabicoffret.com/article/80853/ (61–63, junction and walkers)
https://note.com/yadoxu0121/n/na0a119a94f75 (gate 38, May 2025)
https://www.kansai-airport.or.jp/flight/route/t1_dep
Stand sequence and nominal 50/200 m walking distances read from the
on-site directory. The 14.4 m grid and matched orientation keep the
inner apron and the separate original 38 bridge clear. Exact centres,
lamp modules and distances are fitted, not a surveyed BIM. No invented
aircraft or additional bridge is attached to 38. Doors facing numbered
swing positions stay closed in the saved historical slice.
"""
from math import pi, sin, cos
import kit
from kit import batch, beam, block, box, lightbox, quad, sign, spot, tube, walk
from terminal import F2
from domestic_fit import (SILVER, TRIM, STEEL, FRAME, SEAL, WALL, OAK, GLASS,
                          COOL, WARM, ceiling, edge, line_light, pin, plane,
                          repeat, suspended, wall, window, shutter, paving)
from domestic_furniture import seats, desk, worktop
import domestic_belts

DESKS=((41,421.2,65.4,F2),(40,493.2,65.4,F2),(39,565.2,65.4,F2))
SHARED=(38,633.6,65.4,F2)
# The fixed throats run behind the scanners. Each outlet has a physical
# closure, so a route to the gate does not imply a route out on the apron.
OUTLETS=(418.8,495.6,562.8)
H=3.56
HIGH=4.11
LOW=3.25
BLUE=('192A4D','203458','203254','263961','1F2F50','263B5D','1C2E50','23365B')


def _tiles(x,y,z,pattern=0,n=12,m=10):
    """Irregular dyed bands in the indigo pile, photographs 41 and 47.

    Cut a few uneven ribbons into the walking plane. Four varying widths
    and alternating rotations approximate the broken bright threads in
    the woven surface. Other squares carry a dimmer stripe or no flash.
    The repeated patches share the floor shader's very rough pile and
    a single depth. There are no alpha layers or per-tile draw calls.
    """
    for i in range(n):
        a=x+i*.6
        for j in range(m):
            b=y+j*.6
            d=(i*83+j*107+pattern*69+i*j*17+i*i*5+j*j*13)%151
            base='floor:'+BLUE[d%len(BLUE)]
            if d%18>8:
                plane(a,b,a+.6,b+.6,z,base)
                continue
            def p(u,v):
                if (i+j+pattern)%2: u,v=.6-v,u
                if d%2: u,v=.6-u,.6-v
                return a+u,b+v,z
            v=.137+(d%11)*.032
            if d%18>=4:
                # Dimmer dye in the adjoining squares. Unequal widths,
                # without a sharp triangular point at the far tile edge.
                a1=.062+.014*(d%5)
                a2=.039+.011*((d//4)%7)
                g=v+.004*((d%7)-3)
                bands=((0.,0.),(v-a1,g-a2),(v-.51*a1,g-.24*a2),
                       (v+.26*a1,g+.58*a2),(v+.88*a1,g+a2),(.6,.6))
                shades=(base,'floor:293E61','floor:344B72','floor:2B4263',base)
                for (l,r),(ll,rr),colour in zip(bands,bands[1:],shades):
                    quad(p(0,l),p(.6,r),p(.6,rr),p(0,ll),colour)
                continue
            # Irregular spacing between the two interior breaks.
            # The dye also changes tone between groups of strands.
            q0,q1,q2,q3=((.88,.09,.65,.39),(.49,.95,.22,.73),
                         (.12,.79,.53,.09),(.99,.68,.14,.74))[d%18]
            knots=((0.,0.,q0),(.083+.029*(d%7),.005*(d%5-2),q1),
                   (.518-.032*(d%6),.004*((d//6)%6-3),q2),(.6,-.006,q3))
            prev=None
            for k,(u,drift,q) in enumerate(knots):
                y0=v+drift
                outer=.044+q*(.052+.007*(d%5))
                mid=outer*(.26+.067*((d+k)%5))
                core=mid*(.052+.059*((d*k+3)%7))
                edge=[p(u,c) for c in (0.,y0-outer,y0-mid,y0-core,
                                         y0+core,y0+mid,y0+outer,.6)]
                if prev:
                    bright=('floor:D1D1C9','floor:6B86A4','floor:A2B1C6',
                            'floor:BBC4CB','floor:7890A9')[(k+d//7)%5]
                    shades=(base,'floor:30486E','floor:536B8D',bright,
                            'floor:587397','floor:304463',base)
                    for j0,colour in enumerate(shades):
                        quad(prev[j0],edge[j0],edge[j0+1],prev[j0+1],colour)
                prev=edge


def _carpet():
    areas=((403.2,504.,78.6),(504.,554.4,66.6),(554.4,636.,78.6))
    panels=[[],[],[]]
    batch('dom.pier.slab',228)
    for l,r,t in areas:
        walk(l,60.6,r,t,F2)
        plane(l,60.6,r,t,F2-.68,'roof:939A9D',True)
        edge(l,60.6,r,60.6)
        edge(r,t,l,t)
        for i in range(round((r-l)/7.2)):
            for j in range(round((t-60.6)/6.)):
                if l==403.2 and not i and j>0:
                    continue
                panels[(i+2*j)%3].append((l+7.2*i,60.6+6*j,F2))
    for a,b,c,d in ((403.2,60.6,403.2,61.2),(504.,66.6,504.,78.6),
                    (554.4,66.6,554.4,78.6),(636.,60.6,636.,78.6)):
        edge(a,b,c,d)
    for i,pts in enumerate(panels):
        repeat('floor.carpet.'+str(i),pts,lambda x,y,z:_tiles(x,y,z,i),150)
    repeat('floor.carpet.end',[(633.6,b,F2) for b in (60.6,66.6,72.6)],
           lambda x,y,z:_tiles(x,y,z,3,4),147)
    batch('dom.floor.carpet.first',122)
    _tiles(403.2,66.6,F2,1,m=5)
    _tiles(403.2,75.6,F2,2,m=5)
    batch('dom.floor.stone.entry',122)
    paving(403.2,69.6,F2,12,10)


def _threshold(x,y,z):
    """Short insulated rear door with a single optical layer in each leaf."""
    box((x,y+.021,z+1.464),(4.118,.194,2.928),FRAME,caps=(False,True))
    box((x,y+.02,z+(H+2.928)/2),(4.118,.19,H-2.928),WALL,caps=(False,False))
    for s in (-1,1):
        u=x+s*.603
        box((u,y+.148,z+1.216),(1.184,.071,2.432),SILVER,caps=(False,True))
        box((u,y+.187,z+1.444),(1.018,.02,1.772),'364B56')
        for k in range(4):
            box((u,y+.209,z+.226+k*.041),(.854,.023,.014),TRIM)
        tube((x+s*.141,y+.234,z+.797),(x+s*.141,y+.234,z+1.325),
             .019,STEEL,8)
        for h in (.825,1.29):
            tube((x+s*.141,y+.17,z+h),(x+s*.141,y+.24,z+h),.017,STEEL,8)
        box((x+s*1.636,y+.146,z+1.241),(.787,.101,2.482),TRIM,caps=(False,True))
        box((u,y+.202,z+1.08),(1.021,.022,.069),'D9DCD9')
        sign((u,y+.202,z+1.595),.229,.229,(0,1),'dom_film_stop')
    box((x,y+.155,z+2.61),(2.426,.134,.284),SEAL)
    box((x,y+.226,z+2.638),(.259,.026,.052),'light:C64845')


def _shell():
    batch('dom.pier.walls',213)
    for l,r in ((403.2,504.),(554.4,636.)):
        wall(l,78.68,r,78.68,H,mat='wall:D7D7D1')
        a=l
        for x in OUTLETS:
            if l<x<r:
                window(a,x-2.059,60.6,H,sill=.087)
                block(x-2.059,60.5,x+2.059,60.855,F2)
                a=x+2.059
        window(a,r,60.6,H,sill=.087)
        for i in range(round((r-l)/3.6)):
            x=l+.125+3.6*i
            box((x,78.596,F2+1.804),(.014,.008,3.486),TRIM)
    repeat('pier.door',[(x,60.6,F2) for x in OUTLETS],_threshold,132)
    batch('dom.pier.returns',124)
    wall(403.12,60.51,403.12,61.04,H)
    wall(504.08,66.6,504.08,78.76,H)
    wall(554.32,66.6,554.32,78.76,H)
    window(504.,554.4,60.6,LOW,sill=.91,max_w=3.6)
    wall(504.16,66.68,554.24,66.68,LOW)
    for i in range(7):
        x=505.+7.2*i
        box((x,60.631,F2+LOW/2),(.69,.311,LOW),WALL,caps=(False,False))
        block(x-.345,60.47,x+.345,60.792,F2)
        box((x,66.596,F2+LOW/2),(.013,.008,LOW),'A4A8AA')
    # Laminate fascia in the stepped-down ceiling, including the full
    # 2F–shop transition. No low crossbar follows the downward jog.
    for x,b,d,h1,h2 in ((403.2,61.2,78.6,H,4.8),(504.,60.6,66.6,LOW,H),
                        (554.4,60.6,66.6,LOW,H)):
        u=x+(-.051 if x<554.4 else .051)
        box((u,(b+d)/2,F2+(h1+h2)/2-.002),(.108,d-b,h2-h1+.004),WALL,caps=(True,False))
    # Domestic side of 38 ends at the same insulated return as the
    # original international jetway (x=640.8); no second ramp, plane
    # or opening into the neighbouring international concourse.
    wall(636.08,60.5,636.08,65.99,H)
    wall(636.08,72.11,636.08,78.76,H)
    for y in (66.05,72.05):
        box((637.52,y,F2+H/2),(2.92,.12,H),FRAME,caps=(False,False))
    box((637.49,69.05,F2-.21),(2.98,6.12,.42),FRAME)
    box((637.49,69.05,F2+H+.061),(2.98,6.12,.122),TRIM)
    for i in range(4):
        y=66.05+1.5*i
        quad((636.,y,F2),(636.,y,F2+H),(636.,y+1.5,F2+H),(636.,y+1.5,F2),GLASS)
        box((636.,y+.026,F2+H/2),(.11,.052,H),SILVER,caps=(False,False))
        box((636.,y+.75,F2+1.075),(.066,1.5,.052),'ACC4BB')
        if i in (1,2):
            sign((635.986,y+.75,F2+1.591),.239,.239,(-1,0),'dom_film_stop')
    block(635.94,65.99,636.16,72.11,F2)


def _bridges():
    """Use the same unoccupied bridge family as in jetways.py.

    The front-adapter length, rotated toward -Y, lands on the inward
    domestic wall at 60.6 m. A rear adapter would extend beyond the
    53.4 m rotunda axis. This does not modify the international layout.
    """
    from gate_layout import Gate
    import jetways as j
    local=Gate(41,'dom',0.,108.27,0.,-j.ROOT_X,110.966+7.2+135.-j.ROOT_Y,0.)
    door=(1.63,133.71,j.G+4.07)
    cabin=(door[0]+j.POD,*door[1:])
    def draw(x,y,z):
        place=Gate(41,'dom',x,y,pi,x+j.ROOT_X,y-7.2+j.ROOT_Y-135.,pi)
        j._fixed(local,detail)
        place.place(kit.cur,origin=(0.,110.966))
        k=len(kit.cur.v)
        j._cab(cabin,detail)
        j._mouth(0,door,detail)
        place.place(kit.cur,k,aircraft=True,origin=(0.,135.))
    for detail,far,name in ((False,247,'pbb'),(True,51,'pbb.close')):
        repeat(name,[(x,60.6,F2) for x in OUTLETS],draw,far)


def _vault(x,y,z):
    # Four long reflectors with paired lenses in each broad, shallow bay.
    # The end return is folded, its rim below and clear of the white ceiling.
    for y0 in (62.036,69.064):
        box((x,y0,z+(HIGH+H)/2),(14.4,.072,HIGH-H),'roof:D9D8D5',caps=(True,False))
    box((x-7.125,y,z+(HIGH+H)/2),(.15,6.956,HIGH-H),'roof:E3E2DE',caps=(True,False))
    box((x-7.125,y,z+H-.033),(.157,6.96,.066),TRIM)
    for n in range(4):
        u=x+(n-1.5)*3.6
        for j in (-1,1):
            v=y+j*3.478
            rr=[(v-j*.389*(1.-sin(k*pi/16)),z+HIGH-.389*(1.-cos(k*pi/16)))
                for k in range(9)]
            for (a,b),(c,d) in zip(rr,rr[1:]):
                quad(*(( (u-.58,a,b),(u+.58,a,b),(u+.58,c,d),(u-.58,c,d) )[::j]),
                     'roof:F4EDDD')
            box((u,v-j*.087,z+HIGH-.292),(.47,.169,.054),STEEL)
        box((u,y,z+HIGH-.257),(.481,6.914,.096),'metal:CECDC8')
        for s in (-1,1):
            line_light(u+s*.134,y,.201,6.879,HIGH-.305,z,WARM)
        box((u,y,z+HIGH-.374),(.047,6.873,.123),FRAME)
        for a in (-1,1):
            box((u,y+a*1.147,z+HIGH-.351),(.479,.016,.109),STEEL)


def _roof():
    batch('dom.pier.roof',214)
    for a,b,r in ((403.2,504.,504.),(554.4,626.4,636.)):
        ceiling(a,60.6,r,62.,H)
        ceiling(a,69.1,r,78.6,H)
        ceiling(a,62.,b,69.1,HIGH)
        box((b-.041,65.55,F2+(HIGH+H)/2),(.082,6.956,HIGH-H),'roof:E9E8E4')
        if r>b:
            ceiling(b,62.,r,69.1,H)
    ceiling(504.,60.6,554.4,66.6,LOW)
    ceiling(636.,60.6,636.16,65.99,H)
    ceiling(636.,72.11,636.16,78.6,H)
    repeat('lights.pier.vault',[(x+i*14.4,65.55,F2)
                               for x,n in ((410.4,7),(561.6,5)) for i in range(n)],_vault,157)
    def edge_lights(x,y,z):
        for d in (-1.8,1.8):
            for v in (61.136,69.867,73.382,77.087):
                pin(x+d,v,H,r=.072,light=COOL)
            for v in (61.837,69.348):
                box((x+d,v,z+H-.012),(2.949,.111,.024),FRAME,caps=(True,False))
                for j in (-1,1):
                    box((x+d,v+j*.019,z+H-.027),(2.936,.016,.01),TRIM)
        box((x-3.596,73.866,z+H-.006),(.008,9.38,.012),'898B8C',caps=(True,False))
    repeat('lights.pier.sides',[(x+i*7.2,0,F2)
                               for x,n in ((406.8,14),(558.,11)) for i in range(n)],edge_lights,119)
    batch('dom.lights.pier.end',89)
    for x in (628.2,631.8,634.818):
        for y in (63.64,67.24):
            pin(x,y,H)
    def passage(x,y,z):
        for j in (-1,1):
            for v in (62.005,65.274):
                pin(x+1.8*j,v,LOW,r=.073)
            box((x+1.8*j,61.11,z+LOW-.016),(2.84,.08,.032),SEAL,caps=(True,False))
        box((x-3.532,63.6,z+LOW-.024),(.136,5.982,.048),TRIM,caps=(True,False))
    repeat('lights.pier.corridor',[(507.6+i*7.2,0,F2) for i in range(7)],passage,94)


def _fork():
    """Two reveals at the change from the wood ceiling to the green rails.

    https://saitoshika-west.com/blog-entry-8334.html (34–36) and
    https://tabicoffret.com/article/80853/ (62). The opening widths
    are fitted to both the belt centre lines and the adjacent bypass.
    """
    batch('dom.pier.fork',121)
    for y in (69.442,76.626):
        box((402.81,y,F2+H/2),(1.286,1.496,H),'wall:BF9B75',caps=(False,False))
        box((402.81,y,F2+.061),(1.318,1.531,.122),TRIM,caps=(False,True))
        for s in (-1,1):
            v=y+s*.729
            box((402.16,v,F2+1.84),(.025,.043,3.433),STEEL,caps=(True,False))
            box((402.843,y+s*.749,F2+1.84),(.013,.011,3.429),'856755')
        for h in (.91,1.73,2.55,3.37):
            box((402.81,y,F2+h),(1.295,1.503,.011),'977B62')
        block(402.145,y-.766,403.469,y+.766,F2)
    box((402.14,76.626,F2+1.835),(.061,1.376,3.414),SEAL,caps=(True,False))
    sign((402.103,76.626,F2+2.658),1.309,1.36,(-1,0),'dom_way_pier_post')
    box((402.106,76.626,F2+1.808),(.012,1.367,.014),FRAME)
    block(402.1,75.934,402.145,77.318,F2)
    # A lacquered header catches the projecting ends of the ceiling
    # louvres, with stainless threshold and slim reveal on the soffit.
    box((402.641,70.517,F2+3.975),(1.003,16.142,.83),'wall:D7C0A1',caps=(True,False))
    box((402.667,72.997,F2+3.536),(1.058,5.64,.048),STEEL,caps=(True,False))
    for a,b in ((61.337,68.63),(70.239,75.827),(77.424,78.563)):
        box((403.2,(a+b)/2,F2+.004),(.169,b-a,.008),STEEL,caps=(False,True))


def _finishes():
    def column(x,y,z):
        box((x,y,z+H/2),(.868,.804,H),'wall:CDCBC5',caps=(False,False))
        box((x,y,z+.06),(.88,.818,.12),TRIM,caps=(False,True))
        for u in (-.404,.404):
            box((x+u,y-.402,z+(H+.12)/2),(.012,.014,H-.12),SILVER,caps=(False,False))
    posts=[(x,69.989,F2) for x in
           (417.6,432.,446.4,460.8,475.2,576.,590.4,604.8,619.2)]
    repeat('pier.post',posts,column,133)
    for x,y,z in posts:
        block(x-.44,y-.409,x+.44,y+.409,z)
    batch('dom.pier.blades',123)
    for x,n,direction in ((417.6,41,-1),(475.2,40,-1),(576.,39,1),(619.2,38,-1)):
        lightbox((x+direction*.462,69.989,F2+2.994),.71,.722,(direction,0),
                 'dom_lit_col_'+str(n),depth=.06,trim=.009)
    # A black column with a two-way legend behind the green seats,
    # seen from the windows in photo 47. Only the facing skin is dark.
    box((604.8,69.578,F2+1.779),(.854,.03,3.558),'232228',caps=(False,False))
    sign((604.8,69.56,F2+2.581),.675,1.253,(0,-1),'dom_way_38_39')
    block(604.372,69.559,605.228,69.588,F2)
    for x in (434.45,579.12,612.2):
        shutter(x,78.554,5.76)
    # A simple inset washroom entrance marker at the diagonal return
    # and the two smaller blades in the narrow corridor (photos 41/42).
    box((503.963,73.576,F2+1.702),(.074,3.64,3.404),SEAL,caps=(False,True))
    sign((503.921,73.576,F2+1.728),3.575,3.294,(-1,0),'dom_panel_wc')
    block(503.92,71.75,504.,75.398,F2)
    # The men's return faces the open hall, with an opaque inner screen
    # and the sign on the adjoining jamb. Public walk ends at the door.
    box((503.916,69.229,F2+1.289),(.169,2.03,2.578),FRAME,caps=(False,True))
    box((503.819,69.229,F2+1.196),(.048,1.782,2.392),'wall:BDBDB8',caps=(False,True))
    box((503.785,69.229,F2+1.147),(.024,1.761,.059),TRIM)
    box((503.874,70.798,F2+1.481),(.252,.609,2.962),SEAL,caps=(False,True))
    sign((503.744,70.798,F2+1.926),.452,.452,(-1,0),'dom_panel_mens')
    block(503.743,68.214,504.,71.105,F2)
    for xp in (503.26,503.36,503.46):
        for n in range(5):
            y=69.029+n*.1
            tube((xp,y,F2),(xp,y,F2+.005),.019,'E2C259',6,caps=(False,True))
    for x,k in ((505.47,'access'),(508.41,'ladies')):
        box((x,66.547,F2+1.161),(1.711,.099,2.322),TRIM,caps=(False,True))
        box((x,66.491,F2+1.141),(1.611,.043,2.282),'wall:BFBCB6',caps=(False,True))
        box((x-.684,66.441,F2+1.013),(.044,.055,.62),SILVER)
        box((x-1.14,66.553,F2+1.298),(.478,.061,2.596),SEAL,caps=(False,True))
        sign((x-1.14,66.517,F2+1.906),.395,.396,(0,-1),'dom_panel_'+k)
        lightbox((x,66.32,F2+2.875),.535,.539,(-1,0),
                 'dom_panel_'+k,'dom_panel_'+k,.066,.011)
        box((x,66.46,F2+2.875),(.034,.278,.28),SEAL)
        block(x-1.391,66.413,x+.86,66.6,F2)
    for x,y in ((503.658,76.416),(506.113,61.02),(416.977,69.813),(619.822,70.147),
                (401.905,76.626)):
        # Red powder extinguisher with black hose and metal trigger.
        tube((x,y,F2),(x,y,F2+.044),.168,'9C232D',12)
        tube((x,y,F2+.03),(x,y,F2+.481),.096,'CC3531',12)
        tube((x,y,F2+.477),(x,y,F2+.537),.068,'A6292B',10)
        box((x,y,F2+.559),(.212,.042,.045),SEAL)
        tube((x+.09,y,F2+.554),(x+.115,y,F2+.099),.017,SEAL,6)
        block(x-.169,y-.169,x+.169,y+.169,F2)
    for x,y,side in ((417.155,69.813,-1),(619.645,70.147,1),(503.99,76.416,-1),
                     (402.098,76.626,-1)):
        box((x,y,F2+.894),(.024,.253,.341),TRIM)
        sign((x+side*.016,y,F2+.894),.235,.323,(side,0),'dom_print_fire')
        block(x-.017,y-.127,x+.017,y+.127,F2)
    suspended(493.8,74.392,(-1,0),'end_right','fortyone',3.61,.481,2.898,H)
    suspended(506.52,63.574,(-1,0),'end','forty',3.61,.481,2.886,LOW)
    suspended(552.23,63.574,(1,0),'forty','end_left',3.61,.481,2.886,LOW)
    suspended(591.812,73.726,(-1,0),'last','from_end',3.59,.484,2.916,H)


def _recycling():
    """Sorting cabinets at the first pier column (photo 36).

    The pale outer bins have rectangular throats, the inner ones have
    paired bottle slots. Recessed viewing strips face the walking side.
    Positions, contents and aperture sizes are approximate.
    """
    batch('dom.pier.recycle',39)
    y=70.421
    for i in range(6):
        x=413.98+i*.411
        box((x,y,F2+.036),(.38,.349,.072),FRAME,caps=(False,True))
        box((x,y,F2+.399),(.408,.386,.654),'D6D6D1')
        box((x,y,F2+.768),(.41,.392,.084),SILVER)
        box((x,y-.195,F2+.342),(.316,.01,.401),TRIM)
        box((x,y-.201,F2+.342),(.292,.006,.37),'455356')
        for j,c in enumerate(('73848A','899088','607067','748287')):
            box((x+(j-1.5)*.061,y-.205,F2+.253),(.056,.005,.18-.033*(j%3)),c)
        box((x,y-.201,F2+.618),(.088,.011,.021),SEAL)
        if i<2:
            box((x,y,F2+.814),(.24,.269,.01),FRAME)
            box((x,y,F2+.821),(.226,.251,.006),'22282C')
        else:
            for s in (-1,1):
                u=y+.086*s
                tube((x,u,F2+.811),(x,u,F2+.817),.068,FRAME,10,caps=(False,True))
                tube((x,u,F2+.817),(x,u,F2+.82),.059,SEAL,10,caps=(False,True))
    box((413.773,y,F2+.312),(.009,.249,.228),'4A595A')
    box((413.773,y,F2+.548),(.009,.084,.023),FRAME)
    block(413.768,70.212,416.241,70.617,F2)


def _swing():
    """Domestic sides of the two east-facing positions.

    Operator event plan p27, and the local directory (photo 33):
    https://rs.kansai-airports.co.jp/business/advertising/kix_event_space.pdf#page=27
    The two sight bays are fitted around the retained legacy concourse.
    Apertures and glass positions are estimates. Do not join the two
    security zones through the shutter.
    """
    for x,n,h in ((381.6,26,4.38),(468.,27,H)):
        desk('d'+str(n),[(n,x,77.32,F2)],(0,-1),h,2.375)
        batch('dom.pier.swing.'+str(n),116)
        shutter(x,78.536,5.08,2.7)
        for side in (-1,1):
            u=x+side*2.76
            box((u,77.28,F2+h/2),(.114,2.64,h),FRAME,caps=(False,False))
            for i in range(2):
                c=x+side*(.69+1.38*i)
                quad((c-.677,75.962,F2+.093),(c+.677,75.962,F2+.093),
                     (c+.677,75.962,F2+2.29),(c-.677,75.962,F2+2.29),GLASS)
                box((c,75.955,F2+1.031),(1.351,.056,.047),'A2CBB5')
                box((c,75.964,F2+.0465),(1.351,.109,.093),SILVER,caps=(False,True))
            box((x+side*1.38,75.963,F2+1.151),(.04,.092,2.302),STEEL,caps=(False,False))
            sign((x+side*.69,75.953,F2+1.487),.204,.204,(0,-1),'dom_film_stop')
        box((x,75.964,F2+1.151),(.04,.092,2.302),STEEL,caps=(False,False))
        box((x,75.97,F2+2.315),(5.51,.1,.05),TRIM)
        quad((x-2.706,75.958,F2+2.34),(x+2.706,75.958,F2+2.34),
             (x+2.706,75.958,F2+h-.13),(x-2.706,75.958,F2+h-.13),GLASS)
        box((x,75.969,F2+h-.065),(5.52,.112,.13),FRAME,caps=(True,False))
        block(x-2.82,75.905,x+2.82,78.6,F2)
    seats('swingEast',[(x,77.383,F2) for x in
                         (389.4,394.3,441.5,446.4,451.3,455.9,477.1,482.)],
          5,True,'blue')


def _seating():
    # Alternating four-seat rows, brighter six-seat benches and backs to
    # the windows, leaving both walking spines continuous.
    seats('pier.gold',[(x,65.03,F2) for x in (429.1,432.2,435.3,438.4)],4,False,'lime')
    seats('pier.warm',[(x,65.03,F2) for x in (444.1,447.2,450.3,453.4,456.5,459.6)],4,False,'orange')
    seats('pier.g',[(x,65.03,F2) for x in (465.3,468.4,471.5,474.6,477.7,480.8)],4,False)
    seats('pier.long',[(x,67.955,F2) for x in (431.7,437.1,447.4,453.,458.6,467.9,473.5,479.1)],6,True,'lime')
    seats('pier.39',[(x,65.107,F2) for x in (573.4,576.4,579.4,582.4,585.4,588.4)],4,False)
    seats('pier.39o',[(x,65.107,F2) for x in (570.4,591.4)],4,False,'orange')
    seats('pier.39g',[(x,68.13,F2) for x in (572.6,578.,583.4,588.8)],6,True)
    seats('pier.38b',[(x,68.13,F2) for x in (601.2,606.6,612.,617.4,622.8)],6,True,'blue')
    seats('pier.38g',[(x,61.97,F2) for x in (611.96,617.09,622.22)],6,True,'green')
    seats('pier.38l',[(x,61.97,F2) for x in (601.7,606.83)],6,True,'lilac')
    seats('pier.38o',[(x,61.97,F2) for x in (596.57,)],6,True,'orange')
    seats('pier.side',[(x,76.296,F2) for x in (565.44,570.72,585.6,590.88,596.16,601.44,
                                                  618.72,624.,629.28)],6,True,'orange')
    stations=[(596.6,65.56,F2),(595.,72.173,F2)]
    repeat('pier.power',stations,worktop,87)
    for x,y,z in stations:
        block(x-1.842,y-1.044,x+1.842,y+1.044,z)
    desk('plus',[DESKS[0],DESKS[2]],(1,0),HIGH)
    desk('minus',[DESKS[1]],(-1,0),HIGH)
    desk('shared',[SHARED],(-1,0),H)


def _moving():
    for s,key,y in ((1,'forward',73.57),(-1,'return',71.5)):
        domestic_belts.belts('pier.'+key,[(445.45,y)],72.9,s,1 if s==1 else -1,pier=True)
    # Palm-height green rails over the matte metal entrance ramps at 41.
    batch('dom.walk.pier.rails',91)
    # A shared central plinth covers the cable gap between casings.
    # The raw 518 mm slot otherwise admits one disconnected foot row.
    box((445.45,72.535,F2+.102),(72.9,.524,.204),TRIM,caps=(False,True))
    box((445.45,72.535,F2+.216),(72.89,.522,.024),SILVER,caps=(False,True))
    block(409.,72.273,481.9,72.797,F2)
    for x,s in ((409.,-1),(481.9,1)):
        for y in (70.632,72.535,74.438):
            box((x+s*.914,y,F2+.194),(1.739,.049,.388),SILVER,caps=(False,True))
            box((x+s*.914,y,F2+.405),(1.739,.055,.034),STEEL,caps=(False,True))
            for d in (.178,1.114):
                box((x+s*d,y,F2+.656),(.03,.051,.475),STEEL)
            for h in (.925,.73):
                a,b=x+s*.061,x+s*1.849
                tube((a,y,F2+h),(b,y,F2+h),.029,'2A8746',8)
            tube((b,y,F2+.73),(b,y,F2+.925),.025,'329255',8)
            box((b,y,F2+.398),(.035,.043,.663),STEEL)
            block(min(a,b)-.03,y-.03,max(a,b)+.03,y+.03,F2)
        for y,d in ((71.5,-1),(73.57,1)):
            u=x+s*2.581
            box((u,y,F2+.009),(.366,1.26,.018),'EBD049',caps=(False,True))
            for i in (-1,0,1):
                for j in range(12):
                    tube((u+i*.101,y+(j-5.5)*.101,F2+.018),
                         (u+i*.101,y+(j-5.5)*.101,F2+.025),.019,'EBC53E',6,caps=(False,True))
            # Powdered green and red floor discs have direction-specific arrows.
            u=x+s*3.45
            tube((u,y,F2+.002),(u,y,F2+.005),.442,'F1EDE0',24,caps=(False,True))
            tube((u,y,F2+.006),(u,y,F2+.009),.424,'397D56' if d*s<0 else 'B84138',24,
                 caps=(False,True))
            if d*s<0:
                plane(u-.246,y-.042,u+.246,y+.042,F2+.011,'F1EDE0')
                for j in (-1,1):
                    beam((u+d*.265,y,F2+.013),(u+d*.012,y+j*.245,F2+.013),.086,.004,'F1EDE0')
            else:
                plane(u-.067,y-.278,u+.067,y+.278,F2+.011,'F1EDE0')
    # Extend the two guards along the shared plinth, terminating at the
    # rounded bollards rather than crossing the comb plates.
    batch('dom.walk.pier.guard',88)
    for y in (70.669,72.535):
        for h in (.731,.926):
            tube((409.,y,F2+h),(481.9,y,F2+h),.023,'349457',8)
        for i in range(28):
            x=409.07+72.76*i/27
            tube((x,y,F2+.194),(x,y,F2+.923),.017,STEEL,6,caps=(False,False))
        if y<71:
            box((445.45,y,F2+.098),(72.89,.09,.196),SILVER,caps=(False,True))
            block(409.,y-.045,481.9,y+.046,F2)


def build():
    _carpet()
    _shell()
    _bridges()
    _roof()
    _fork()
    _finishes()
    _moving()
    _recycling()
    _swing()
    _seating()
    spot('domGate','2F · 国内线候机厅',412.04,68.08,F2,99,-3)
    spot('domEnd','2F · 国内线 38 号口',619.41,65.19,F2,91,-2)

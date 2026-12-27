"""Surfaces within the two transfer passages, 2F landing and 1F arcade.

https://scroll-map-japan.com/kix_terminal2_direction/ shows the coloured
direction discs, the pale mitered lift surround, hall of the first moving
stairs and circular canopy. https://kaigai-note.com/kansai-airport-terminal2/
shows the perforated ceiling, exit sign, Times/Nippon blade, capsule machines
and public seats at the end of the south passage. For the opposite direction
see https://scroll-map-japan.com/kix_terminal2-to-1_jp/ . No inferred shop
interior, luggage, people, schedules or temporary prices. Repeating bays and
the offsets of the corner are estimates between photographed views.
"""
from math import cos, sin, pi

from kit import batch, beam, block, box, duplicate, lightbox, prototype, quad, sign, tri, tube
from aeroplaza_fit import (F, F1, INSIDE, INNER_Y, RUN, AL, STEEL, SATIN,
                           WARM, WHITE, NAVY, PLASTER, SEAL, GLASS,
                           XM, YP, part, post, panel, downlight,
                           guide, warning)
U=INSIDE+RUN


def _landing():
    batch('aero.lights.lining',114)
    a=INSIDE+6.42
    part(a,INNER_Y-1.941,U,INNER_Y+1.941,F,3.16,'wall:DED9CA')
    box((a-.079,INNER_Y,F+1.385),(.153,2.399,1.559),'metal:5F6874')
    box((a-.16,INNER_Y,F+1.398),(.026,2.34,1.475),'316394')
    sign((a-.178,INNER_Y,F+1.432),2.101,.801,XM,'aero_film_carleft')
    for h in (.865,1.994):
        box((a-.174,INNER_Y,F+h),(.013,2.113,.021),AL)
    for x in (INSIDE+1.166,INSIDE+3.323,a-.521):
        for y in (-219.559,-221.841):
            downlight(x,y,F+3.16,.089)
    for y in (INNER_Y-1.834,INNER_Y+1.834):
        box((a-.008,y,F-.49),(.016,.02,.831),SATIN)


def _roundel(x,y,z,arrow,direction):
    code='248365' if arrow else 'AB3934'
    def at(t,r):return x+r*cos(t),y+r*sin(t),z+.004
    for j in range(20):
        a,b=pi*j/10,pi*(j+1)/10
        quad(at(a,.349),at(b,.349),at(b,.315),at(a,.315),'EFEDE3')
        tri(at(a,.315),at(b,.315),(x,y,z+.004),code)
    if arrow:
        a,b=x-.235*direction,x+.058*direction
        box(((a+b)*.5,y,z+.005),(abs(a-b),.067,.002),'F8F6EB',caps=(False,True))
        for d in (-1,1):
            u=x-.02*direction
            v=x+.206*direction
            beam((u,y+d*.198,z+.006),(v,y,z+.006),.063,.003,'FFF9F2')
    else:
        box((x,y,z+.005),(.095,.439,.002),'F9F7EF',caps=(False,True))


def _thresholds():
    batch('aero.gallery.thresholds',72)
    for x,z,d in ((INSIDE,F,1),(U,F1,-1)):
        for s in (-1,1):
            y=INNER_Y+s*.95
            _roundel(x-d*2.32,y,z,s==d,d)
            for t in (-1,1):warning(x-d*1.665,y+t*.288,z)
        # The low divider against luggage runs along the machine centre.
        a,b=x-d*1.012,x-d*1.718
        for v in (a,b):
            post(v,INNER_Y,z,.826,.026,AL,8)
            tube((v,INNER_Y,z+.003),(v,INNER_Y,z+.028),.077,STEEL,8,
                 caps=(False,True))
        tube((a,INNER_Y,z+.821),(b,INNER_Y,z+.821),.027,AL,8)
        block(min(a,b)-.078,INNER_Y-.082,max(a,b)+.078,INNER_Y+.082,z)
        for y in (INNER_Y-1.882,INNER_Y+1.882):
            box((x-d*.68,y,z+.111),(1.369,.094,.222),'metal:938B7E')
            block(x-1.381 if d>0 else x,y-.061,x if d>0 else x+1.381,y+.061,z)
    # Service lining beneath the upper slab, including the side reveals.
    part(INSIDE+6.426,INNER_Y-1.929,U,INNER_Y+1.929,F-.944,.041,'metal:B5B0A5')
    for x in (INSIDE+6.91,INSIDE+8.56,INSIDE+10.21):
        box((x,INNER_Y,F-.947),(.018,3.827,.011),SATIN)
    for y in (INNER_Y-1.907,INNER_Y+1.907):
        beam((INSIDE,y,F+.24),(U,y,F1+.24),.048,.085,AL)
    # The 1F vestibule includes a clean-off mat and a frosted service return.
    part(41.281,-216.962,44.02,-215.536,F1,.006,'565659',caps=(False,True))
    for u in (39.59,45.83):
        box((u,-215.527,F1+1.274),(.107,.339,2.548),AL)
        block(u-.072,-215.72,u+.069,-215.337,F1)
    part(47.142,-223.459,47.366,-215.511,F1,2.695,'wall:B69674')
    part(47.101,-223.423,47.18,-215.516,F1+2.377,.338,'metal:66574D')
    for j in range(5):
        v=-222.664+j*1.423
        part(47.052,v-.676,47.164,v+.676,F1+.115,2.216,'A7B5B3')
        box((47.03,v,F1+1.233),(.053,1.339,.07),'899996')
        for h in (.118,2.366):
            box((47.022,v,F1+h),(.092,1.42,.112),AL)
        box((47.031,v-.696,F1+1.243),(.092,.063,2.359),AL)
    block(46.965,-223.49,47.355,-215.473,F1)


def _lift_passage():
    # The airport's 1F inset connects the lift to the same vestibule as
    # the indoor pair. The plain wall lining, lamp pitch and tactile turns
    # here are fitted details. Do not extend the model into tenant space.
    batch('aero.gallery.lift',98)
    for x,y,u,v in ((19.232,-227.351,19.232,-218.181),
                    (19.232,-227.343,47.331,-227.343),
                    (INSIDE,-223.524,U,-223.524),
                    (INSIDE-.017,-223.495,INSIDE-.017,-218.18),
                    (47.332,-227.318,47.332,-223.473)):
        for z,h,m in ((.079,.158,STEEL),(1.072,.073,'A8AEA9'),(2.974,.144,'D6D4CB')):
            beam((x,y,F1+z),(u,v,F1+z),.032,h,m)
        block(min(x,u)-.03,min(y,v)-.03,max(x,u)+.03,max(y,v)+.03,F1)
    for j in range(16):
        x=20.39+j*1.712
        box((x,-227.345,F1+1.583),(.014,.02,2.885),'C9C5BA')
        if j%2:
            box((x,-225.415,F1+3.176),(.076,3.79,.022),'D5D4D0')
            for t in (-1,1):
                box((x-.861,-226.927+t*.037,F1+3.17),(1.413,.032,.021),'646665')
    # The same left turn is seen twice, first on leaving the lift (-Y),
    # then at the end of the passage (+X), towards the exterior doors.
    for x,y,n in ((22.16,-227.266,YP),(47.254,-225.39,XM)):
        box((x,y,F1+1.298),(.408,.121,2.596) if n==YP else (.121,.408,2.596),NAVY)
        sign((x+n[0]*.064,y+n[1]*.064,F1+1.289),.351,2.507,n,'aero_film_lower')
        block(x-.217,y-.217,x+.217,y+.217,F1)
    guide(21.619,-219.283,21.619,-225.119,F1)
    warning(21.619,-225.408,F1)
    guide(21.91,-225.408,42.368,-225.408,F1)
    warning(42.66,-225.408,F1)
    guide(42.66,-225.118,42.66,-217.045,F1)
    batch('aero.lights.lift',99)
    for y in (-219.802,-222.614):
        for x in (20.763,23.838):downlight(x,y,F1+3.18,.086,WHITE)
    for j in range(9):
        downlight(21.619+j*3.005,-225.423,F1+3.18,.086,WHITE)


def _emergency_exit(x,y,z):
    # Face-on green pictogram above the sliding-door motor. Mounted
    # silhouettes keep the tiny running figure readable without a new tile.
    box((x,y,z),(.084,.294,.265),'metal:C9CCC8')
    box((x-.043,y,z),(.012,.253,.228),'light:2BAA90')
    for v in (-.069,.069):
        box((x-.052,y+v,z+.016),(.008,.014,.156),'E2F3E6')
    box((x-.052,y,z+.094),(.008,.151,.012),'E2F3E6')
    tube((x-.057,y-.031,z+.051),(x-.063,y-.031,z+.051),.019,'E9F8EB',7)
    for u,h,v,j in ((-.022,.026,.022,-.018),(.02,-.017,.074,-.063),
                    (.019,-.014,-.034,-.081),(-.035,.017,-.082,-.024)):
        beam((x-.059,y+u,z+h),(x-.059,y+v,z+j),.009,.022,'E9F8EB')


def _trim():
    batch('aero.gallery.joints',98)
    # Flush satin skirtings along inside corners.
    for a,b,c,d in ((19.05,-233.36,22.34,-233.36),
                    (25.67,-226.049,53.341,-226.049),(27.94,-233.358,55.16,-233.358),
                    (55.124,-232.427,64.169,-232.427),(64.161,-232.411,64.161,-225.34),
                    (55.823,-225.831,55.823,-217.208),(55.828,-217.146,64.04,-217.146)):
        beam((a,b,F+.066),(c,d,F+.066),.054,.132,'metal:7B7872')
        block(min(a,c)-.04,min(b,d)-.04,max(a,c)+.04,max(b,d)+.04,F)
    for j in range(28):
        u=21.087+j*1.568
        v=-232.293 if u>55 else -233.241
        # Thin, flush transverse joints, separate from ceramic tile grain.
        part(u-.009,v,u+.009,-227.015,F,.004,'floor:7D7870',caps=(False,True))
    for x in (56.461,58.029,59.597,61.165,62.733):
        part(x-.009,-226.972,x+.009,-217.789,F,.004,'floor:817F79',caps=(False,True))
    for y in (-218.92,-223.18):
        part(64.457,y-1.321,65.596,y+1.321,F,.008,'565554',caps=(False,True))
        _emergency_exit(64.031,y,F+3.025)
    part(66.963,-223.721,68.211,-221.152,F,.005,'615E58',caps=(False,True))
    # Delicate wall stripe, brushed kickplate and two overhead slot grilles.
    for y in (-217.145,-232.412):
        for h,m in ((1.142,'A1AAA5'),(.07,SATIN)):
            box((62.69,y,F+h),(2.741,.041,.082),m)
        block(61.302,y-.042,64.103,y+.042,F)
    for x in (64.94,67.648):
        for s in (-1,1):
            box((x+s*.034,-221.01,F+3.114),(.032,4.657,.011),'55595B')
    # Daylight passage on the upper level. The intermediate sign repeats
    # the exit blade at the right-angle change in direction (position fitted).
    lightbox((60.676,-229.234,F+2.702),4.294,.408,XM,'aero_way_exit')
    for d in (-1,1):
        post(60.676,-229.234+1.82*d,F+2.901,.263,.017,AL)
    # Moving through a long gallery, the ceiling rhythm is the most
    # continuous visual cue. Lamps remain in the lighting batches.
    for j in range(11):
        x=25.753+3.56*j
        box((x,-229.537,F+3.159),(.204,6.723,.017),'D5D3CD')
        if j>=9:box((x,-221.454,F+3.159),(.204,8.812,.017),'D5D3CD')
        for y in (-226.474,-232.843):
            for s in (-1,1):
                box((x,y+s*.038,F+3.147),(2.538,.035,.018),'545355')
        if j%3==2:
            box((x-.922,-230.966,F+3.152),(.672,.67,.018),SATIN)
            box((x-.922,-230.966,F+3.141),(.637,.635,.009),'E3E3DB')
    for x,y in ((29.738,-230.81),(59.24,-221.14),(59.61,-221.14)):
        post(x,y,F+2.98,.18,.023,STEEL,8)
        box((x,y,F+2.953),(.181,.101,.079),STEEL)
        tube((x-.075,y,F+2.946),(x-.114,y,F+2.913),.039,'181C20',8)


def _fronts():
    batch('aero.gallery.fronts',125)
    # Thin front elevations only. The long faces beside the services
    # core are warm panels. Closed glazed/shutter bays face the windows.
    for i in range(7):
        x=27.599+i*3.962
        box((x,-226.057,F+1.596),(3.941,.088,2.935),'wall:DAD3C4')
        box((x,-226.112,F+2.827),(3.932,.117,.253),'metal:C0B9AD')
        box((x,-226.115,F+.072),(3.945,.128,.144),SATIN)
        if i in (1,5):
            box((x,-226.142,F+1.172),(1.789,.108,2.34),'metal:948E81')
            for d in (-1,1):
                box((x+d*.412,-226.203,F+1.137),(.811,.032,2.236),'C9BFAE')
                box((x+d*.139,-226.234,F+.971),(.191,.055,.031),AL)
            box((x,-226.197,F+2.517),(.712,.069,.19),'8F8879')
    block(25.614,-226.298,53.412,-225.991,F)
    for i in range(4):
        x=31.432+6.752*i
        box((x,-233.384,F+2.679),(6.73,.161,.565),
            ('A58C70','6E594A','938873','766961')[i])
        box((x,-233.27,F+2.476),(6.748,.217,.068),'metal:B8AA96')
        box((x,-233.271,F+1.241),(6.684,.262,2.351),'8A8982' if i%2==0 else '526A6D')
        if i%2==0:
            for j in range(19):
                box((x,-233.121,F+.146+j*.118),(6.556,.038,.019),'metal:AEAEA9')
        else:
            for j in range(4):
                u=x-2.466+j*1.644
                box((u,-233.118,F+.506),(1.623,.061,.819),'A3A9A5')
                panel(u-.82,-233.071,u+.82,-233.071,F+.092,2.288,GLASS)
            for j in range(5):
                box((x-3.287+j*1.644,-233.056,F+1.236),(.076,.117,2.386),AL)
        for s in (-1,1):
            box((x+s*3.244,-233.191,F+1.578),(.183,.493,3.156),'wall:D9D0BD')
        block(x-3.394,-233.48,x+3.395,-232.882,F)
    # Low public bench and waste-sorting cabinets visible beyond the arch.
    box((29.061,-232.46,F+.374),(1.958,.069,.72),STEEL)
    box((29.061,-232.46,F+.787),(2.156,.57,.126),'9C7858')
    for d in (-1,1):
        box((29.061+d*.748,-232.46,F+.358),(.117,.428,.716),'6A5948')
    block(27.954,-232.833,30.171,-232.107,F)
    for j in range(4):
        x=30.656+j*.5
        box((x,-232.505,F+.457),(.485,.594,.914),'DDDDD6')
        box((x,-232.19,F+.405),(.24,.041,.43),'A0A59C')
        box((x,-232.19,F+.761),(.291,.036,.084),('588094','9D6853','769057','72706C')[j])
        box((x,-232.519,F+.923),(.284,.221,.019),SEAL)
    block(30.398,-232.836,32.442,-232.139,F)


def _rental():
    # Only the front of the rental desks is visible from the exit. A
    # timber end cheek and a single freestanding sign mark the return.
    batch('aero.gallery.rental',89)
    part(55.794,-225.251,55.953,-217.114,F,2.597,'A68361')
    for v in (-223.564,-219.834):
        box((56.382,v,F+.514),(1.117,3.645,1.028),'AA8762')
        box((56.36,v,F+1.043),(1.318,3.69,.088),'E8D9BE')
        box((56.972,v,F+.513),(.113,3.287,.734),'E4D9C7')
        box((57.04,v,F+.08),(.057,3.6,.157),STEEL)
        box((56.325,v,F+1.178),(.143,.112,.215),STEEL)
        box((56.37,v,F+1.428),(.112,.578,.335),'494746')
        for j in range(3):
            t=v+.646*j-.837
            box((55.957,t,F+1.867),(.051,.448,.701),AL)
            panel(55.985,t-.196,55.985,t+.196,F+1.56,.608,
                  ('DFD6C4','C4AC87','DAC991')[j])
    part(55.83,-225.336,57.291,-225.161,F,2.281,'AC8C65')
    part(55.817,-224.982,57.437,-224.734,F,2.506,'wall:E2DACB')
    part(55.83,-218.067,57.44,-217.123,F,2.83,'wall:D0C8BD')
    part(55.83,-225.22,57.34,-217.116,F+2.548,.395,'A68969')
    block(55.82,-225.414,57.47,-217.041,F)
    # Corner facing the viewer, and slim yellow / white counter notices.
    part(55.912,-221.562,57.302,-221.118,F,3.16,PLASTER)
    box((57.33,-221.331,F+1.211),(.071,.182,.266),SATIN)
    for j,c in enumerate(('D4A739','E8E2D7')):
        box((56.318+j*.561,-225.341,F+1.553),(.373,.027,.611),c)
        for h in (1.52,1.604,1.728):
            box((56.318+j*.561,-225.357,F+h),(.26,.009,.018),'796A59')
    batch('aero.lights.rental',74)
    for y in (-224.16,-222.66,-220.48,-218.82):downlight(56.676,y,F+2.548,.064,WARM)


def _seating():
    # A short line of stacked capsule vending machines beside the seats.
    # Clear drums, coloured tokens, shuttered chutes and projecting knobs.
    batch('aero.gallery.return',104)
    part(59.584,-226.171,64.182,-226.011,F,2.431,'wall:D9D4C8')
    part(59.584,-226.171,64.182,-226.011,F+2.431,.702,'wall:EAE6DB')
    part(64.017,-226.101,64.195,-225.336,F,3.137,PLASTER)
    block(59.555,-226.213,64.202,-225.244,F)
    prototype('aero.gallery.capsule')
    for i in range(2):
        h=i*.742
        box((0,0,h+.205),(.315,.402,.386),'E3E3DB')
        box((0,0,h+.722),(.315,.402,.054),'F3F1E8')
        box((0,-.054,h+.538),(.308,.238,.345),'B1B5AF')
        box((0,.08,h+.541),(.264,.034,.301),'557390' if i else 'CB8A59')
        for a,b,c in ((-.044,.476,'DBB750'),(.071,.541,'DDD5B3'),(.011,.633,'7897AA')):
            tube((a,.094,b+h),(a,.123,b+h),.047,c,7,caps=(False,True))
        for j in range(5):
            a=pi*j/5
            b=pi*(j+1)/5
            panel(.157*cos(a),.081+.163*sin(a),.157*cos(b),.081+.163*sin(b),
                  h+.384,.315,'glass:C0D4CE')
        tube((0,.199,h+.276),(0,.232,h+.276),.086,AL,8,caps=(False,True))
        box((0,.231,h+.276),(.122,.043,.047),'EFEEE6')
        box((0,.207,h+.094),(.208,.025,.089),'6A7883')
    for i in range(6):duplicate('aero.gallery.capsule',(59.817+i*.326,-225.805,F),47)
    batch('aero.gallery.seating',88)
    box((62.851,-225.682,F+.348),(2.148,.101,.106),STEEL)
    for i in range(4):
        x=62.033+i*.548
        box((x,-225.631,F+.43),(.513,.59,.092),'5B747D')
        beam((x,-225.889,F+.471),(x,-225.98,F+.941),.509,.082,'607C86')
        if i in (0,3):
            for d in (-1,1):
                beam((x,-225.647,F+.371),(x,-225.647+d*.236,F+.017),.071,.046,SATIN)
            box((x,-225.648,F+.021),(.082,.579,.042),STEEL)
    for i in range(5):
        x=61.749+i*.548
        post(x,-225.719,F+.363,.259,.023,SATIN,6)
        tube((x,-225.897,F+.62),(x,-225.426,F+.62),.026,SATIN,8)
    for x in (59.764,61.468):
        box((x,-225.864,F+.043),(.096,.379,.086),STEEL)
    # A return view into the public hall through the outer pair of doors.
    box((64.052,-221.05,F+1.481),(.042,.217,.422),'B0AB9F')
    box((64.024,-221.05,F+1.489),(.019,.184,.373),'E7E2D1')
    block(63.991,-221.18,64.088,-220.917,F)


def build():
    _landing()
    _thresholds()
    _lift_passage()
    _trim()
    _fronts()
    _rental()
    _seating()

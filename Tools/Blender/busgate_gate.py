"""T1 international bus gate furniture. All dimensions in metres.

KIX photographs, used for desk silhouettes, louvers, gate number proportions
and restrained waiting-state graphics, not for the current flight schedule.
https://kix-base.hatenablog.com/entry/2019/04/28/210041 (old 111)
https://trip.anakama.com/ana-flying-honu-charterflight2/ (201/202)
https://ameblo.jp/h916-kibiexp31/entry-12936119435.html (G18, apron beacon)
A single idle standby display and a dark secondary panel convey no booking,
boarding group, gate change, destination or invitation to go onto the apron.
"""
import kit
from kit import batch, block, box, duplicate, lightbox, quad, sign, tube
from terminal import F1
from busgate_access import LID, SILVER, GREY, BRIGHT, BASE, DARK, WALL

ROW=104.32
PEARL='wall:E1E0D7'
SCREEN='161B23'


def _console(x,s):
    # Extruded return at the passenger edge rolls back above the black seam.
    section=((-.294,.127),(-.344,.863),(-.339,.894),(-.252,1.067),
             (-.212,1.082),(.326,1.082),(.326,.827),(.273,.793),(.273,.127))
    profile=[(x+t*.416,y,z) for t in (-1,1) for y,z in section]
    n=len(section)
    faces=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    faces.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    kit.cur.add(profile,faces,PEARL)
    kit.cur.m[-len(faces)+1]=BASE
    box((x,-.005,.068),(.778,.508,.136),SILVER,caps=(False,False))
    box((x,.05,1.087),(.842,.527,.014),BRIGHT)
    # Upper access panel and two file drawers, visible from inside the gate.
    for z,r in ((.295,.27),(.608,.324)):
        box((x,.279,z),(.751,.022,r),'C8C9C6')
        box((x,.298,z+r*.29),(.158,.021,.018),GREY)
    # Monitor arm and optical reader, protected by a smoked scanner bezel.
    p=x+s*.074
    box((p,.054,1.104),(.246,.163,.021),BASE)
    box((p,.043,1.205),(.046,.05,.185),DARK)
    box((p,.051,1.333),(.398,.047,.301),'202429')
    box((p,.078,1.337),(.373,.008,.263),SCREEN)
    box((p,.011,1.325),(.229,.034,.147),DARK)
    for i in range(4):
        box((p,-.007,1.361-i*.017),(.154,.004,.007),SCREEN)
    box((p,.218,1.104),(.366,.125,.021),DARK)
    for i in range(3):
        box((p,.193+i*.031,1.118),(.335,.018,.007),'41464B')
    a=x-.31*s
    box((a,-.074,1.124),(.157,.241,.064),DARK)
    box((a,-.128,1.159),(.118,.112,.009),'metal:3B4850')
    box((a,-.022,1.207),(.153,.055,.107),BASE)
    box((a,-.070,1.273),(.155,.165,.046),DARK)
    box((a,-.154,1.277),(.06,.005,.008),'6E9A8A')


def _pier(s):
    x=s*3.11
    box((x,.422,LID/2),(.946,1.028,LID),WALL,caps=(False,False))
    # Stainless ventilation and flush electrical cabinet under the pier.
    box((x,.42,.541),(1.08,1.178,.996),GREY,caps=(False,True))
    box((x,.42,.064),(1.015,1.132,.128),BASE,caps=(False,False))
    box((x,.418,1.316),(1.062,1.156,.561),'C9C9C3')
    box((x,-.165,1.326),(.012,.014,.523),GREY)
    box((x,-.18,1.296),(.083,.031,.032),BRIGHT)
    for i in range(9):
        a=x+(i-4)*.104
        box((a,-.178,.558),(.027,.023,.722),BASE)
        box((a+.013,-.19,.558),(.007,.006,.713),SILVER)
    box((x,.42,1.038),(1.099,1.195,.028),SILVER)
    box((x,.42,.112),(1.094,1.187,.041),SILVER)


def _post(x,y,top=.917):
    tube((x,y,0),(x,y,.026),.171,BASE,12,caps=(False,True))
    tube((x,y,.026),(x,y,.048),.128,SILVER,10,caps=(False,True))
    tube((x,y,.048),(x,y,.835),.036,BRIGHT,10,caps=(False,False))
    tube((x,y,.827),(x,y,top),.048,BASE,10,caps=(False,True))


def _desks():
    # Lightbox in the middle is unique. Reflected corners and both LCD
    # housings are shared across gates in the same prototype.
    box((0,.22,2.862),(4.534,.449,.884),'metal:B1AFA4')
    box((0,.21,LID-.036),(4.622,.489,.072),SILVER,caps=(True,False))
    box((0,.193,2.402),(4.54,.473,.048),BRIGHT)
    box((0,-.009,2.862),(3.927,.023,.727),BASE)
    for s in (-1,1):
        x=s*1.289
        box((s*2.217,.17,2.862),(.104,.56,.889),SILVER)
        lightbox((x,-.073,2.862),1.444,.824,(0,-1),
                 'busgate_lcd_idle' if s<0 else 'busgate_sleep_idle',
                 depth=.121,trim=.022)
        _console(s*.948,s)
        _pier(s)
        _post(s*2.35,-.225)
        _post(s*1.58,-.225)
        box((s*2.031,-.225,.868),(1.358,.013,.058),'24252A')
        box((s*2.699,-.195,.868),(.057,.085,.078),DARK)
        box((s*1.369,-.224,.868),(.046,.046,.087),BASE)
        sign((s*1.965,-.233,.868),.408,.039,(0,-1),'busgate_film_belt')
    # Tensioned belt across the wicket only in its parked state.
    for s in (-1,1):
        box((s*.51,-.306,.876),(.051,.066,.105),BASE)
    box((0,-.306,.874),(1.012,.013,.064),'8E2C38')


def _priority():
    for s in (-1,1):
        a=s*.222
        tube((a,.035,.045),(a,.035,1.389),.017,BRIGHT,8)
        box((a,0,.029),(.062,.38,.058),GREY,caps=(False,True))
    lightbox((0,0,1.122),.478,.549,(0,-1),'busgate_panel_priority',
             depth=.039,trim=.009)


def _timeboard():
    # A G18 photograph shows the mobile trolley, including its empty time
    # aperture. One parked unit per lounge is an estimate. No fixed bay or
    # particular boarding time is implied by its position.
    frame='metal:24252A'
    for s in (-1,1):
        x=s*.259
        for t in (-1,1):
            y=t*.169
            tube((x-.018,y,.034),(x+.018,y,.034),.034,'343637',12)
            box((x,y,.079),(.055,.061,.056),SILVER)
            tube((x-.028,y,.034),(x+.028,y,.034),.013,BRIGHT,8)
    kit.cur.add([(s*w,t*d,z) for w,d,z in ((.34,.232,.092),(.34,.232,.144),
                                            (.313,.094,.331))
                 for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(k+i,k+(i+1)%4,k+(i+1)%4+4,k+i+4)
                 for k in (0,4) for i in range(4)]+[(3,2,1,0)],frame)
    box((0,0,1.073),(.62,.164,1.498),frame)
    box((0,-.086,.792),(.534,.022,.934),'17191D')
    box((0,-.099,.8),(.466,.009,.858),'1A1C21')
    for s in (-1,1):
        box((s*.304,-.006,1.078),(.024,.186,1.508),'metal:36383B',caps=(False,True))
        for z in (.37,1.269,1.732):
            tube((s*.313,-.05,z),(s*.318,-.05,z),.009,SILVER,6)
    sign((0,-.085,1.707),.576,.192,(0,-1),'busgate_panel_board')
    # Blank mechanical time insert with recessed centre toggle.
    box((0,-.091,1.499),(.561,.02,.182),'707375')
    box((0,-.103,1.499),(.545,.008,.168),'777A7C')
    for z in (1.308,1.353):
        box((0,-.092,z),(.025,.022,.026),BRIGHT)


def gates(h):
    old=kit.cur
    name='busgate.counter'
    if name not in kit._meshes:
        kit.prototype(name)
        _desks()
        kit.prototype('busgate.priority')
        _priority()
        kit.prototype('busgate.board')
        _timeboard()
    for n,x in h.gates:
        duplicate(name,(x,ROW,F1),98)
        for s in (-1,1):
            p=x+s*3.11
            block(p-.55,ROW-.242,p+.55,ROW+1.019,F1)
            p=x+s*.948
            block(p-.432,ROW-.348,p+.432,ROW+.326,F1)
            p=x+s*1.965
            block(p-.554,ROW-.269,p+.554,ROW-.186,F1)
            for t in (1.58,2.35):
                a=x+s*t
                block(a-.17,ROW-.396,a+.17,ROW-.054,F1)
        block(x-.533,ROW-.339,x+.533,ROW-.272,F1)
        if n in (102,105):
            px,py=x+3.21,ROW-.704
            duplicate('busgate.board',(px,py,F1),44)
            block(px-.34,py-.232,px+.34,py+.232,F1)
        batch('busgate.number.'+str(n),127)
        lightbox((x,-.073+ROW,F1+2.866),.904,.925,(0,-1),
                 'busgate_lit_'+str(n),depth=.129,trim=.019)
        kit.world.setdefault('internationalBusGates',[]).append([n,x,102.,F1])
    # One priority marker per room, set at the end seat of the nearest
    # row, not in a running queue or in front of an active flight display.
    p,q=(-391.87,100.05) if h.tag=='101' else (-152.87,98.0)
    duplicate('busgate.priority',(p,q,F1),37)
    block(p-.254,q-.19,p+.254,q+.19,F1)
    kit.cur=old

"""Public Canyon edge, 2F and 3F. The 14.4 m structural module and old
bridge/elevator sightlines follow terminal.py and daas01. Brass case heads,
lit shelves and slats reference pop5_03/04; hanging boards reference pop0_21.
The renovation plan (t1renovation p.21) supersedes the old public 3F
shopping floor. The 3F public rooms and stair
returns now live in amenities.py. Exact doors, finishes and
retail arrangements are inferred, not claims about present tenants. The
displays are closed, with no invented navigable interior behind the glazing.
"""
from math import sin, cos, pi
import kit
from kit import batch, duplicate, box, beam, quad, tube, sign, block, lightbox
from terminal import B, F2, DOORS, WALL, LIFT_X

F3 = -5.0
WIDTH = B/2
STEEL = 'metal:B6BFC0'
BRASS = 'metal:BD9C6B'
FRAME = 'metal:484D4E'
SEAL = '20282D'
GLASS = 'glass:7EB3AB'
WARM = 'light:FFEDD3'
SHELL = 'wall:EBE3CC'
OAK = 'wall:BA8F60'
FACING = (0, -1)


def pane(x, y, z, w, h, color):
    l, r = x-w/2, x+w/2
    quad((l, y, z), (r, y, z), (r, y, z+h), (l, y, z+h), color)


def shell(x, z):
    # Recess between the existing curtain wall (y=4) and the cases.
    box((x, 3.82, z+.095), (7.193, .33, .19), FRAME)
    box((x, 3.82, z+.304), (7.178, .36, .23), SHELL)
    box((x, 3.806, z+.437), (7.193, .38, .036), BRASS)
    box((x, 3.755, z+3.132), (7.178, .474, .693), BRASS)
    box((x, 3.74, z+2.764), (7.193, .51, .056), FRAME)
    box((x, 3.736, z+2.72), (7.01, .118, .034), WARM)
    box((x, 3.753, z+3.489), (7.189, .432, .036), STEEL)
    for side in (-1, 1):
        u = x+side*3.535
        box((u, 3.831, z+1.594), (.117, .317, 2.278), FRAME)
        box((u, 3.649, z+1.594), (.068, .056, 2.278), BRASS)


def glazing(x, z):
    for i in range(4):
        u = x+(i-1.5)*1.74
        pane(u, 3.688, z+.46, 1.736, 2.272, GLASS)
        if i:
            box((u-.87, 3.686, z+1.595), (.023, .039, 2.269), STEEL)


PALETTES = {
    'gifts': ('764631', 'BC8655', 'C05849', 'DBBA74', 'EECBA6', '99615D'),
    'tea': ('43543F', '7C986E', 'C3C29B', '9DAE6D', 'D9B471', '45614F'),
    'goods': ('394856', 'A65C4C', '8AADA8', 'C69A64', '7D8879', '506475'),
    'sweets': ('805046', 'F2DDA7', 'D4856B', 'CEA158', 'E8D3B3', '964D52'),
    'craft': ('5E5149', '91B6B7', 'DDB978', 'EEE8DC', 'C78976', '537595')
}


def disc(x, y, z, radius, color):
    def point(i):
        a = 2*pi*i/8
        return x+radius*cos(a), y+radius*sin(a), z
    for i in range(4):
        quad(point(2*i), point(2*i+1), point(2*i+2), (x, y, z), color)


def turned(x, z, profile, tone, stripe, accent, y=3.848):
    # Round profiles share one cap. The lower end always sits on a shelf.
    def ring(i, p):
        a = 2*pi*i/8
        return x+p[0]*cos(a), y+p[0]*sin(a), z+p[1]
    for j, (a, b) in enumerate(zip(profile, profile[1:])):
        for i in range(8):
            quad(ring(i, a), ring(i+1, a), ring(i+1, b), ring(i, b),
                 accent if j == stripe else tone)
    r, h = profile[-1]
    disc(x, y, z+h, r, accent if stripe == len(profile)-2 else tone)


def pottery(x, z, index, tone):
    # A necked vase and a shallow bowl. The inner wall is turned back at the lip.
    if index % 2:
        profile = ((.067, 0), (.113, .166), (.097, .248),
                   (.045, .31), (.045, .394), (.034, .394), (.034, .339))
    else:
        profile = ((.052, 0), (.052, .018), (.102, .078),
                   (.129, .159), (.119, .159), (.087, .078), (.049, .043))

    turned(x, z, profile, tone, 4 if index % 2 else 3, 'E5D5BC')


def merchandise(x, z, style, row, cell, colors, variant=0):
    # Accent / flexible space next to the products for a small title ticket.
    idx = 2*row+cell+variant*7
    tag = (row+cell+variant) % 2
    if tag:
        left=x+(.536 if variant%3==1 else -.574)
        pane(left, 3.714, z-.043, .199, .051, 'EEDFC4')
        pane(left, 3.711, z-.017, .118, .008, '74604F')
        pane(left, 3.711, z-.032, .092, .006, '8E7766')
    count=3+int((2*row+cell+2*variant)%5>=2)
    if style == 'craft':
        count=2+(row+cell+variant)%2
        for i in range(count):
            u=x+(i-(count-1)/2)*(.543 if count==2 else .441)
            pottery(u, z, idx+i, colors[1+(idx+i) % 5])
    elif style == 'tea':
        for i in range(count):
            u=x+(i-(count-1)/2)*(.426 if count==3 else .349)
            h = .21+.047*((idx+i//2) % 4)
            turned(u, z, ((.106, 0), (.106, h), (.11, h+.026)),
                   colors[1+(idx+i//2) % 5], 1, BRASS)
            sign((u, 3.735, z+h/2), .069, .136, FACING, 'arc_sencha')
    elif style == 'goods':
        for i in range(count):
            u=x+(i-(count-1)/2)*(.446 if count==3 else .39)
            h = .32+.04*((idx+i//2) % 4)
            box((u, 3.85, z+h/2), (.303, .169, h), colors[1+(idx+i) % 5])
            box((u, 3.85, z+h+.018), (.144, .048, .036), FRAME)
            box((u, 3.742, z+.12), (.254, .058, .19), colors[1+(idx+i+1) % 5])
            pane(u, 3.708, z+.18, .23, .011, 'D8CFB5')
    else:
        for i in range(count):
            u=x+(i-(count-1)/2)*(.435 if count==3 else .392)
            tone = colors[1+(idx+i//2) % 5]
            stack = 1+(i+idx+i//2+variant//2) % 3
            for j in range(stack):
                h = z+.113*j
                box((u, 3.852, h+.056), (.345, .194, .112), tone)
                pane(u, 3.752, h+.075, .345, .013, 'ECD2A0')
                pane(u-.072, 3.749, h+.002, .031, .111, 'F6E3C6')
            sign((u+.067, 3.747, z+.113*stack-.072), .124, .051, FACING,
                 'arc_box' if style == 'gifts' else 'arc_cake')


def inset(x,z,key,width,center=3.492,height=None):
    """A metal carrier and a separate opaque enamel face under a hood."""
    h=height if height is not None else width*108/684
    box((x,center+.012,z),(width+.044,.046,h+.044),FRAME)
    box((x,center-.008,z),(width+.021,.024,h+.018),BRASS)
    sign((x,center-.022,z),width,h,FACING,'arc_'+key)


def featured(x,z,style,colors,variant):
    """A single composition fitting the 1.062 m central shelf."""
    tone=colors[1+variant%5]
    if style=='goods':
        box((x,3.851,z+.153),(.514,.179,.306),tone)
        box((x,3.746,z+.119),(.429,.044,.166),colors[4])
        for s in (-1,1):
            box((x+s*.144,3.746,z+.1555),(.039,.058,.311),FRAME)
            box((x+s*.144,3.713,z+.195),(.047,.012,.026),BRASS)
            beam((x+s*.132,3.842,z+.304),(x+s*.093,3.842,z+.406),.027,.025,FRAME)
        box((x,3.842,z+.406),(.192,.031,.026),FRAME)
    elif style=='tea':
        p=x-.12
        turned(p,z,((.062,0),(.116,.081),(.111,.147),(.082,.184),
                    (.089,.201),(.027,.222),(.026,.25)),tone,3,BRASS)
        tube((p+.08,3.848,z+.098),(p+.217,3.848,z+.201),.031,tone)
        for a,b in (((-.081,.058),(-.18,.06)),((-.18,.06),(-.196,.179)),
                    ((-.196,.179),(-.081,.163))):
            width=.027 if a[0]==-.18 else .023
            beam((p+a[0],3.848,z+a[1]),(p+b[0],3.848,z+b[1]),width,.023,tone)
        for dx in (.228,.386):
            turned(x+dx,z,((.038,0),(.062,.094),(.055,.096),(.047,.066)),
                   colors[3],1,BRASS)
    elif style=='craft':
        box((x-.145,3.851,z+.044),(.303,.213,.088),OAK)
        pottery(x-.145,z+.088,1,tone)
        pottery(x+.155,z,0,colors[3])
    elif style=='sweets':
        for dx,h,c in ((-.25,.14,colors[2]),(0,.29,tone),(.25,.18,colors[1])):
            turned(x+dx,z,((.102,0),(.102,h),(.106,h+.028)),c,1,BRASS)
        sign((x,3.741,z+.159),.116,.048,FACING,'arc_cake')
    else:
        box((x,3.852,z+.057),(.664,.186,.114),colors[2])
        box((x,3.852,z+.298),(.436,.185,.368),tone)
        pane(x-.093,3.756,z+.114,.032,.368,'F1E2B5')
        pane(x,3.755,z+.314,.436,.029,'F1E2B5')
        sign((x+.068,3.754,z+.218),.161,.067,FACING,'arc_box')


# Bay compositions stay distinct even after reversal. The small display
# ledge (1) carries a single feature piece instead of a full row of stock.
# Columns: shelf schedule, name offset, name width, backboard finish.
CASES={
    10: ((3,1,2,3),-1.407,3.15,'394856'),
    11: ((2,3,2,1), 1.089,3.51,'555044'),
    12: ((2,1,3,1), 1.335,3.35,'5E5149'),
    13: ((1,2,2,3),-1.115,3.04,'3D5456'),
    14: ((3,2,1,1),-.713,3.27,'805046'),
    15: ((1,3,3,2), 1.245,3.51,'654244'),
    16: ((1,3,2,3), .635,2.98,'43543F'),
    17: ((3,3,1,2),-1.323,3.44,'384842'),
    18: ((3,2,2,3),-1.205,3.31,'764631'),
    19: ((2,1,2,3),  .818,3.55,'60493E'),
}


def display(x,z,style,variant):
    colors=PALETTES[style]
    counts,name_offset,w,back=CASES[variant]
    pane(x,3.982,z+.43,7.01,2.32,'wall:'+back)
    glazing(x,z)
    # Separate islands of merchandise with shorter ledges, a larger
    # grouping at one end and a deliberately quiet bay. Each site has
    # its own sequence. The structural case and merchandise stay shared.
    for i,n in enumerate(counts):
        u=x+(i-1.5)*1.74
        for j in range(n):
            level={1:.82,2:.71,3:.64}[n]
            h=z+level+j*(.637 if n==3 else .86)
            box((u,3.852,h),(1.723,.263,.047),SHELL)
            box((u,3.731,h-.035),(1.692,.018,.016),WARM)
            merchandise(u,h+.024,style,j,i,colors,variant)
        if n==1:
            # A raised product rather than another poster in the wide gap.
            a=z+1.75
            box((u,3.85,a),(1.062,.266,.052),BRASS)
            featured(u,a+.026,style,colors,variant+i)
    for dx in (-1.74,0,1.74):
        box((x+dx,3.933,z+1.61),(.081,.106,2.27),BRASS)
    # pop5_03: name near a jamb, not a central full-width video panel.
    inset(x+name_offset,z+3.127,style,w)


# 2025-08-20, https://invest.kenchiqoo.net/?p=2601 photos IMG_8016,
# 8017, 8018, 8020. The order of the three rooms, wall flags, white
# doors and low acoustic lining are visible. https://nicklee.tw/754/kansai-airport/
# figure 6 and photo 3-1 put the rooms by the southern lift, between
# E and F. Align to half-bays, without claiming measured door positions.
PUBLIC_H = 2.89
LINER = 'wall:D4D3CD'
PLINTH = 'metal:9FA6A1'
DOOR = 'wall:E3E4DE'
REVEAL = 'metal:C3C2BB'
BLACK = '252427'


def ceiling3(x,z,top):
    # Close the edge above the suspended lining. The original columns
    # continue uninterrupted above and below this nonstructural soffit.
    h=z+PUBLIC_H
    kit.continuous_x((x,1.63,h+.061),(WIDTH,4.62,.122),'roof:DFDED6')
    box((x,-.731,(h+z+top)/2+.003),(7.198,.103,top-PUBLIC_H-.006),'wall:C7C7C0')
    box((x,-.747,h-.015),(7.191,.087,.046),FRAME)
    for dx in (-1.8,1.8):
        u=x+dx
        tube((u,1.986,h-.019),(u,1.986,h+.005),.102,REVEAL,12)
        disc(u,1.986,h-.022,.076,'light:FFF8E9')
    # A shadow gap around a clipped-in inspection cover.
    box((x,1.411,h-.004),(.618,.618,.011),'777774')
    box((x,1.411,h-.009),(.596,.596,.009),'roof:DBDAD1')


def partition(x,z,style):
    # Pale enamel sheet and impact strip along the wall. The 8 mm seams
    # stop at the skirting. No glass or second drawn surface behind them.
    color={'mist':'wall:D4D3CD','cool':'wall:C5C9C8','warm':'wall:D9D6CE'}[style]
    box((x,3.907,z+1.452),(WIDTH,.141,2.904),'wall:797E7C')
    for dx in (-2.7,-.9,.9,2.7):
        box((x+dx,3.82,z+1.566),(1.793,.065,2.673),color)
    box((x,3.811,z+.122),(7.194,.084,.218),PLINTH)
    box((x,3.797,z+.012),(7.191,.071,.024),'545D5D')
    if style=='cool':
        box((x,3.759,z+.359),(7.195,.067,.038),STEEL)
        box((x,3.777,z+.296),(7.195,.044,.083),REVEAL)


def service3(x,z):
    # Closed service leaf. All public openings have their own returns and
    # walk surfaces in amenities instead of this back wall.
    a=x-.664
    b=x+.664
    for l,r in ((x-WIDTH/2,a),(b,x+WIDTH/2)):
        box(((l+r)/2,3.872,z+1.4515),(r-l,.188,2.903),LINER)
        box(((l+r)/2,3.771,z+.125),(r-l-.003,.044,.235),PLINTH)
        box(((l+r)/2,3.745,z+.355),(r-l-.005,.095,.032),REVEAL)
    box((x,3.872,z+2.562),(1.328,.189,.663),LINER)
    box((x,3.959,z+1.116),(1.328,.05,2.232),SEAL)
    box((x,3.897,z+1.111),(1.303,.081,2.203),'wall:BABEBB')
    box((x+.537,3.842,z+1.07),(.04,.044,.16),FRAME)
    tube((x+.537,3.843,z+1.076),(x+.537,3.79,z+1.076),.015,STEEL)
    tube((x+.409,3.79,z+1.076),(x+.549,3.79,z+1.076),.014,STEEL)
    for p in (a+.017,b-.017):
        box((p,3.842,z+1.115),(.033,.196,2.229),REVEAL)


def screen3(x,z):
    # Only the upper bay is glazed here. The existing terminal kit owns
    # the green rail, lower pane, floor edge, steel stair and lift approach.
    for j in range(4):
        u=x-2.7+j*1.8
        pane(u,-.8,z+1.155,1.772,PUBLIC_H-1.184,'glass:93B3B6')
        box((u-.9,-.799,z+2.01),(.026,.066,1.714),STEEL)


def flag3(x,z,front,back,small=False):
    # Clear headroom in the lower acoustic soffit. Grey mounting shoes
    # stay above the sign instead of cutting through the front legend.
    h=.395 if small else .408
    w=1.826 if small else 2.015
    for v in (1.10,2.38):
        box((x,v,z+PUBLIC_H-.048),(.042,.046,.103),FRAME)
    lightbox((x,1.74,z+PUBLIC_H-.093-h/2),w,h,(1,0),'arc_'+front,
             'arc_'+back,depth=.106,trim=.013)


def wall(x,z,style):
    # Long, continuous runs of acoustic partitions. Boundaries are set
    # by the fit-out schedule, not a repeating modulo of shop identities.
    face,trim={'stone':('wall:D5D2C8',STEEL),'oak':('wall:B08C68',BRASS),
               'linen':('wall:E6E0D4',OAK)}[style]
    box((x,3.873,z+1.736),(7.193,.213,3.468),face)
    box((x,3.766,z+.083),(7.184,.126,.166),FRAME)
    box((x,3.744,z+3.287),(7.184,.173,.347),trim)
    box((x,3.73,z+3.097),(7.179,.165,.032),FRAME)
    n={'stone':4,'oak':8,'linen':5}[style]
    for i in range(n):
        p=x+7.2*((i+.5)/n-.5)
        box((p,3.752,z+1.618),(7.2/n-.012,.042,2.895),face)
    if style=='oak':
        for j in range(6):
            box((x,3.724,z+2.606+j*.055),(7.151,.033,.025),'5E5445')
    if style=='stone':
        box((x,3.731,z+.806),(7.191,.021,.018),trim)
    if style=='linen':
        box((x,3.725,z+.966),(7.19,.068,.072),OAK)


def screen(x, z, width, joined=False):
    # Fritted glass and champagne mullions at the quieter stretches.
    n = round(width/1.2)
    w = width/n
    pane(x, 3.972, z+.08, width-.012, 3.29, 'wall:446365')
    for i in range(n):
        u = x+width*((i+.5)/n-.5)
        pane(u, 3.833, z+.152, w-.018, 3.17, GLASS)
        pane(u, 3.864, z+.19, w-.05, 1.173, 'wall:8BA4A3')
        for h in (1.411, 1.474, 1.516):
            pane(u, 3.85, z+h, w-.074, .018, 'CBD6D2')
    # The preceding bay owns the shared mullion. A full isolated screen
    # still has both posts, including the narrow returns at the two ends.
    for i in range(1 if joined else 0,n+1):
        u = x+width*(i/n-.5)
        box((u, 3.864, z+1.73), (.037, .206, 3.442), STEEL)
    box((x, 3.808, z+.083), (width-.01, .27, .164), FRAME)
    box((x, 3.80, z+3.381), (width-.01, .32, .259), BRASS)
    box((x, 3.72, z+3.226), (width-.12, .056, .044), WARM)


def cooler_case(x,z,side,color):
    u=x+side*.696
    box((u,3.731,z+.068),(1.205,.468,.136),FRAME)
    box((u,3.737,z+.494),(1.344,.504,.756),color)
    box((u,3.74,z+1.924),(1.344,.509,.119),color)
    for dx in (-.623,.623):
        box((u+dx,3.74,z+1.371),(.091,.503,1.008),color)
    box((u,3.824,z+1.372),(1.17,.263,1.002),'D6D7CD')
    # A true recess in front of the back wall. Use rails, never a flat
    # image of cans hiding the shelf geometry.
    for dx in (-.573,.573):
        box((u+dx,3.477,z+1.368),(.031,.049,.978),FRAME)
    pane(u,3.451,z+.885,1.131,.968,GLASS)
    for j in range(3):
        h=z+.906+.318*j
        box((u,3.574,h),(1.152,.217,.029),STEEL)
        box((u,3.465,h-.008),(1.14,.035,.071),FRAME)
        box((u,3.567,h+.286),(1.124,.041,.018),WARM)
        for i in range(8):
            a=u+.139*(i-3.5)
            box((a,3.439,h-.008),(.085,.024,.034),'metal:B7BFC1')
            pane(a,3.425,h-.014,.054,.013,'BFD2CD')
    box((u-.107,3.473,z+.362),(.87,.092,.214),FRAME)
    box((u-.107,3.444,z+.378),(.786,.049,.131),SEAL)
    box((u-.107,3.425,z+.322),(.778,.026,.021),STEEL)
    box((u+.417,3.465,z+.672),(.302,.095,.287),SEAL)
    box((u+.379,3.427,z+.685),(.147,.036,.122),'405760')
    box((u+.514,3.424,z+.714),(.016,.033,.093),STEEL)
    for i in range(7):
        pane(u-.524,3.481,z+.536+i*.026,.119,.009,'27313B')
    pane(u+.055,3.481,z+.659,.211,.035,SEAL)
    tube((u+.111,3.48,z+.587),(u+.111,3.431,z+.587),.038,BRASS)


def wrap(x,y,z,radius,key):
    # A label follows the two forward facets of the octagonal bottle.
    # This avoids seeing a rectangular billboard floating off the side.
    def point(i,h):
        a=(i+5)*pi/4
        return x+radius*cos(a),y+radius*sin(a),z+h
    for i in range(2):
        a,b=i*.5,(i+1)*.5
        kit.cur.uv[len(kit.cur.f)]=[(a,0),(b,0),(b,1),(a,1)]
        quad(point(i,0),point(i+1,0),point(i+1,.105),point(i,.105),
             'sign:arc_print_'+key)


def drinks(x,z,side,selection):
    # PET shoulders, caps, embossed tins and printed sleeves. Codes specify
    # shelf placement, not fictitious commercial products or pricing.
    u=x+side*.696
    variants={'w':('water','E2E9DD','467292'),'t':('tea','A7AC72','527647'),
              'c':('coffee','633D31',STEEL),'j':('juice','D5A34E','D1B76C')}
    for j,row in enumerate(selection):
        base=z+.921+j*.318
        for i,key in enumerate(row):
            a=u+.139*(i-3.5)
            label,tone,cap=variants[key]
            if key=='c':
                profile=((.038,0),(.044,.012),(.044,.151),(.04,.163))
            else:
                ht=.233 if key=='w' else .207
                profile=((.042,0),(.042,ht-.064),(.021,ht-.033),(.021,ht))
            turned(a,base,profile,tone,2,cap,3.574)
            wrap(a,3.574,base+.025,profile[1][0]+.0013,label)


def recycling(x,z,side):
    u=x+side*.696
    box((u,3.74,z+.506),(1.137,.51,1.012),'metal:A5B0B3')
    box((u,3.715,z+.092),(1.163,.528,.184),FRAME)
    box((u,3.751,z+.971),(1.19,.483,.144),STEEL)
    for dx in (-.278,.278):
        box((u+dx,3.475,z+.567),(.525,.029,.674),'metal:C7CECB')
        box((u+dx,3.463,z+.765),(.252,.044,.053),FRAME)
        a=(u+dx,3.704,z+1.043)
        tube(a,(a[0],a[1],a[2]+.016),.123,FRAME,16)
        tube(a,(a[0],a[1],a[2]+.018),.103,SEAL,16)


def vending(x,z,variant):
    pane(x,3.977,z+.43,7.02,2.32,'wall:9B8F80')
    inset(x+(-.599,.0,.641)[variant],z+3.126,'drink',2.973)
    for side in (-1,1):
        for i in range((8,6,4)[variant]):
            box((x+side*(3.278-i*.155),3.886,z+1.6),(.086,.172,2.274),OAK)
    if variant==0:
        cooler_case(x,z,-1,'metal:CCD5D3')
        cooler_case(x,z,1,'metal:803A38')
    elif variant==1:
        recycling(x,z,-1)
        cooler_case(x,z,1,'metal:395662')
    else:
        cooler_case(x,z,-1,'metal:C9CDC1')
        recycling(x,z,1)


def soffit(x, z, top):
    # Retain the tall clear volume on 2F. Track centreline matches each bay.
    h = z+top
    box((x, 2.41, h-.098), (7.194, 3.12, .11), SHELL)
    box((x, 2.19, h-.174), (7.188, .20, .041), FRAME)
    box((x, 3.393, h-.196), (6.96, .087, .075), WARM)
    for dx in (-2.4, 0, 2.4):
        p = x+dx
        tube((p, 2.19, h-.236), (p, 2.19, h-.186), .128, FRAME)
        disc(p, 2.19, h-.24, .095, WARM)


def suspended(x, z, top, negative, positive):
    # Viewed along +X, the Canyon opening (-Y) is on the right.
    for y in (.59,2.75):
        box((x,y,z+(top+3.14)/2),(.024,.024,top-3.14),FRAME)
        box((x,y,z+3.162),(.094,.112,.044),FRAME)
        # The inboard pair bear on the lower face of the soffit. 1F
        # suspension is fixed to the ceiling in arrivals.colonnade().
        inset=.153 if z>=F2 and y>1 else 0
        box((x,y,z+top-inset-.012),(.121,.144,.036),FRAME)
    lightbox((x,1.67,z+2.823),3.13,.642,(1,0),'arc_'+positive,
             'arc_'+negative,depth=.126,trim=.021)


def end(x, z, top, label):
    # A closed return, not a false door. Floor and perimeter rails are separate.
    side = -1 if x > 0 else 1
    box((x, 1.578, z+top/2), (.073, 4.804, top), 'wall:748B8A')
    trim_h = top - .018 if z==F3 else top
    for i in range(5):
        box((x+side*.059, -.766+i*1.175, z+trim_h/2), (.122, .056, trim_h), STEEL)
    for h in (.13, 2.43, top-.198):
        box((x+side*.069, 1.59, z+h), (.128, 4.76, .095), FRAME)
    box((x+side*.067, 1.59, z+2.355), (.119, 4.69, .033), WARM)
    # The coral pier ends at y=1.01. Fit the whole framed locator
    # between it and the adjoining return, which starts at y=3.67.
    centre=2.34
    box((x+side*.143,centre,z+1.665),(.084,2.36,.510),STEEL)
    box((x+side*.186,centre,z+1.665),(.006,2.33,.482),SEAL)
    sign((x+side*.190,centre,z+1.665),2.30,.453,(side,0),'arc_'+label)
    block(x-.2, -.8, x+.2, 4, z)


# Half-bay schedule, negative X is north. These are schematic fronts on
# the public side of the wall. No airside shops are brought into 3F.
# The unlisted central 2F bays belong to canyon_details.showcases().
F2_RUNS=(
    (-20,-10,'open'),  # food_north, including the clinic branch.
    (-10,-9,'oak'),(-9,-8,'tea'),(-8,-6,'frit'),(-6,-3,'open'),(-3,-2,'linen'),
    (4,20,'open'),
)
# Landside order from the 2025 map reproduced at
# https://fooddiversity.today/en/article_1412.html . The bays are fitted
# estimates. Keep one continuous ceiling and the original lift opening.
F3_RUNS=(
    (-20,-19,'mist'),(-19,-18,'service'),(-18,-16,'amenities'),
    (-16,-15,'cool'),(-15,-13,'amenities'),(-13,-12,'warm'),(-12,-11,'mist'),
    (-11,-7,'cool'),(-7,-6,'mist'),(-6,-3,'amenities'),
    (-3,2,'warm'),(2,4,'mist'),(4,14,'amenities'),(14,15,'cool'),
    (15,16,'service'),(16,17,'warm'),(17,20,'amenities'),
)
CASE_VARIANT={-19:10,6:11,-16:12,14:13,-12:14,13:15,-9:16,4:17,-5:18,11:19}
SHELVES=(
    ((-1,('wwwwttjj','tttjjjww','wwttwwww')),(1,('ccccwwtt','ccjjttww','wwttcccc'))),
    ((1,('wwwwtttt','tttwwwjj','wwjjccww')),),
    ((-1,('wwtttjjj','tttwwwcc','ccwwwwtt')),),
)


def build():
    origins={}
    assert len({min(c,c[::-1]) for c,*_ in CASES.values()})==len(CASES)

    def place(name,x,z,far,make,*args):
        # Reuse only a complete physical standard, not the contents of a
        # neighbouring window. All repeated instances share this geometry.
        key='arrc.'+name
        if key in origins:
            u,h=origins[key]
            duplicate(key,(x-u,0,z-h),far)
        else:
            origins[key]=x,z
            batch(key,far)
            make(x,z,*args)

    for z,floor,top,runs in ((F2,'2F',5.875,F2_RUNS),(F3,'3F',4.115,F3_RUNS)):
        schedule={i:key for first,stop,key in runs for i in range(first,stop)}
        expected={i for i in range(-20,20) if z==F3 or not -2<=i<=3}
        assert set(schedule)==expected and sum(b-a for a,b,_ in runs)==len(expected)
        for i,style in schedule.items():
            x=WIDTH*(i+.5)
            if z==F3:
                place('ceiling.3F',x,z,175,ceiling3,top)
                # Leave the running lift's landing bay and its two returns open.
                if i!=2:
                    place('upper.pane',x,z,138,screen3)
                front=3.67
                if style=='amenities':
                    continue
                if style=='service':
                    place(style,x,z,128,service3)
                else:
                    place('partition.'+style,x,z,134,partition,style)
                block(x-WIDTH/2,front,x+WIDTH/2,4,z)
                continue
            place('ceiling.'+floor,x,z,89,soffit,top)
            if style=='open':  # public stairs and domestic check-in
                continue
            front=3.67
            if style=='frit':
                joined=schedule.get(i-1)=='frit'
                place('frit.join' if joined else 'frit',x,z,135,screen,WIDTH,joined)
            elif style in ('stone','oak','linen'):
                place('wall.'+style,x,z,135,wall,style)
            else:
                front=3.61
                place('shell',x,z,135,shell)
                if style.startswith('drinks'):
                    variant=int(style[-1])
                    place(style,x,z,87,vending,variant)
                    for side,selection in SHELVES[variant]:
                        place(style+'.rack.'+str(side),x,z,31,drinks,side,selection)
                    block(x-1.394,3.405,x+1.394,4,z)
                elif style in PALETTES:
                    variant=CASE_VARIANT[i]
                    place(style+'.'+str(variant),x,z,84,display,style,variant)
                else:
                    raise ValueError(style)
            block(x-WIDTH/2,front,x+WIDTH/2,4,z)

        batch('arrc.ends.'+floor, 141)
        for side, name in ((-1, 'north_'), (1, 'south_')):
            end((WALL-.19)*side, z, top, name+floor)
        if z == F2:
            for a, b in ((-14.4, -10.35), (23.55, 28.8)):
                screen((a+b)/2, z, b-a)
                block(a, 3.67, b, 4, z)

        # Keep the edge of the blade out of the Travel Goods fascia's
        # front-on sightline. The neighbouring 2F bay is frosted glass.
        first_south=52.8 if z==F2 else 33.6
        if z==F3:
            # IMG_8018 shows the shared toilet/nursery/smoking panel just
            # before the northbound escalators. The lift is behind the viewer.
            place('amenities',-20.06,z,88,flag3,'lit_services','center',True)
        for x in (-128.8, -90, -46.8, first_south, 90, 128.8):
            route = 'rail' if z == F2 else 'center'
            if z==F3:
                if x==first_south:
                    # Approach from the lift to the first private room.
                    place('room.way',x,z,88,flag3,route,'lit_wait')
                elif x<0:
                    place('3F.north',x,z,88,flag3,'lit_north_3F',route)
                else:
                    place('3F.south',x+4.8 if x==90 else x,z,88,flag3,route,'lit_south_3F')
            elif x < 0:
                place(floor+'.north', x, z, 88, suspended, top, route, 'lit_north_'+floor)
            else:
                place(floor+'.south', x, z, 88, suspended, top, 'lit_south_'+floor, route)
    # The 3F information panel and matching pier liner are in amenities.
    batch('arrc.landings', 85)
    for x in DOORS[3:5]:
        suspended(x, F2, 5.875, 'arr_right', 'arr_left')
    flag3(LIFT_X,F3,'lift_left','lift_right')
    inset(LIFT_X+1.81,F3+1.744,'panel_wait_route',2.264,3.757,2.264*104/528)

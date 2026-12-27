"""Summer bridge lanterns, four pairs of printed cotton bolts.

Based on the two bridge views (img4p18, img4p20, img6p0 and tg015) and
the operator's canopy photograph, used to register the printed repeats.
https://prcdn.freetls.fastly.net/release_image/45236/382/45236-382-9f76e8860d865f312d0d58c91dcc99a0-1920x1080.jpg
No photo pixels enter the atlas. Timber, logo and light belong to the case.
"""
from math import cos, sin, pi, tau
from random import Random

import numpy as np
from PIL import Image, ImageDraw


# Work in square units on the cloth. At full size an exposed strip is about
# 6.9 times as tall as it is wide. Continue the dyes under the 9 px mullion.
W, H = 91.5, 632
S = 5
WHITE = '#F7F8FB'
ICE = '#DAEEFA'


def unit(angle):
    return complex(cos(angle), sin(angle))


def cubic(a, b, c, d, n=10):
    return [a*(1-t)**3 + b*3*(1-t)**2*t + c*3*(1-t)*t*t + d*t**3
            for t in (i/n for i in range(n+1))]


class Cloth:
    """Local complex coordinates make it easy to turn a stem or reflect a wing."""
    def __init__(self, ground, index):
        self.offset = 96-W if index%2 else 0.
        self.image = Image.new('RGB', (96*S, H*S), ground)
        self.draw = ImageDraw.Draw(self.image)
        self.rng = Random(61731+index)

    def xy(self, z):
        return round((z.real+self.offset)*S), round(z.imag*S)

    def line(self, points, colour, width=.7):
        self.draw.line([self.xy(p) for p in points], colour,
                       max(1, round(S*width)), joint='curve')

    def area(self, points, colour, edge=None, width=.65):
        self.draw.polygon([self.xy(p) for p in points], colour)
        if edge:
            self.line(points+[points[0]], edge, width)

    def bead(self, z, radius, dye):
        r = radius*(1+1j)
        self.draw.ellipse((self.xy(z-r), self.xy(z+r)), dye)

    def finish(self):
        # A fine uneven cotton thread. Subdued, achromatic variation keeps
        # the paper white neutral and avoids a hard periodic screen at a mip.
        small = self.image.resize((96,512), Image.Resampling.LANCZOS)
        tone = np.asarray(small, dtype=np.float32)
        rng = np.random.default_rng(self.rng.getrandbits(32))
        grain = (rng.normal(0,1.04,(512,1)) + rng.normal(0,1.21,(1,96))
                 + rng.normal(0,2.28,(512,96)))
        return Image.fromarray(np.clip(np.rint(tone+grain[...,None]), 0, 255).astype('uint8'))


def leaf(c, root, axis, width, dye, line, lobes=0):
    def side(t, hand):
        bulge = sin(pi*t)**.78
        if lobes:
            bulge *= .77+.23*cos(t*tau*lobes)
        return root + axis*(t+.085j*sin(pi*t)+hand*1j*width*bulge)
    pts = [side(i/24,1) for i in range(25)] + [side(i/24,-1) for i in range(23,0,-1)]
    c.area(pts,dye,line,.53)
    c.line([side(i/14,0) for i in range(13)],line,.61)
    if lobes:
        for k in range(1,lobes):
            for sign in (-1,1):
                c.line([side((k-.7)/lobes,0),side(k/lobes,sign)],line,.4)


def petal(c, z, axis, w, dye, edge, notch=0., weight=.6):
    # A folded petal, with a cleft at the tip of plum and cherry blossoms.
    a, b = z+axis*(.98-w*.33j), z+axis*(.98+w*.33j)
    p = cubic(z,z+axis*(.38-1.21j*w),z+axis*(.92-1.43j*w),a,6)
    if notch:
        p += [z+axis*(1-notch),b]
    else:
        p += cubic(a,a+axis*.062,b+axis*.062,b,4)[1:]
    p += cubic(b,z+axis*(.93+1.26j*w),z+axis*(.43+1.16j*w),z,6)[1:]
    c.area(p,dye,edge,weight)


def flower(c, z, r, count, colour, border, core, turn=0., notch=0., double=False):
    for k in range(count):
        v = unit(turn+tau*k/count)*r*c.rng.uniform(.92,1.03)
        petal(c,z,v,1.65/count,colour,border,notch,max(.41,r*.044))
        if r>9:
            c.line([z+v*.2,z+v*.66],border,.48)
    if double:
        for k in range(count):
            v = unit(turn+tau*(k+.5)/count)*r*.61
            petal(c,z,v,1.82/count,colour,border,.0,.56)
    c.bead(z,r*.175,core)
    if r>5:
        for k in range(7):
            tip = z+unit(turn+tau*k/7)*r*(.33 if k%2 else .29)
            c.line([z,tip],core,.44)
            c.bead(tip,max(.44,r*.047),core)
        c.bead(z,r*.072,border)


def ribbons(c, z, v, dye):
    # Fine, folded stream lines curve back through their own eddies.
    for k in range(5):
        a = z+v*1j*k*.038
        p = cubic(a,a+v*(.26-.21j),a+v*(.83+.17j),a+v*.43)
        p += cubic(p[-1],a+v*(.14-.18j),a+v*(.85-.27j),a+v*(1-.34j))[1:]
        c.line(p,dye,.8)


def spider(c,z,r,turn):
    # Long curling thread petals in three decreasing whorls. Their varied
    # lengths and curled tips are characteristic of the violet cloth.
    for ring,(n,scale,bend) in enumerate(((24,1.09,.55),(21,.69,-.41),(17,.45,.28))):
        for j in range(n):
            u = unit(turn+tau*(j+c.rng.uniform(-.14,.14))/n)
            v = u*r*scale*c.rng.uniform(.71,1.22)
            b = bend*c.rng.uniform(.43,1.22)
            tip = z+v*(.89+.36j*b)
            p = cubic(z+v*.11,z+v*(.2-.46j*b),z+v*(1.04-.38j*b),tip,14)
            p += cubic(tip,tip+v*(-.024+.21j*b),tip+v*(-.15+.15j*b),
                       tip+v*(-.092+.055j*b),6)[1:]
            dye = (WHITE,'#E6E9FB','#F3F3FD','#F1F6FD')[j%4]
            c.line(p,dye,2.53-ring*.39)
            c.line(p[:14],('#D4C5E1','#CCE3EC','#8ED2DB')[ring],.58)
            c.bead(p[-1],.94-ring*.16,dye)
    for i in range(42):
        a = turn+i*2.4
        p = z+unit(a)*r*.17*(i/42)**.59
        c.bead(p,.6+.036*r,c.rng.choice((WHITE,'#DCF1FE','#97DAE1','#F3F3F5')))


def violet(c):
    for y in (35,117,162,212,284,379,414,474,541,635):
        x=c.rng.randint(-36,21)
        ribbons(c,complex(x,y),complex(96,c.rng.randint(13,24)),'#C486DC')
        ribbons(c,complex(x+32,y-4),complex(79,21),'#B06FC9')
    for j,(x,y,r) in enumerate(((18,47,46),(102,149,38),(49,219,50),
                                (18,311,46),(102,413,38),(49,483,50),(18,575,46))):
        z = complex(x,y)
        a = (.68,2.81,3.88)[j%3]
        v = r*unit(a)
        c.line(cubic(z,z+.8*v,z+v*(.55+.71j),z+v*1.02),'#96CDC2',1.5)
        for t in (-1,1):
            p = z+v*(.46+.9j*t)
            leaf(c,z+v*.31,p-z-v*.31,.171,'#86BFBC',ICE,4)
        for k in range(3):
            leaf(c,z+v*.64,v*(.49+.073*k)*unit((k-1)*.88),.43,
                 ('#67BFC8','#8CC6BE','#72BECC')[k],ICE,4)
        spider(c,z,r,a+.46)


def iris(c):
    # White reserves in the silk-like brush strokes break up the two
    # diagonal bands of vermilion and the one band of deep iris blue.
    rng=c.rng
    for y in range(-22,H+34,19):
        ribbons(c,complex(-9,y),complex(132,21),WHITE)
    for x,y,turn in ((16,50,.14),(15,84,1.78),(72,115,1.2),(40,269,-.85),
                     (40,374,-.4),(39,414,2.81),(32,528,-.78),(76,566,2.45)):
        z=complex(x,y)
        v=unit(turn)*42
        c.line(cubic(z-v,z-v*.48,z-.83j*v,z+v*.56),'#D3BB60',1.)
        for k in range(3):
            leaf(c,z-.28j*v,v*(.83+(k-1)*.55j),.083,
                 ('#D7C967','#A7C9B9','#DABC67')[k],WHITE)
    for x,y,turn,w,kind in ((89,35,.61,21,0),(51,133,-.63,32,0),
                            (68,272,-.58,34,1),(67,604,.25,27,0)):
        z=complex(x,y)
        v=unit(turn)
        inks=(('#D83A29','#F28B4B','#E38631'),('#7363CB','#9191E0','#7564C2'))[kind]
        for j in range(77):
            d=rng.gauss(0,w*.69)
            p=z+v*complex(rng.uniform(-148,-41),d)
            axis=v*rng.uniform(76,207)
            bend=(d-w*.52)*.49j
            stroke=cubic(p,p+axis*.36-bend,p+axis*.58+bend,p+axis,19)
            dye=rng.choice((*inks,WHITE,WHITE,'#BCCEDB'))
            if j%4:
                c.line(stroke,dye,rng.uniform(.53,2.7))
            else:
                c.area(stroke+list(reversed([a+v*3.82j*sin(i*pi/19)
                                              for i,a in enumerate(stroke)])),dye)
                c.line(stroke,WHITE,.84)
        for j in range(13):
            p=z+v*complex(rng.uniform(-77,58),rng.uniform(-26,14))
            for angle in (-.85,.37,2.53):
                petal(c,p,unit(turn+angle)*rng.uniform(8,26),.178,
                      rng.choice((*inks,'#E3B949','#ACD5BD')),WHITE,.14,.91)
        for j in range(810):
            p=z+v*complex(rng.uniform(-130,105),rng.gauss(0,w*.86))
            c.bead(p,rng.uniform(.37,1.36),rng.choice((WHITE,WHITE,'#F4EDFA',inks[1])))
    # Broken white flecks form the edge of the masked dye, even in
    # the pale part near the base of the bolt.
    for k in range(2400):
        p=complex(rng.uniform(-5,98),rng.uniform(-4,H))
        t=1.4*unit(rng.uniform(-.78,.61))
        c.line([p-t,p+t],rng.choice((WHITE,WHITE,'#F5EFFD','#CBE5EC')),rng.uniform(.65,1.75))
    for x,y,a in ((86,99,-.22),(40,359,.2),(-4,395,-.71),(90,382,.68),(18,596,.25)):
        z=complex(x,y)
        v=unit(a)*16
        c.line(cubic(z,z+v*.54,z+v*(1.53-.91j),z+v*(2.12-.35j)),'#C68047',1.)
        c.bead(z+v*(2.12-.35j),2.44,'#D07448')
        for t in (-1,0,1):
            petal(c,z,v*unit(-1.31+t*.93),.19,'#D96533',WHITE,.08,1.)
            petal(c,z,v*unit(1.79+t*1.22)*.8,.29,'#EDAB4C',WHITE,.09,1.)
        c.bead(z,2.15,WHITE)


def waves(c,z,r,light,dark,count):
    for j in range(count):
        rr=r*(count-j)/count
        path=[z+rr*unit(pi+k*pi/24) for k in range(25)]
        c.area(path,light if j%2 else dark)


def hikita(c):
    # Kanoko lozenges have an undyed eye, a crisp four-cornered outline,
    # and a subtly irregular pitch. Groups of seigaiha waves cross the lattice.
    for i in range(-1,151):
        for j in range(-1,13):
            z=complex(j*8.68+(i%2)*4.34,i*4.34)
            dye=c.rng.choice(('#C0C69B','#D5DDA7','#B8D4C3','#A4BC8D'))
            for r,ink in ((4.08,dye),(2.68,WHITE),(1.63,dye),(.74,WHITE)):
                c.area([z+r*unit(t*pi/2) for t in range(4)],ink)
    for y in (-120,79,278,477):
        p=1j*y
        for row in range(3):
            for j in range(4):
                z=p+complex(-18+j*34+17*(row%2),17+row*10+j*6)
                waves(c,z,18,WHITE,'#9BA660' if not row else '#B2BC64',14)
        for x,v,a in ((57,32,-.7),(33,109,-.31),(89,149,2.53),(12,-15,.95)):
            for k in range(3):
                leaf(c,p+complex(x,v),unit(a+(k-1)*.61)*21,.19,'#9CAC56',WHITE)
        flower(c,p+complex(6,49),30,14,'#B4484D','#FCE6B9','#DDA849',.28,double=True)
        flower(c,p+complex(78,51),12,10,'#B6517F',WHITE,'#EEBD71',.2, double=True)
        flower(c,p+complex(37,77),16,10,'#9BCED8',WHITE,'#DD6861',.1)
        flower(c,p+complex(67,105),10,6,'#F8E9D2','#C9A643','#BA4E50',.4)
        flower(c,p+complex(22,96),11,6,'#BE414B',WHITE,'#ECB347',.5)
        flower(c,p+complex(96,163),21,17,'#C24648',WHITE,'#DFBA53',.46)
        flower(c,p+complex(54,194),25,10,'#C63872',WHITE,'#A53E48',.66)
        flower(c,p+complex(54,194),16.8,10,'#EC81A6','#F5B8D0',WHITE,1.0)
        flower(c,p+complex(54,194),9.,9,'#FBDCE4','#FBE9F3','#BA2065',1.1)
        for j in range(11):
            q=p+complex(6+j*8,81-3*sin(j*.8))
            flower(c,q,5.2,5,WHITE,'#D9CEA0','#D59644',j*.68)
            q=p+complex(3+j*8,127+12*sin(j*.48))
            flower(c,q,7.,5,'#D6EDF6','#FCFBFF','#DDBC6C',j*.68,.1)
        for j in range(3):
            waves(c,p+complex(52+j*23,164-7*j),12,WHITE,'#B6BE67',11)
        flower(c,p+complex(72,62),14,5,'#F5BDD1',WHITE,'#C65481',.27,.12)
        flower(c,p+complex(43,89),9.7,5,'#8ECACA',WHITE,'#B04D58',.67,.16)


def butterfly(c,p,v):
    # A pair of scalloped fans, alternating the pale and printed lobes.
    for s in (-1,1):
        def at(x,y):
            return p+v*complex(s*x,y)
        for points,dye in (
                (((.03,.03),(.5,-.25),(1.05,-.1),(.9,.25),
                  (1.01,.55),(.68,.65),(.5,.6),(.18,.81),(.06,.47),(.03,.03)),ICE),
                (((.04,-.04),(.02,-.55),(.38,-.99),(.7,-.8),
                  (1.09,-.88),(1.03,-.44),(.91,-.29),
                  (.86,-.07),(.38,-.22),(.04,-.04)),'#DFEAF9')):
            q=[at(x,y) for x,y in points]
            path=[t for i in (0,3,6) for t in cubic(*q[i:i+4])]
            c.area(path,dye,WHITE,.91)
        for x,y in ((.77,-.68),(.84,-.47),(.77,-.34),(.68,.24),(.42,.52)):
            c.line(cubic(p,at(.17,.08),at(x*.6,y*.62),at(x,y)),WHITE,.77)
        c.line(cubic(at(.02,-.24),at(.07,-.5),at(.37,-.66),at(.25,-.53)),WHITE,.84)
    c.line([p-v*.24j,p+v*.37j],WHITE,1.96)
    c.bead(p-v*.22j,1.64,WHITE)


def coral(c):
    for y in range(-17,H+20,31):
        for x in (3,32,61,90):
            z=complex(x+y%11,y+5*sin(x))
            flower(c,z,11.2,5,'#EF94A8','#F9BBC8','#FADDE7',x*.21,.17)
            petal(c,z+12+4j,unit(y*.31)*6,.39,WHITE,'#FFE8EB',.15)
    for y in (-243,-2,239,480):
        for x,h,t,r in ((38,5,.32,24),(-2,64,.6,35),(107,59,.38,31),
                        (49,112,1.94,31),(38,178,1.26,31),(-3,217,.66,23),(101,220,-.67,26)):
            butterfly(c,complex(x,h+y),r*unit(t))
        for j in range(54):
            z=complex(c.rng.uniform(0,92),y+c.rng.uniform(0,244))
            c.bead(z,c.rng.uniform(.61,1.2),WHITE)


def scatter(c):
    # White plum sprays repeat slightly less than five times down the cloth.
    for y in range(-116,H+4,116):
        z=y*1j
        p=cubic(z-12+74j,z+46+52j,z+30+129j,z+114+110j,22)
        c.line(p,'#7C96DA',1.2)
        for j in range(2,22,3):
            v=18*unit(c.rng.uniform(.51,2.31))*(-1)**j
            leaf(c,p[j],v,.33,'#5577C1','#89ABDE')
        for x,h,r in ((12,22,13),(25,1,5),(39,46,14),(86,57,18),
                      (71,73,9),(11,103,8),(32,85,5),(69,16,7)):
            q=z+complex(x,h)
            flower(c,q,r,5,'#ABC8EA','#DAEDFF','#DBC0B8',x*.3,.04)
            petal(c,q+complex(2,-r*.96),unit(x*.73)*6.5,.49,ICE,'#B9D9F9')
        for x,h,r in ((16,71,16),(25,68,12),(49,91,16),(57,112,18),
                      (38,109,10),(83,35,14),(70,67,10),(76,7,8)):
            q=z+complex(x,h)+c.rng.uniform(-1.45,1.45)*unit(h)
            colour=c.rng.choice(('#BCDDF6','#DEEEFE','#B5DAF6'))
            flower(c,q,r,5,colour,WHITE,'#9485B9',r*.38,.042)
            flower(c,q,r*.6,6,WHITE,'#C1D9FA','#C484A8',h*.75,.02)
            for j in range(3):
                d=unit(h+j*.31)*r
                petal(c,q+d*1.13,d*.43,.34,'#BAD4F5','#D0E4FB',.13)


def bouquet(c):
    # One repeat on this bolt spans the two scarlet rosettes. A winding
    # sprig of olive leaves connects the larger warm-white blossoms.
    for y in (-377,4,385):
        def at(x,v):
            return complex(x,v+y)
        vine=[at(44+27*sin(.042*k-.7),k) for k in range(0,381,5)]
        c.line(vine,'#917435',1.43)
        for j in range(2,len(vine),4):
            z=vine[j]
            for d in (-1,1):
                v=unit(.79*sin(j*.31))*d*c.rng.uniform(21,36)
                path=cubic(z,z+v*.34+6j,z+.82*v+11j,z+v)
                c.line(path,'#AB893C',.95)
                for k in range(3):
                    leaf(c,path[3*k+3],v*(.55+.61j*(-1)**k),.195,
                         ('#A3A258','#B9C577','#91A15C')[k],WHITE)
                if j%3:
                    flower(c,z+v,6.9,7,'#E8C55E',WHITE,'#AB632D',1.2*j)
        for x,v in ((36,21),(75,132),(38,145),(48,246),(6,275),(80,365)):
            z=at(x,v)
            for j in range(6):
                q=z+unit(j*2.4)*(2+j*2.35)
                flower(c,q,6.1,5,WHITE,'#EBCEA8','#DF9952',j*.19)
        for x,v,r in ((8,35,14),(52,116,11),(66,255,19),(34,363,13),
                      (21,96,9),(82,152,17),(-4,245,14),(13,143,11)):
            z=at(x,v)
            flower(c,z,r,12,'#EAB955','#FBF7D8','#B78B36',.8,double=True)
            for k in range(12):
                c.bead(z+unit(k*tau/12)*r*.58,r*.071,WHITE)
        for x,v,r,dye in ((69,84,17,'#CE2650'),(24,63,9,'#C32338'),
                          (26,86,6,'#C23052'),(91,154,12,'#F0633C'),
                          (72,227,10,'#B63243'),(93,314,23,'#C52852')):
            z=at(x,v)
            flower(c,z,r,5,dye,WHITE,'#F6C661',.28,.084)
            flower(c,z,r*.51,5,'#E35664',dye,WHITE,.3)
        for x,v,r in ((64,37,33),(-3,126,29),(82,205,21),(27,313,35)):
            z=at(x,v)
            rim='#BD6636' if x!=82 else '#A9BE8B'
            flower(c,z,r,13,'#F6F2ED',rim,'#DB8650',.31)
            flower(c,z,r*.74,10,'#FFF6E3','#EDBB83','#DB8650',.59)
            flower(c,z,r*.55,8,'#CB442D' if x!=82 else '#C0D5BF','#FCDEAD','#FEE78A',.49)
            flower(c,z,r*.42,8,'#FFEBB4','#EED27A','#E67826',.49)
        z=at(33,197)
        for j,(count,r,dye) in enumerate(((14,32,'#BF1238'),(13,27,'#DE2553'),
                                         (12,21,'#EA4C70'),(11,14,'#F89EAE'))):
            for k in range(count):
                d=unit(tau*(k+.47*j)/count)*r*c.rng.uniform(.95,1.07)
                petal(c,z,d,2.22/count,dye,WHITE,0.,1.16)
                c.line([z+d*.33,z+d*.81],'#FCAEBC',.78)
        flower(c,z,10,11,'#F7B5BE',WHITE,'#F9FCF8',.55)


def folded(c,z,d,dye,shade,edge):
    # Ruffled outer petals are oblique shells, with a different fan of
    # curved veins on each fold and a finely scalloped edge.
    left=z+d*(.9-.48j)
    right=z+d*(.98+.51j)
    contour=cubic(z,z+d*(.19-.24j),z+d*(.59-.76j),left,12)
    contour+=cubic(left,z+d*(1.21-.4j),z+d*(.94-.17j),z+d*(1.04-.12j),7)
    contour+=cubic(contour[-1],z+d*(1.25-.02j),z+d*(1.13+.14j),z+d*(1.15+.22j),7)
    contour+=cubic(contour[-1],z+d*(1.17+.4j),z+d*(1.05+.39j),right,7)
    contour+=cubic(right,z+d*(.78+.85j),z+d*(.15+.13j),z,12)
    c.area(contour,dye,edge,1.34)
    for j in range(5):
        v=d*complex(.975+.08*sin(pi*j/4),.18*(j-2))
        c.line(cubic(z,z+d*(.29-.09j),z+v*.74,z+v),shade,1.06-.08*j)
        petal(c,z,v*.58,.117,shade,dye,.02,.46)


def indigo(c):
    # Golden autumn foliage and small white sprays show through the larger
    # indigo crests and the pale overlapping peonies.
    for x,y,r in ((28,153,18),(62,185,12),(67,352,17),(18,442,10),(23,548,18)):
        z=complex(x,y)
        for j in range(5):
            leaf(c,z,unit(j*1.36)*r*1.94,.34,'#3353AD','#CDDFEA',3)
        flower(c,z,r,5,'#4C6ABC','#BDD6F7','#E4B066',.54)
        c.bead(z,r*.61,'#E7AB54')
        flower(c,z,r*.44,12,'#FFD16C','#FFCE82','#FCE6AA',.4)
    for i in range(4):
        z=complex(39,i*192)
        vine=cubic(z-62+31j,z+114-13j,z-47+131j,z+58+159j,48)
        c.line(vine,'#F1DDB8',1.54)
        for x,h,t in ((82,14,2.37),(50,38,-.61),(19,166,-.5),(14,123,.6)):
            p=z+complex(x-39,h)
            for side in (-1,1):
                direction=unit(t+side*.63)
                leaf(c,p,direction*29,.32,'#3152A6','#9FBDE6',3)
            flower(c,p,16.3,5,'#4262B7','#A9CCF6','#F4DBA7',.25,.071)
        for k in range(2,47,4):
            root=vine[k]
            v=unit(k*.71)*27
            leaf(c,root,v,.29,'#BCCCDE' if k%3 else '#D8A447',WHITE,3)
            size=c.rng.uniform(10,18)
            flower(c,root+v*.73,size,5,'#3C62BE','#98BCEA','#EDBC5E',k,.034)
            c.bead(root+v*.73,size*.52,'#EAB356' if k%3 else ICE)
            c.bead(root+v*.73,size*.28,'#F8CB80' if k%3 else WHITE)
    for x,y in ((12,7),(76,70),(87,132),(60,311),(67,423),(33,454),(9,516),(17,585)):
        p=complex(x,y)
        for j in range(9):
            q=p+unit(j*2.4)*(5+j*3)
            flower(c,q,c.rng.uniform(5.9,10.5),5,WHITE,'#C2D9F2','#F2B085',j*.7,.13)
    # (x, y, petal length, base angle, ground, second dye, edge)
    for x,y,r,t,dye,shade,edge in (
            (19,112,34,.23,'#E4EEFC','#BECEE6',WHITE),
            (79,244,43,.19,'#F4CBD9','#E89EBB',WHITE),
            (16,311,39,1.25,'#F5B79D','#E9886F',WHITE),
            (8,385,36,-.11,'#3455B6','#5B83D4','#C8E1F6'),
            (-10,487,24,.31,'#F7CCBA','#F1A880',WHITE),
            (82,595,42,.89,'#E8F2FF','#BADEED',WHITE)):
        z=complex(x,y)
        for j in range(7):
            v=unit(t+j*tau/7)*r*c.rng.uniform(.9,1.11)
            folded(c,z,v,dye,shade,edge)
        for j in range(5):
            folded(c,z,unit(t-.22+j*tau/5)*r*.55,dye,shade,edge)
        flower(c,z,r*.28,13,dye,edge,'#D89B57',.32)
        for j in range(10):
            c.bead(z+unit(j*2.4)*r*(.08+j*.011),1.09,WHITE)


def cherry(c):
    # Dense staggered clusters of pale and coral sakura on a dark bolt.
    # The petals overlap, leaving small angular islands of undyed navy.
    for i in range(29):
        for j in range(6):
            p=complex(j*20.5-8.5*(i%2),i*22.6)
            z=p+complex(c.rng.uniform(-5,5),c.rng.uniform(-6,6))
            w=unit(c.rng.uniform(-pi,pi))*17
            leaf(c,z,w,.21,c.rng.choice(('#B59273','#ABAC89','#C46C52')),'#CE9867')
            dye=c.rng.choice(('#E4A397','#F2B1A5','#F3A49C','#F4C6B7','#DF9DB7'))
            flower(c,z,c.rng.uniform(10.5,15),5,dye,'#F5C4B3','#BA4243',i*.6+j*1.8,.16)
            if (i+j)%5:
                flower(c,z+w*1j*.76,c.rng.uniform(8.6,14.4),5,WHITE,'#F4E4ED','#DB879D',i+j*.6,.18)
    for x,y in ((31,34),(69,135),(38,201),(60,255),(50,326),(38,410),(53,482),(27,529),(60,612)):
        z=complex(x,y)
        for j in range(4):
            q=z+unit(1.62*j+y*.04)*(j*10)
            flower(c,q,21-j*3,5,'#DFECF8',WHITE,'#E774AB',x+j,.21)
            flower(c,q,10-j*1.4,7,'#FFBAD1','#FDE7F6','#DF81A8',y+j,.1)


def panels():
    """Four standard atlas keys, each with two separately woven 96 px halves."""
    fabrics=(('#8C32AB',violet), ('#E1E4F5',iris),
             ('#F7F7F1',hikita), ('#EA8E9D',coral),
             ('#435AB8',scatter), ('#F8E8C2',bouquet),
             ('#354FA7',indigo), ('#2D303B',cherry))
    art={}
    for i,(dye,motif) in enumerate(fabrics):
        if i%2==0:
            pair=Image.new('RGB',(192,512))
            art['st_garden'+str(i//2)]=pair
        cloth=Cloth(dye,i)
        motif(cloth)
        pair.paste(cloth.finish(),(96*(i%2),0))
    return art

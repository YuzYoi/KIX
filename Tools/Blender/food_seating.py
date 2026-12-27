"""Public dining fit-out for Tasty Street.

https://kamukura.co.jp/shop/5022/ (empty room looking back to San Marco),
https://www.favy.jp/topics/34734 (tables, staggered floor, service posts),
https://kaigai-note.com/kansai-airport-terminal1-map/ (August 2026).
The five upholstery tones, varied ash backs, black pedestal bases, slatted
privacy wings and the blue/green/red grouping are visual fits. Neither
chair positions nor a published room capacity are treated as a survey.
"""
from math import ceil, sin, cos
import kit
from food_fit import (F2, INK, IRON, STEEL, BRONZE, OAK, EDGE, MAPLE,
                      CREAM, MILK, FRONT, batch, bar, rect,
                      stop, post, rail, graphic, repeat, surface, Front)
from food_shell import LOWER, HIGH

WOOD = 'BA8A58'
GRAIN = 'D5A875'
KEY = '8D603C'
TABLE = 'DFBE8D'
METAL = 'metal:333033'
SEATS = ('6B7852','415873','954745','8F755F','A49B76')
TYPES = ('curve','upright','cushion','curve','wing')


def _arc_back(s,low,high,mat,segments=5):
    # Two-sided bent plywood. Radius is inferred from the ends wrapping
    # the two rear legs, as seen in the shop's picture of the empty room.
    def point(i,r,h):
        theta=(i/segments-.5)*1.03
        return (r*sin(theta),s*(.219-r*cos(theta)-.08*(h-low)),F2+h)
    for j in range(segments):
        a,b=(j,j+1) if s>0 else (j+1,j)
        p,q,r,t=(point(a,.445,low),point(b,.445,low),
                 point(b,.445,high),point(a,.445,high))
        u,v,w,x=(point(a,.422,low),point(b,.422,low),
                 point(b,.422,high),point(a,.422,high))
        kit.quad(p,q,r,t,mat)
        kit.quad(v,u,x,w,mat)
        kit.quad(t,r,w,x,GRAIN)
        kit.quad(u,v,q,p,KEY)
        if j==(0 if s>0 else segments-1):
            kit.quad(p,t,x,u,mat)
        if j==(segments-1 if s>0 else 0):
            kit.quad(q,v,w,r,mat)


def _chair(s,index,tall):
    """A family of timber side chairs. s is the direction of the knees."""
    h=.678 if tall else .422
    mat=SEATS[index]
    style=TYPES[index]
    for t in (-1,1):
        for k in (-1,1):
            rail((k*.204,t*.201,.011),(k*.174,t*.163,h-.006),.031,.033,WOOD)
            bar(k*.204,t*.201,0,.032,.034,.018,METAL)
    bar(0,0,h-.021,.414,.388,.037,WOOD)
    bar(0,.002*s,h+.016,.416,.397,.039,mat)
    upper=h+(.312 if tall else .385)
    for k in (-1,1):
        rail((k*.178,-s*.165,h+.007),(k*.184,-s*.193,upper-.033),.028,.03,WOOD)
    if tall:
        for t in (-1,1):
            bar(t*.196,0,.225,.024,.374,.027,WOOD)
        bar(0,s*.184,.223,.397,.028,.032,STEEL)
    if style in ('curve','wing'):
        _arc_back(s,upper-.13,upper,GRAIN)
        if style=='wing':
            for k in (-1,1):
                rail((k*.187,-s*.172,upper-.056),
                     (k*.208,s*.006,upper-.121),.026,.038,GRAIN)
                bar(k*.208,s*.011,h+.022,.026,.031,upper-h-.13,GRAIN)
    elif style=='cushion':
        bar(0,-.191*s,h+.125,.399,.035,upper-h-.127,WOOD)
        bar(0,-.177*s,h+.145,.363,.045,upper-h-.162,mat)
    else:
        bar(0,-s*.195,upper-.054,.402,.032,.054,GRAIN)
        for i in (-2,-1,0,1,2):
            bar(i*.055,-s*.185,h+.048,.021,.018,upper-h-.102,WOOD)


def _pedestal(length):
    for u in ((0,) if length<1 else (-.328,.328)):
        bar(u,0,0,.401,.454,.022,METAL)
        bar(u,0,.022,.097,.097,.655,INK)
        bar(u,0,.677,.338,.316,.022,METAL)
    bar(0,0,.699,length,.71,.035,TABLE)
    for s in (-1,1):
        bar(0,s*.357,.701,length,.004,.029,GRAIN)


def _label():
    # Small laminated housekeeping card lying on the table surface.
    k=kit.cur
    k.uv[len(k.f)]=[(0,0),(1,0),(1,1),(0,1)]
    surface(-.103,-.057,.103,.057,.7355,'sign:food_film_table')


class Dining:
    def __init__(self):
        self.chairs={}
        self.tables={.702:[],1.276:[]}
        self.tags=[]

    def seat(self,x,y,s,idx,tall=False):
        self.chairs.setdefault((s,idx,tall),[]).append((x,y))

    def place(self,x,y,n,phase):
        length=.702 if n==2 else 1.276
        self.tables[length].append((x,y))
        # A stop for the top, then one per seat; gaps between separate
        # tables remain accessible. The tucked seats are not decor-only.
        stop(x-length/2,y-.36,x+length/2,y+.36)
        if phase%3!=1:
            self.tags.append((x+length*.207,y-.225))
        for s in (-1,1):
            for i,u in enumerate(((0,) if n==2 else (-.312,.312))):
                v=.523+(.03 if (phase+i+s)%4==1 else 0)
                idx=(phase*3+i*2+s)%len(SEATS)
                self.seat(x+u,y-s*v,s,idx)
                stop(x+u-.226,y-s*v-.244,x+u+.226,y-s*v+.244)

    def high(self,x,y,count):
        w=count*.828
        bar(x,y,.969,w,.49,.046,TABLE)
        bar(x,y-.246,.964,w-.014,.014,.025,EDGE)
        for i in range(0,count,2):
            u=x-w/2+(.82 if i<count-1 else .41)+.828*i
            bar(u,y,0,.304,.316,.024,METAL)
            post(u,y,.024,.914,.04,METAL)
            bar(u,y,.938,.284,.297,.031,BRONZE)
        stop(x-w/2,y-.255,x+w/2,y+.246)
        for i in range(count):
            u=x-w/2+.414+.828*i
            self.seat(u,y-.537,1,(3*i+1)%5,True)
            stop(u-.226,y-.781,u+.226,y-.293)

    def emit(self):
        for (s,i,tall),places in self.chairs.items():
            key='chairs.%s.%s.%d'%('bar' if tall else 'seat','a' if s>0 else 'b',i)
            repeat(key,places,lambda:_chair(s,i,tall),46)
        for n,places in self.tables.items():
            repeat('tables.%d'%round(n*100),places,lambda:_pedestal(n),51)
        repeat('tables.cards',self.tags,_label,10)


def _wing(l,r,y,front):
    # Low fences between queues and seated areas, with lacquered black
    # open rails above the oak dado, in front of the shop counters.
    rect(l,y-.056,r,y+.056,0,.088,METAL)
    rect(l,y-.058,r,y+.058,.088,.823,MAPLE)
    rect(l-.006,y-.071,r+.006,y+.071,.911,.041,GRAIN)
    rect(l,y-.028,r,y+.028,1.152,.029,INK)
    n=ceil((r-l)/.085)
    for i in range(n):
        bar(l+(i+.5)*(r-l)/n,y,.952,.019,.022,.2,INK)
    stop(l-.007,y-.071,r+.007,y+.071)
    for x in (l+.061,r-.061):
        bar(x,y+.065*front,.089,.032,.014,.82,GRAIN)


def _screens():
    batch('screens.ash',52)
    for x in (51.22,65.11,73.15):
        for y in (20.947,23.342):
            bar(x,y,0,.057,.066,LOWER,WOOD,caps=(False,False))
        for z in (.111,1.788,2.945):
            bar(x,22.147,z,.048,2.349,.045,WOOD)
        for i in range(22):
            y=21.03+.106*i
            bar(x,y,.157,.027,.022,1.631,'C69C6C')
            bar(x,y,1.833,.027,.022,1.112,'CB9E6C')
        stop(x-.032,20.91,x+.032,23.379)
    for a,b in ((49.21,56.53),(59.05,65.51),(67.82,73.05),(75.64,77.068)):
        _wing(a,b,32.68,-1)


def _stations():
    """Square structural pier, separate tray bins and shell basins."""
    for i,x in enumerate((51.98,72.12)):
        s=-1 if i==0 else 1
        y=29.30
        batch('wash.%d'%i,57)
        bar(x,y,0,1.746,1.73,HIGH,'wall:B78758',caps=(False,False))
        for n in (-1,1):
            bar(x,y+.87*n,1.237,1.738,.032,2.126,OAK)
            bar(x+.88*n,y,1.237,.034,1.708,2.126,OAK)
            for z in (1.434,2.876,3.328):
                bar(x,y+.89*n,z,1.742,.016,.019,GRAIN)
                bar(x+.904*n,y,z,.018,1.736,.019,GRAIN)
            bar(x,y+.89*n,1.459,.017,.017,1.395,GRAIN)
            bar(x+.903*n,y,1.46,.017,.017,1.397,GRAIN)
        bar(x,y,0,1.836,1.812,.113,IRON)
        bar(x,y,.113,1.84,1.834,1.088,'362E2B')
        bar(x,y,1.201,1.877,1.856,.041,GRAIN)
        bar(x,y,1.244,1.803,1.792,.015,'light:FFDEAC')
        stop(x-.942,y-.932,x+.942,y+.932)
        # Opposite sides carry the wash icon and tray instructions.
        for u,v,n in ((x,y-.904,FRONT),(x+.917*s,y,(s,0))):
            graphic(u,v,2.058,.659,1.09,n,'panel_water')
        # Sorting bin with two rectangular hatches, two round apertures
        # and a sloped notice, visible on approach from both doors.
        for side in (-1,1):
            fy=y+side*1.191
            bar(x,fy,0,1.833,.573,.101,IRON)
            bar(x,fy,.101,1.848,.575,.884,'282529')
            h=Front(x,fy+side*.288,(0,side))
            for k in range(4):
                u=-.678+.452*k
                h.bar(u,.006,.109,.445,.017,.62,INK)
                if k<2:
                    h.bar(u,.021,.851,.325,.033,.187,BRONZE)
                    h.bar(u,.044,.875,.275,.013,.142,'0B0B0D',caps=(False,False))
                else:
                    p=h.pos(u,.018)
                    q=h.pos(u,.046)
                    kit.tube((*p,F2+.932),(*q,F2+.932),.093,STEEL,14)
                    kit.tube((*q,F2+.932),(*h.pos(u,.051),F2+.932),.074,'131113',14)
            h.face(0,.02,.733,1.793,.154,'panel_sort')
            rail((x,fy+side*.291,1.003),(x,fy-side*.28,1.33),1.859,.035,GRAIN)
            h.bar(0,.008,1.008,1.857,.046,.029,BRONZE)
            kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
            kit.quad(*[(*h.pos(u,v),F2+z) for u,v,z in (
                (-.896,-.04,1.049),(.896,-.04,1.049),(.896,-.517,1.322),
                (-.896,-.517,1.322))],'sign:food_panel_trays')
            # End triangles close the sloped steel return.
            for t in (-.92,.92):
                p=(*h.pos(t,-.563),F2+.985)
                q=(*h.pos(t,-.563),F2+1.322)
                r=(*h.pos(t,.002),F2+.985)
                kit.tri(p,q,r,'302929')
            stop(x-.936,fy-.35,x+.936,fy+.35)
        # Double solid-surface basin on the end face. One gooseneck tap
        # per bowl, spout and tail seated against the counter.
        w=Front(x+s*1.2,y,(s,0))
        w.bar(0,0,0,1.718,.607,.746,INK)
        w.bar(0,.016,.746,1.748,.642,.102,CREAM)
        w.bar(0,-.255,.848,1.745,.048,.258,MILK)
        for u in (-.423,.423):
            w.bar(u,.062,.848,.614,.362,.009,'CCCECA')
            w.bar(u,.062,.857,.522,.291,.006,'AFB9B5')
            w.post(u,.076,.863,.007,.037,STEEL,10)
            p=(*w.pos(u,-.166),F2+1.035)
            q=(*w.pos(u,.034),F2+1.035)
            w.post(u,-.166,.848,.187,.019,STEEL)
            kit.tube(p,q,.019,STEEL,8)
            w.post(u,.034,.99,.045,.017,STEEL)
        w.stop(0,.014,1.754,.658)


def build():
    seats=Dining()
    batch('seating.bar',64)
    seats.high(40.488,29.265,14)
    _screens()
    _stations()
    # Along the lower wall and within the two timber screens.
    for j,x in enumerate((45.8,47.72,49.55,52.50,54.36,55.948,61.32,63.32,
                           66.43,68.26,70.13,72.12,74.13,75.74)):
        seats.place(x,21.94,2 if j in (5,13) else 4,j)
    for j,x in enumerate((41.64,43.69,45.68)):
        seats.place(x,26.981,2,j+1)
    # Passages remain open down the centre of each dark strip.
    for j,x in enumerate((49.79,54.23,55.83,59.84,61.62,63.22,64.92,
                           68.48,70.15,76.26,77.87,81.12)):
        seats.place(x,27.28,4 if j not in (0,6,8,11) else 2,j*3)
    for j,x in enumerate((49.83,54.31,55.95,59.89,61.61,63.28,64.95,
                           68.58,70.24,76.37)):
        if j not in (0,8):
            seats.place(x,29.52,2 if j%3==1 else 4,4-j)
    for j,x in enumerate((49.88,54.28,56.19,59.80,61.36,63.30,65.11,
                           68.44,70.33,76.41)):
        seats.place(x,31.76,2 if j%3==0 else 4,j+2)
    # Overlooking the exit at the south end, directly in front of Genki.
    for j,x in enumerate((83.62,85.14,86.66)):
        seats.place(x,19.31,4,j)
        seats.place(x,21.53,2 if j==0 else 4,3-j)
    seats.emit()

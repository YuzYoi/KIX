"""3F doors, their adjacent closed CIQ screens, and freestanding guides.

North: ribbed charcoal wall, staggered brass trims and glass pocket doors,
fire hose, service exit and black board, plus apron-side LCD and guard.
https://ci159.com/kansai-airport-202605/
https://blog.ruikorea.com/kixlounge/
https://averylives.com/kansai-airport-north-lounge-jcb-review/
South: April lettering, timber facing, illuminated portal and Dragonpass
poster on the silver floor stand next to the printed three-panel board.
https://b0y0.com/blog/articles/76
https://nicklee.tw/3238/kix-airside-lounge/  (earlier opening, different name)

These are photo fits. The glass doors are held open for the visitor as in
the older south photograph. The screened-off service doors are shut on
both sides. The room-facing side and covered sections are interpolated.
"""
from math import ceil
import kit
from kit import batch, box, beam, tube, sign, quad, block
from card_fit import (F3, LAND, NORTH, SOUTH, SIDES, CEILING, SILL, WHITE,
                      CHROME, SATIN, STEEL, GLASS, DARK, LAMP, panel, stop)
from card_lifts import extinguisher
from card_letters import title

BRASS='metal:B8A173'
GOLD='metal:B7A177'
WARM='light:FFE3A7'
WENGE='wall:403832'
SLATE='metal:38373A'
JOINT='292826'
EDGE=2.607
POCKET=.878


class Front:
    """Line of the entrance, with depth positive out into the waiting area."""
    def __init__(self,s):
        self.side=s
        self.n=-s.direction
        self.a,self.b=s.gate
        self.lo=self.a-POCKET
        self.hi=self.b+POCKET

    def p(self,y,z,depth=0):
        return self.side.door+self.n*depth,LAND+y,F3+z

    def span(self,a,b,z,t,m,d0=0,d1=.022):
        assert d0<d1 and b>a and t>z,(a,b,z,t,m,d0,d1)
        box(self.p((a+b)/2,(z+t)/2,(d0+d1)/2),
            (d1-d0,b-a,t-z),m,caps=(z>0,True))

    def art(self,y,z,w,h,depth,key):
        sign(self.p(y,z,depth),w,h,(self.n,0),'card_'+key)

    def block(self,a,b,d=.116):
        x,y,z=self.p(a,0,-.102)
        u,v,_=self.p(b,0,d)
        stop(x,y,u,v,z)

    def wall(self,a,b):
        """Shallow parapet over two courses. Follow the splayed window head."""
        m='wall:777471' if self.side is NORTH else WENGE
        self.span(a,min(b,8.55),0,CEILING,m,-.095,.002)
        if a<8.04:
            self.span(a,min(8.04,b),CEILING,EDGE,m,.002,.045)
            self.span(a,min(8.04,b),EDGE,EDGE+.015,CHROME,-.003,.053)
        a,b0=max(a,8.55),b
        if b0<=a:
            return
        h=CEILING-(CEILING-SILL)*(b0-8.55)/1.05
        for u in (-.095,.002):
            quad(self.p(a,0,u),self.p(b0,0,u),self.p(b0,h,u),
                 self.p(a,CEILING,u),m)

    def doors(self):
        """Two leaves stacked just inside the fixed side panels."""
        a,b=self.a,self.b
        self.block(0,a+.028)
        self.block(b-.028,9.60)
        self.wall(.093,self.lo)
        self.wall(self.hi,9.50)
        m='wall:777471' if self.side is NORTH else WENGE
        for y,n in ((a,-1),(b,1)):
            u,v=sorted((y,y+n*POCKET))
            self.span(u,v,0,.092,DARK,-.092,.017)
            self.span(u,v,2.021,2.079,DARK,-.092,.017)
            for i in (u+.024,v-.024):
                self.span(i-.024,i+.024,.092,2.021,SLATE,-.091,.018)
                self.span(i-.007,i+.007,.100,2.010,'metal:5F5E60',.018,.024)
            # A pair of fixed sidelights and recessed sliding leaves. Only
            # the outer frame is opaque so the desk is visible from outside.
            for d in (-.066,-.004):
                quad(self.p(u+.045,.091,d),self.p(v-.045,.091,d),
                     self.p(v-.045,2.024,d),self.p(u+.045,2.024,d),GLASS)
            c=y-n*.011
            self.span(c-.012,c+.012,.008,2.079,JOINT,-.099,-.058)
            self.span(c-.005,c+.005,.008,2.079,CHROME,-.058,-.053)
            for k in (.094,1.971):
                self.span(u+.052,v-.052,k,k+.011,SLATE,-.089,-.060)
            self.span(u+.090,v-.090,1.017,1.023,'CBC6BA',.000,.004)
        a,b=self.lo,self.hi
        self.span(a,b,2.079,2.234,SLATE,-.098,.029)
        self.span(a,b,2.234,CEILING,m,-.098,.003)
        self.span(a,b,CEILING,EDGE,m,.003,.045)
        self.span(a,b,EDGE,EDGE+.015,CHROME,-.003,.053)
        self.span(a,b,2.074,2.083,JOINT,-.088,.032)
        m=(a+b)/2
        self.span(m-.098,m+.098,2.136,2.177,JOINT,.029,.077)
        self.span(m-.082,m+.082,2.143,2.160,'19181D',.077,.081)
        self.span(m+.064,m+.073,2.144,2.151,'light:8BCBA0',.081,.085)
        # Two recessed threshold runners above the exact common walk plane.
        self.span(self.a,self.b,0,.004,'metal:8F8981',-.093,.036)
        for d in (-.057,-.011):
            self.span(self.a,self.b,.004,.005,SLATE,d,d+.005)


def _north(f):
    """Horizontal grey courses, *separate* metal rub rails and white letters."""
    a,b=f.lo,f.hi
    for u,v in ((.093,a),(b,9.50)):
        f.span(u,v,0,.186,BRASS,.003,.026)
        # The ribbed plaster catches the grazing lobby light. Broad courses
        # vary by a few RGB levels. These dark kerfs are inset from the name.
        for i in range(46):
            z=.192+i*.047
            r=min(v,9.484 if z<2.165 else 8.55+(CEILING-z-.012)*1.05/.27)
            if r>u:
                f.span(u,r,z,z+.003,'666461',.002,.004)
        for k in range(1,ceil((v-u)/1.46)):
            y=u+k*1.46
            f.span(y-.0015,y+.0015,.195,2.137,'454542',.002,.007)
    def rail(u,v,h,metal,lit=False):
        f.span(u,v,h,h+.083,metal,.001,.081)
        if lit:
            f.span(u+.018,v-.018,h+.083,h+.094,WARM,.011,.063)
    rail(.105,b+.133,2.215,SLATE)
    rail(.102,b-.642,2.298,GOLD,True)
    rail(6.577,9.472,1.962,SLATE)
    rail(5.977,8.656,2.045,GOLD,True)
    rail(7.908,9.456,.356,SLATE)
    rail(7.239,9.484,.439,GOLD,True)
    # Two-level strip with embossed English subheading and stepped end.
    rail(b+.83,7.813,1.173,SLATE)
    f.span(b,b+2.062,1.256,1.431,BRASS,.001,.089)
    f.art(b+1.031,1.344,2.042,.168,.093,'panel_band_n')
    f.span(b+.025,b+2.040,1.431,1.438,WARM,.015,.061)
    title(f,b+1.228,1.512,1.464,.119,.001,True)


def _south(f):
    """Dark unvarnished cladding and the stitched amber lightbox reveal."""
    a,b=f.lo,f.hi
    rng=('554B46','514641','574F4A','534B46','594E47')
    for u,v in ((.093,a-.355),(b+.355,9.5)):
        f.span(u,v,0,.194,'metal:72675C',.002,.019)
        for j in range(12):
            z=.195+j*.197
            r=min(v,9.493 if z+.197<2.18 else 8.55+(CEILING-z-.197)*1.05/.27)
            if r>u:
                f.span(u,r,z,z+.193,'wall:'+rng[(3*j+2)%5],.002,.011)
                f.span(u,r,z+.192,z+.195,'61564B',.011,.013)
        for i in range(1,ceil((v-u)/1.25)):
            p=u+(v-u)*i/ceil((v-u)/1.25)
            f.span(p-.002,p+.002,.194,2.152,'262529',.012,.016)
    # Inset diffusers under the eaves and on the jambs.
    for u,v in ((a-.355,a),(b,b+.355)):
        f.span(u,v,0,.196,'metal:635A51',.003,.063)
        f.span(u,v,.196,2.560,'metal:6F5838',.004,.065)
        f.art((u+v)/2,1.378,.338,2.334,.069,'lit_washi_side')
    f.span(a,b,2.234,2.56,'metal:6F5838',.008,.066)
    f.art((a+b)/2,2.397,b-a-.031,.302,.070,'lit_washi_head')
    u,v=.104,a-.355
    f.span(u,v,1.307,1.572,'metal:474747',.013,.049)
    title(f,(u+v)/2,1.439,1.442,.102,.047,False)
    x,y,z=f.p(1.537,0,.244)
    # Extinguisher standing on a shallow round foot beneath the metal rail.
    tube((x,y,z),(x,y,z+.031),.160,'BE2B26',16,caps=(False,True))
    for i in (-1,1):
        tube((x+.092,y+.094*i,z+.026),(x+.092,y+.094*i,z+.676),.007,STEEL,7)
    box((x+.089,y,z+.696),(.015,.237,.132),SATIN)
    sign((x+.077,y,z+.723),.203,.066,(-1,0),'card_panel_fire')
    extinguisher(x,y,z+.031,(-1,0),tray=False)
    block(x-.164,y-.165,x+.164,y+.165,z)


def _ciq(s):
    """A separate service threshold. Its passage is never in the walk mesh."""
    a,b=s.porch
    x=s.door+1.281 if s is NORTH else s.door-2.955
    left,right=x-.604,x+.604
    y=LAND+.071
    nz=F3+2.489
    for u,v in ((a+.068,left),(left,right),(right,b-.066)):
        n=ceil((v-u)/1.475)
        for i in range(n):
            q=u+i*(v-u)/n
            r=q+(v-u)/n
            quad((q,y,F3+.047),(r,y,F3+.047),(r,y,nz),(q,y,nz),GLASS)
            box((q,y,F3+1.247),(.042,.066,2.494),CHROME,caps=(False,True))
            box((q,y+.034,F3+1.245),(.022,.005,2.457),SATIN)
            box(((q+r)*.5,y,F3+.037),(r-q,.070,.074),STEEL,caps=(False,True))
            box(((q+r)*.5,y,nz-.013),(r-q,.070,.042),STEEL)
    box((b-.066,y,F3+1.247),(.043,.066,2.494),CHROME,caps=(False,True))
    box((x,y,F3+2.124),(1.189,.082,.070),SATIN)
    box((x,y,F3+1.706),(.763,.042,.460),'302E33')
    for d in (1,-1):
        sign((x,y+d*.026,F3+1.706),.753,.453,(0,d),'card_panel_stop')
    for k in (.912,1.111):
        box((x,y+.009,F3+k),(1.163,.006,.022),'AE2530')
    p=x+.462 if s is SOUTH else x-.462
    tube((p,y+.082,F3+.73),(p,y+.082,F3+1.344),.014,CHROME,9)
    for h in (.814,1.26):
        tube((p,y,F3+h),(p,y+.079,F3+h),.011,CHROME,7)
    block(a,LAND,b,y+.097,F3)
    # Accessible white fire hose cabinet is mounted outside the service door.
    x=x+1.571 if s is NORTH else x-1.418
    v=y+.358
    panel(x-.551,y+.044,x+.551,v,F3,F3+1.363,'wall:C8C8C3',caps=(False,True))
    for u,w,l,h in ((-.535,.279,.128,1.128),(-.535,.279,1.135,1.339),(.286,.531,.128,1.339)):
        panel(x+u,v,x+w,v+.009,F3+l,F3+h,WHITE)
    panel(x-.476,v+.009,x-.448,v+.022,F3+.506,F3+.643,CHROME)
    panel(x-.282,v+.009,x+.021,v+.024,F3+.834,F3+.941,'B72824')
    sign((x-.131,v+.028,F3+.887),.299,.105,(0,1),'card_panel_hose')
    for lo,hi,r,m in ((.006,.031,.071,DARK),(.031,.051,.055,'A72424'),(.051,.061,.037,'light:FC3C37')):
        tube((x-.129,v+lo,F3+1.225),(x-.129,v+hi,F3+1.225),r,m,12,caps=(False,True))
    block(x-.553,y+.029,x+.553,v+.065,F3)


def _easel(x,y,s):
    """Two upright profiles and rear kick legs fixed to a spreader bar."""
    n=1 if s is NORTH else -1
    ink='211F22' if s is NORTH else 'E4E6E1'
    w=.471
    for d in (-1,1):
        v=y+d*w/2
        box((x,v,F3+.688),(.040,.026,1.376),ink,caps=(False,True))
        beam((x-n*.334,v,F3+.019),(x-n*.017,v,F3+1.275),.022,.025,ink)
        box((x-n*.334,v,F3+.013),(.044,.042,.026),DARK,caps=(False,True))
        beam((x-n*.020,v,F3+.290),(x-n*.265,v,F3+.290),.021,.019,STEEL)
    for j,k in ((0,.056),(-.332,.061),(0,1.357)):
        box((x+j*n,y,F3+k),(.024,w,.025),ink)
    box((x,y,F3+.736),(.029,w-.021,1.238),ink)
    sign((x+n*.019,y,F3+.908),.434,.839,(n,0),'card_panel_conditions_'+s.key)
    if n<0:
        for h in (.474,.761,1.045,1.334):
            box((x-.030,y,F3+h),(.011,.444,.008),CHROME)
    stop(x+n*.039,y-.253,x-n*.364,y+.253,F3)


def _paper(x,y):
    """Separate telescoping south stand for the A3 portrait sheet."""
    for a,b,r,m in ((0,.016,.164,CHROME),(.016,.029,.153,SATIN),(.029,.063,.025,STEEL),
                    (.063,.596,.012,CHROME),(.596,.641,.017,DARK),(.641,.941,.011,STEEL)):
        tube((x,y,F3+a),(x,y,F3+b),r,m,12,caps=(False,True))
    box((x,y,F3+1.072),(.021,.327,.456),SATIN)
    for v in (-.157,.157):
        box((x-.010,y+v,F3+1.072),(.017,.016,.456),CHROME)
    for z in (.855,1.292):
        box((x-.010,y,F3+z),(.017,.301,.016),STEEL)
    sign((x-.015,y,F3+1.072),.294,.415,(-1,0),'card_print_access_s')
    block(x-.171,y-.171,x+.171,y+.171,F3)


def _lcd(x,y):
    """Black wheeled portrait screen facing the through-lift exit."""
    for i in (-1,1):
        for j in (-1,1):
            u,v=x+.226*i,y+.222*j
            tube((u,v-.016,F3+.032),(u,v+.016,F3+.032),.032,'20212A',10)
            box((u,v,F3+.068),(.041,.021,.048),DARK)
    box((x,y,F3+.094),(.561,.569,.047),'191921')
    box((x-.158,y,F3+.328),(.061,.538,.443),'21212B')
    box((x-.152,y,F3+1.057),(.084,.602,1.052),'171721')
    for v in (y-.295,y+.295):
        box((x-.096,v,F3+1.058),(.031,.012,1.037),'363541')
    sign((x-.105,y,F3+1.057),.573,1.017,(1,0),'card_lcd_access_n')
    box((x-.103,y+.271,F3+1.574),(.014,.011,.006),'light:C8ECA7')
    # An external return power lead stops on the recessed base plate.
    a=(x-.194,y-.226,F3+.604)
    for b in ((x-.246,y-.244,F3+.443),(x-.205,y-.237,F3+.126),(x-.114,y-.230,F3+.113)):
        tube(a,b,.006,'23222A',6)
        a=b
    block(x-.287,y-.304,x+.288,y+.305,F3)
    # Independent brushed metal floor notice beside the wheeled screen.
    u,v=x+.812,y+.306
    box((u,v,F3+.009),(.264,.272,.018),SATIN,caps=(False,True))
    tube((u,v,F3+.016),(u,v,F3+.916),.012,STEEL,9)
    tube((u,v,F3+.018),(u,v,F3+.038),.034,CHROME,10,caps=(False,True))
    box((u,v,F3+1.022),(.024,.342,.228),SATIN)
    sign((u+.016,v,F3+1.022),.320,.207,(1,0),'card_print_lobby_n')
    block(u-.143,v-.179,u+.140,v+.179,F3)


def _canopy(s):
    """Short lined soffit by the closed CIQ side. Leave the vault exposed."""
    a,b=s.porch
    a+=.207
    b-=.204
    y=LAND+.046
    h=F3+2.532
    t=3.548 if s is NORTH else 2.953
    c=(a+b)/2
    panel(a,y,b,y+t,h,h+.063,'wall:CFCFC9')
    for i in range(1,ceil(t/.201)):
        v=y+i*.201
        panel(a,v-.003,b,v+.003,h-.006,h,'9D9E99',caps=(True,False))
    for x in (a+.187,b-.188):
        panel(x-.046,y,x+.046,y+t,h-.056,h,STEEL,caps=(True,False))
        panel(x-.029,y,x+.029,y+t,h-.065,h-.056,SATIN,caps=(True,False))
        p=y+.203
        tube((x,p,F3),(x,p,h-.064),.079,'wall:DADCD7',12,caps=(False,False))
        tube((x,p,F3),(x,p,F3+.086),.085,CHROME,12,caps=(False,True))
        block(x-.086,p-.086,x+.086,p+.086,F3)
    panel(a-.012,y+t,b+.012,y+t+.041,h-.046,h+.056,CHROME)
    batch('card.lights.porch.'+s.key,81)
    for x in (c-1.13,c+1.13):
        panel(x-.258,y+1.745,x+.258,y+1.842,h-.026,h,DARK,caps=(True,False))
        panel(x-.239,y+1.758,x+.239,y+1.829,h-.032,h-.026,LAMP,caps=(True,False))


def build():
    for s in SIDES:
        batch('card.entry.'+s.key,109)
        f=Front(s)
        f.doors()
        if s is NORTH:
            _north(f)
            _lcd(-105.894,109.128)
            _easel(-109.187,101.281,s)
        else:
            _south(f)
            _easel(129.837,102.542,s)
            _paper(129.863,103.074)
        _ciq(s)
        _canopy(s)

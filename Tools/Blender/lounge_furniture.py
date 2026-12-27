"""Kansai furniture family in metres. +X is the forward axis at angle zero.

Design and upholstery references:
https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
The photographed bucket, lounge and timber chairs have different frame,
seat and arm profiles. Dimensions and exact upholstery tints are estimated.
A repeated type and orientation is made once, in chair-local coordinates.
"""
from math import pi, sin, cos, sqrt
import kit
from kit import box, beam, tube, block, quad
from lounge_parts import (Z, BRONZE, GILT, BLACK, WHITE, COVE, STEEL, part, cyl,
                          barrier, disk_block, instance)
from retail import slab, turned

TAU=2*pi
ASH='D8B084'
BEECH='C99869'
OAK='B4875A'
TEAK='694635'
DUNE='CCB691'
MARBLE='EBE1CD'
IVORY='C5BCAE'
PEACH='BB8C8F'
CORAL='A94D42'
MUSTARD='CD872B'
BLUE='224565'
OCEAN='182C50'
NAVY='21253B'
LAKE='496673'
OLIVE='535642'
MOSS='323D34'
MINT='9AAE9B'
TAUPE='89766E'
BISCUIT='A59A88'
FEET='metal:382E2C'
GOLD='metal:B59659'
LEGS='metal:312F32'
TAN='A57A58'


def at(x,y,a,u,v):
    """Transform forward u, transverse v, into the project frame."""
    return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v


def footprint(x,y,a,depth,width):
    c,s=abs(cos(a)),abs(sin(a))
    barrier(x,y,c*depth+s*width,c*width+s*depth)


def _linear(x,y,a,profile,w,mat):
    # Sweep a convex side section along the transverse axis. The first
    # edge in (u,h) runs from the back of the seat towards its front.
    n=len(profile)
    pts=[(*at(x,y,a,u,s*w*.5),Z+h) for s in (-1,1) for u,h in profile]
    sides=[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]
    kit.cur.add(pts,sides+[tuple(range(n)),tuple(reversed(range(n,n*2)))],mat,n)


def _bucket(a,c):
    """Floor-standing, continuous upholstered shell at the round tables.

    The lip drops below the cushion between the arms. Projecting the rear
    edge out past the narrow foot makes the recline visible from the aisle.
    https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
    """
    n=16
    def skin(rows,m,close=False):
        pts=[]
        for centre,d,w,level,follow in rows:
            for i in range(n):
                theta=i*TAU/n
                u,v=cos(theta),sin(theta)
                lift=.418*((1-u)*.5)**1.28+.072*v*v
                pts.append((*at(0,0,a,centre+d*u,w*v),Z+level+follow*lift))
        fs=[]
        for j in range(len(rows)-1):
            for i in range(n):
                p=j*n+i
                q=j*n+(i+1)%n
                fs.append((p,q,q+n,p+n))
        if close:
            k=n*(len(rows)-1)
            fs.append(tuple(range(k,k+n)))
        kit.cur.add(pts,fs,m,len(fs))
    cyl(*at(0,0,a,-.046,0),0,.218,.018,FEET,14,top=False)
    skin(((-.046,.235,.232,.014,0),(-.046,.249,.245,.033,0),
          (-.045,.324,.325,.339,0),(-.046,.346,.409,.399,1),
          (-.046,.333,.398,.421,1),(-.041,.302,.364,.431,1),
          (-.026,.275,.323,.417,.955),(-.017,.242,.261,.345,0)),c)
    skin(((.009,.282,.271,.357,0),(.009,.291,.284,.411,0),
          (.009,.268,.271,.441,0),(.009,.194,.201,.452,0)),c,True)


def _shell(a,c,variant):
    """Upholstered tub on tapered legs, or the tall counter version."""
    if variant=='bucket':
        return _bucket(a,c)
    high=variant=='bar'
    club=variant in ('club','wing')
    wing=variant=='wing'
    timber=variant=='timber'
    h=.744 if high else .435 if club else .462
    d=.312 if club else .245
    w=.342 if club else .256
    base=h-(.137 if club else .082)
    # Splayed stock. Square section legs only require four side faces.
    legs=BEECH if timber or high else LEGS
    for u in (-1,1):
        for v in (-1,1):
            pts=[]
            for dz,f,g,r in ((0,.835,.858,.014),(base+.023,.59,.658,.022)):
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    pts.append((*at(0,0,a,u*f*d+i*r,v*g*w+j*r),Z+dz))
            kit.cur.add(pts,[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],legs)
    if high:
        for u in (-1,1):
            tube((*at(0,0,a,u*.186,-.204),Z+.254),
                 (*at(0,0,a,u*.186,.204),Z+.254),.013,GOLD,6,caps=(False,False))
    if timber:
        for s in (-1,1):
            x,y=at(0,0,a,-.214,s*.191)
            part(x,y,base,.037,.044,.441,BEECH,a)
            # Bent ash arm and front return, visible above the loose pad
            # at the pairs of two-place window tables.
            part(*at(0,0,a,.149,s*.235),.351,.031,.03,.294,BEECH,a)
            part(*at(0,0,a,-.035,s*.235),.639,.401,.035,.033,BEECH,a)
            part(*at(0,0,a,-.215,s*.214),.639,.034,.068,.033,BEECH,a)
    pts=[]
    # The pad has a flattened top, rounded sides and a seam at the frame.
    n=12
    for r,t in ((.903,base),(1.,h-.034),(.931,h)):
        for k in range(n):
            u,v=cos(TAU*k/n),sin(TAU*k/n)
            u,v=(1 if u>0 else -1)*sqrt(abs(u)),(1 if v>0 else -1)*sqrt(abs(v))
            pts.append((*at(0,0,a,u*r*d,v*r*w),Z+t))
    edges=[(l*n+k,l*n+(k+1)%n,(l+1)*n+(k+1)%n,(l+1)*n+k)
           for l in (0,1) for k in range(n)]
    kit.cur.add(pts,edges+[tuple(range(2*n,3*n))],c,2*n)
    # A varying-radius back widens at shoulder height before rolling in
    # over the top edge. Timber dining seats have a separate narrow hoop.
    pts=[]
    n=9 if club else 7
    width=1.55 if club else .95 if timber else 1.29
    for i in range(n+1):
        q=2*i/n-1
        theta=width*q
        level=base+.333 if timber else base+.038+.066*abs(q)
        top=h+(.69 if wing else .364 if club else .327)-(.105 if club else .081)*q*q
        outer=.053 if club else .032
        if timber:top=h+.377-.023*q*q
        for g,b,t in ((-.01,outer,level),(-.053,outer,top-.036),
                      (-.068,outer*.46,top),(-.047,-outer*.51,top-.005),
                      (-.008,-outer*.55,level+.014)):
            u=g-(d+b)*cos(theta)
            v=(w+.022+b)*sin(theta)
            pts.append((*at(0.,0.,a,u,v),Z+t))
    fs=[(i*5+k,i*5+k+1,i*5+k+6,i*5+k+5) for i in range(n) for k in range(4)]
    fs+=[(i*5+4,i*5,i*5+5,i*5+9) for i in range(n)]
    kit.cur.add(pts,fs+[(4,3,2,1,0),tuple(range(n*5,n*5+5))],BEECH if timber else c,4*n)


def chair(x,y,a,c,variant='dine',*,free=False):
    if free:
        with kit_at(x,y):_shell(a,c,variant)
    else:
        k='seat.%s.%s.%d'%(variant,c,round((a%TAU)*10000))
        instance(k,x,y,0,lambda:_shell(a,c,variant),40.)
    club=variant in ('club','wing','bucket')
    d=.727 if club else .591
    w=.842 if club else .603
    footprint(*at(x,y,a,-.051,0),a,d,w)


class kit_at:
    """Convert just-added vertices of a single nonrepeating piece to world XY."""
    def __init__(self,x,y):
        self.x,self.y=x,y
    def __enter__(self):
        self.i=len(kit.cur.v)
    def __exit__(self,typ,val,tb):
        verts=kit.cur.v
        verts[self.i:]=[(x+self.x,y+self.y,h) for x,y,h in verts[self.i:]]


def _stem(h,r,material):
    turned(0,0,Z,((r,0),(r,.016),(r-.016,.026)),material,12)
    cyl(0,0,.026,.042 if r>.18 else .031,h-.026,material,8,bottom=False,top=False)


def round_table(x,y,r=.367,h=.712,m=ASH,stem=GOLD):
    def make():
        _stem(h-.036,min(.28,r*.735),stem)
        cyl(0,0,h-.037,r-.009,.009,BRONZE,16,top=False)
        cyl(0,0,h-.028,r,.028,m,16,bottom=False)
    k='round.%d.%d.%s.%s'%(round(1000*r),round(h*1000),m,stem.split(':')[-1])
    instance(k,x,y,0,make,44)
    disk_block(x,y,r,3)


def square_table(x,y,a=0.,w=.644,d=None,h=.718,c=MARBLE,*,free=False):
    d=w if d is None else d
    def make():
        _stem(h-.042,min(.266,min(w,d)*.396),GOLD)
        # In the gallery, a thin bronze line is visible below the pale top.
        part(0.,0.,h-.043,d-.012,w-.012,.012,BRONZE,a,top=False)
        part(0.,0.,h-.031,d,w,.031,c,a,bottom=False)
    if free:
        with kit_at(x,y):make()
    else:
        k='square.%d.%d.%d.%d.%s'%(round(w*1000),round(d*1000),round(h*1000),
                                      round((a%pi)*1000) if d!=w else 0,c)
        instance(k,x,y,0,make,42)
    footprint(x,y,a,d,w)


def pillow(x,y,a,c):
    """Loose cushion leaning against a high back, with slightly raised corners."""
    ring=((-1,-1),(0,-.923),(1,-1),(.925,0),(1,1),(0,.926),(-1,1),(-.925,0))
    pts=[]
    for radius,u in ((1.,-.035),(.81,.032)):
        for v,z in ring:
            pts.append((*at(x,y,a,u-.038*z,.205*radius*v),Z+.632+.201*radius*z))
    pts.append((*at(x,y,a,.090,0.),Z+.638))
    fs=[(k,(k+1)%8,8+(k+1)%8,k+8) for k in range(8)]
    fs.extend((k+8,8+(k+1)%8,16) for k in range(8))
    kit.cur.add(pts,fs,c,16)


def _sofa_piece(a,w,c,pad,table):
    # The cove, narrow plinth and vertical faces are independently visible.
    u,v=at(0,0,a,-.014,0)
    part(u,v,0,.696,w-.001,.139,'metal:B89965',a,top=False)
    part(u,v,.127,.71,w-.002,.024,'paper:FFE7B6',a,top=False)
    _linear(0,0,a,((-.379,.15),(.32,.15),(.384,.207),(.384,.392),(.333,.435),
                   (-.351,.435)),w-.008,c)
    _linear(0,0,a,((-.376,.424),(-.147,.424),(-.198,.825),(-.226,.892),
                   (-.341,.895),(-.387,.847)),w-.006,c)
    if pad:pillow(*at(0.,0.,a,-.074,w*.057),a,pad)
    if table==2:
        u,v=at(0.,0.,a,.113,-w*.399)
        cyl(u,v,.435,.052,.207,BEECH,8,bottom=False,top=False)
        cyl(u,v,.642,.203,.031,MARBLE,14)
    elif table:
        y=max(-w*.355,.126-.5*w)
        u,v=at(0.,0.,a,.043,y)
        part(u,v,.435,.351,.056,.222,OAK,a,bottom=False,top=False)
        part(u,v,.657,.442,.249,.033,MARBLE,a)
        u,v=at(0.,0.,a,.223,y)
        part(u,v,.507,.008,.047,.103,'2D2927',a)


def sofa(x,y,a,n,pitch,c,pad='',table=False):
    """Full run, centreline datum. Flightboard openings are separate runs."""
    for j in range(n):
        u,v=at(x,y,a,0,(j-(n-1)/2)*pitch)
        key='sofa.%s.%s.%d.%d.%d'%(c,pad,table,round(pitch*1000),round((a%TAU)*100))
        instance(key,u,v,0,lambda:_sofa_piece(a,pitch,c,pad,table),58)
    footprint(x,y,a,.781,n*pitch)
    if table==2:
        disk_block(*at(x,y,a,.113,(-(n-1)/2-.399)*pitch),.203,3)


def strip(x,y,a,length,n,high=False):
    # A narrow communal counter and a row of seats, found on both sides
    # of the central carpet. The counter faces the chair's position.
    h=1.045 if high else .741
    for t in (-1,1):
        u,v=at(x,y,a,-.063,t*(length/2-.145))
        part(u,v,0,.392,.099,h-.043,BRONZE,a,top=False)
    part(x,y,h-.043,.588,length,.043,ASH,a)
    part(*at(x,y,a,-.246,0),h-.178,.044,length-.063,.135,OAK,a,top=False)
    footprint(x,y,a,.592,length)
    for j in range(n):
        u,v=at(x,y,a,.595,(j-(n-1)/2)*length/n)
        chair(u,v,a+pi,(BLUE,MUSTARD,IVORY,CORAL)[j%4],'bar' if high else 'dine')

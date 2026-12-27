"""Common landing, seasonal noren, reception and gallery of Kansai.

The installed wayfinding and white relief are visible at
https://tabinekotei.com/2025open-kixloungekansai/
Ties, the split queue and the loose summer print:
https://travelmagazine.jp/airport-lounge/kix-lounge-kansai/
https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
Reception, the illuminated panels, bronze lettering and central gallery:
https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
https://rtwtabizuki.com/airportlounge/33167/
The map is schematic. The wall curvature and rope centres have been fitted
to the common escalator aisle. Keep the premium opening and both queue
lanes clear. Screens use the project's historical departure information.
"""
from math import sin,cos,pi,hypot
from random import Random
import kit
from kit import batch, block, quad, tube, beam, sign
from retail import turned, slab, art
from lounge_parts import (Z, BRONZE, GILT, STEEL, WHITE, STONE, PLASTER, LAMP,
                          BLACK, COVE, part, panel, plate, cyl, lamp, flat,
                          film, barrier, instance)

SILVER='metal:CEC4B5'
SHADE='metal:4A3830'
WHEAT='wall:DEC69D'
OAK='wall:AB7952'
COPPER='metal:AF7C4F'
LIME='wall:E7DBCA'
MARBLE='wall:F7EFE0'
TEMP='lounge_panel_queue'
DOOR0,DOOR1=68.42,75.30
TIES=(1.04,1.04,.52,.52,.52,.52,.68,.68,.68,.68)


def _walls():
    batch('lounge.foyer.lining',86)
    panel(-5.9,65.20,-5.68,83.76,LIME)
    panel(-5.68,65.20,4.75,65.40,LIME)
    panel(-5.68,83.54,8.026,83.76,PLASTER)
    panel(4.53,65.40,4.75,DOOR0,LIME)
    panel(4.53,DOOR1,8.00,75.50,LIME)
    panel(12.48,63.93,12.70,75.30,LIME)
    panel(10.31,63.93,12.48,64.13,LIME)
    # Brushed skirting, recessed doors and the continuous slot diffuser.
    for a,b,x in ((65.42,83.52,-5.669),(65.40,68.42,4.516),
                  (64.13,75.3,12.467)):
        part(x,(a+b)/2,0,.026,b-a,.109,SILVER)
    for y,a,b in ((65.411,-5.68,4.53),(83.529,-5.68,8.01),(75.511,4.53,8.0)):
        part((a+b)*.5,y,0,b-a,.022,.098,SILVER)
    for y in (71.8,80.3):
        block(-5.682,y-.605,-5.66,y+.605,Z)
        block(-5.66,y-.517,-5.605,y-.328,Z)
        part(-5.677,y,.111,.011,1.209,2.213,SHADE)
        part(-5.667,y,.111,.012,1.191,2.202,LIME)
        part(-5.654,y-.48,.922,.026,.074,.145,STEEL)
        part(-5.625,y-.415,1.012,.038,.172,.023,SILVER)
    for y in (65.808,82.95):
        for i in range(3):
            part(.19,y+.037*i,3.101,8.2,.017,.022,'493F37',top=False)
    for x in (3.82,3.858,4.,4.04):
        part(x,70.35,3.103,.016,8.893,.021,'53473F',top=False)
    for x in (4.435,4.676):
        part(x,(DOOR0+DOOR1)*.5,3.067,.048,DOOR1-DOOR0,.057,SILVER,top=False)
        for s in (-1,1):
            y=DOOR0+.036 if s<0 else DOOR1-.036
            part(x,y,0,.051,.072,3.068,SILVER,top=False)
            part(x+.038,y-s*.025,0,.026,.088,3.068,SHADE,top=False)
            barrier(x,y,.154,.148)
    # Folded return of the pocket at the right jamb.
    part(4.891,68.462,0,.307,.115,3.076,LIME,top=False)
    barrier(4.891,68.462,.307,.115)
    # Bronze box over the change of direction. Viewed from the escalator
    # landing, Premium is to the left (+Y), Kansai to the right (-Y).
    plate(4.15,78.52,2.684,3.14,.5,(-1,0),'lounge_panel_foyer',SHADE,.089)
    for y in (77.27,79.77):
        cyl(4.194,y,2.934,.012,.195,BRONZE,6,top=False)
    # 3F shell return over the short section between the two door heads.
    part(7.997,75.404,0,.066,.205,3.122,LIME,top=False)
    # Access.plaza provides the two stops, with buttons and indicators
    # on each landing. This narrow infill closes the rear return.
    part(-5.333,67.744,0,.685,3.035,3.15,'metal:463C37',top=False)
    block(-5.675,66.226,-4.986,69.266,Z)


def _relief():
    # A shallow sculpted plaster face, with a physically raised crest. Keep
    # the fine rake marks and the relief on a single UV surface.
    batch('lounge.foyer.relief',47)
    width=DOOR0-65.407
    height=2.997
    # A small shadow joint isolates the bronze letter case. A flush cut
    # at the case itself used to hide the corner of the oblique rake
    # immediately below its left edge. Return to the actual backing wall.
    reveal=.036
    left,right=(DOOR0-67.396-reveal)/width,(DOOR0-66.032+reveal)/width
    lo,hi=(1.4335-reveal-.111)/height,(1.8545+reveal-.111)/height
    us=sorted([i/20 for i in range(21)]+[left,right])
    vs=sorted([i/32 for i in range(33)]+[lo,hi])
    def p(u,v):
        delta=-.076*cos(3.93*u+.19)
        q=v-delta
        bump=min(1,max(0,(q-.367)/.072),max(0,(.707-q)/.068))
        return (4.518-.045*bump,DOOR0-u*width,Z+.111+v*height),(u,v)
    for a,b in zip(us,us[1:]):
        for u,v in zip(vs,vs[1:]):
            if left<=a and b<=right and lo<=u and v<=hi:continue
            verts,uv=zip(p(a,u),p(b,u),p(b,v),p(a,v))
            film(verts,'lounge_panel_sand',uv)
    def back(a,b):
        pa,pb=p(*a)[0],p(*b)[0]
        quad(pa,pb,(4.53,*pb[1:]),(4.53,*pa[1:]),LIME)
    for a,b in zip(us,us[1:]):
        if a>=left and b<=right:
            back((a,lo),(b,lo))
            back((b,hi),(a,hi))
    for a,b in zip(vs,vs[1:]):
        if a>=lo and b<=hi:
            back((left,b),(left,a))
            back((right,a),(right,b))
    # Two small end returns follow the changing relief depth.
    for u in (0.,1.):
        for a,b in zip(vs,vs[1:]):
            pa,pb=p(u,a)[0],p(u,b)[0]
            pts=(pa,pb,(4.531,*pb[1:]),(4.531,*pa[1:]))
            quad(*(pts[::-1] if u else pts),LIME)
    plate(4.372,66.714,1.644,1.364,.421,(-1,0),'lounge_lit_kansai',SHADE,.162)
    barrier(4.452,66.714,.172,1.369)
    block(4.472,65.407,4.53,DOOR0,Z)
    for j in range(4):
        lamp(4.09,65.81+j*.73,3.12,.049)


def _cloth():
    """Per-panel UVs follow the thread direction all the way to each tie."""
    batch('lounge.foyer.summer',63)
    x=5.284
    y=DOOR0
    part(x,(DOOR0+DOOR1)/2,3.057,.048,DOOR1-DOOR0,.066,BRONZE,top=False)
    for i,w in enumerate(TIES):
        centre=y+w*.5
        gathered=i<2 or i>5
        # Gather two left pairs closer to leave a distinct exit. The split
        # extends above eye level to preserve shoulder clearance in motion.
        offset=(-.080,.080,0,0,0,0,-.022,-.220,.220,.018)[i]
        low=.608+.055*sin(2.26*i)
        levels=((low,.191),(.92,.149),(1.27,.078),(1.316,.073),(1.58,.151),
                (1.88,.264),(2.52,.651),(2.995,.981))
        if not gathered:levels=((low,1),(.975,1),(1.565,1),(2.282,1),(2.995,1))
        def node(k,l):
            h,q=levels[l]
            f=k/9.
            t=(h-low)/(2.995-low)
            d=(sin(f*4*pi+t*.31+i)*.019+sin(f*8*pi-i*.84)*.013)
            a=x+d*(.45+.55*q)+.008*sin(t*2*pi+i)
            b=centre+w*q*(.5-f)+offset*(1-t**3)
            c=Z+h+(.014+.008*sin(i*2))*sin(f*pi*2+i*.9)*(1-t)**3
            return (a,b,c),((9-i+f)/10,t)
        for k in range(9):
            for l in range(len(levels)-1):
                verts,uv=zip(node(k,l),node(k+1,l),node(k+1,l+1),node(k,l+1))
                film(verts,'lounge_print_noren',uv)
        for f in (-.4,0,.4):
            part(x,centre+w*f,2.973,.014,.041,.088,'metal:524639')
        if gathered:
            tie=centre+offset*.982
            for h,r in ((1.267,.047),(1.305,.046)):
                cyl(x,tie,h,r,.036,GILT,10)
            tube((x-.028,tie,Z+1.285),(x-.052,tie+.026,Z+1.136),.008,GILT,6)
            # Limit contact to the width below h=1.85. Above this there
            # is a real free-hanging fan of cloth, clear of the walker.
            barrier(x-.004,centre+.9*offset,.116,max(.196,.285*w))
        else:
            barrier(x,centre,.099,w)
        y+=w


def _rope(x,y,u,v,sag):
    a=(x,y,Z+.842)
    for i in range(1,9):
        t=i/8
        b=(x+(u-x)*t,y+(v-y)*t,Z+.842-sag*4*t*(1-t))
        tube(a,b,.016,'D3C6AC',6,caps=(False,False))
        a=b
    block(min(x,u)-.018,min(y,v)-.018,max(x,u)+.018,max(y,v)+.018,Z)


def _stanchion():
    turned(0,0,Z,((.17,0),(.17,.014),(.14,.028),(.047,.036)),STEEL,12)
    cyl(0,0,.036,.019,.81,STEEL,8,bottom=False)
    turned(0,0,Z+.828,((.023,0),(.044,.019),(.044,.047),(.029,.066),(.008,.078)),STEEL,8)


def _queue():
    batch('lounge.foyer.queue',43)
    # Summer photo: a low U of pale ropes, with separate slender stems
    # for the two brass signs out in front. The return ropes drop below
    # the free hem of the central textile before rising to the rear posts.
    def post(x,y):
        instance('foyer.post',x,y,0,_stanchion,36)
        barrier(x,y,.34,.34)
    for i,y in enumerate((70.56,72.54)):
        for x in (4.07,4.685,6.527):post(x,y)
        _rope(4.07,y,4.685,y,.159)
        _rope(4.685,y,6.527,y,.407)
        cyl(3.733,y,0,.135,.014,STEEL,14)
        cyl(3.733,y,.014,.011,.773,STEEL,8)
        part(3.733,y,.787,.024,.363,.154,SHADE)
        art(3.717,y,Z+.864,.35,.143,TEMP,i,2,3,(-1,0))
        barrier(3.733,y,.27,.363)
    post(4.07,71.55)
    _rope(4.07,70.56,4.07,71.55,.365)
    _rope(4.07,71.55,4.07,72.54,.365)
    block(4.071,70.56,5.298,72.54,Z)


def _reception():
    batch('lounge.reception.desk',65)
    # The far end returns to the wall behind the lower worktop. The two
    # brass pendants mark that recess. Longitudinal fascia facing -X.
    panel(9.19,65.79,10.143,73.85,'wall:B7905B',h=.952,caps=(False,True))
    panel(10.143,73.18,12.463,73.85,'wall:B08E67',h=.952,caps=(False,True))
    part(9.15,69.82,.021,.095,8.06,.912,WHEAT)
    for i in range(14):
        part(9.101,66.077+i*.573,.016,.011,.558,.902,'wall:D6B483')
    for a,b in ((65.766,68.042),(68.042,73.903)):
        h=.969 if a<68 else 1.159
        part(9.125,(a+b)/2,.926,.187,b-a,h-.926,COPPER)
        part(9.574,(a+b)/2,h,1.154,b-a,.048,GILT)
    part(9.074,73.148,.005,.210,1.494,1.203,COPPER)
    part(11.293,73.523,.951,2.33,.72,.062,BRONZE)
    part(9.065,69.079,.894,.043,6.620,.028,COVE)
    block(8.98,65.766,10.156,73.911,Z)
    block(8.969,72.401,9.061,73.895,Z)
    block(12.379,69.028,12.48,71.986,Z)
    block(10.128,73.163,12.465,73.898,Z)
    part(12.312,69.635,3.008,.129,10.96,.115,MARBLE,top=False)
    part(12.393,69.635,3.037,.064,10.96,.046,COVE)
    plate(12.383,70.507,1.788,2.957,.951,(-1,0),'lounge_panel_mineral',BLACK,.106)
    # The staff ledge and boarding-pass readers follow the July photos.
    for y in (69.085,70.23,71.685,73.12):
        part(9.687,y,1.207,.256,.368,.034,BLACK,bottom=False)
        part(9.713,y,1.241,.046,.103,.119,'metal:534B44',bottom=False)
        kit.box((9.743,y,Z+1.416),(.046,.387,.239),BLACK)
        part(9.769,y,1.312,.009,.372,.207,'2C4151')
        part(9.171,y-.143,1.207,.166,.154,.073,'metal:68625B',bottom=False)
        part(9.171,y-.143,1.281,.14,.126,.008,'light:8ABEDD',bottom=False)
    for y in (68.48,72.603):
        part(9.159,y,1.207,.099,.244,.013,SILVER,bottom=False)
        part(9.179,y,1.22,.042,.243,.175,SHADE,bottom=False)
        art(9.153,y,Z+1.307,.227,.088,TEMP,5,2,3,(-1,0))
    for j,y in enumerate((66.39,67.368)):
        h=1.91+.172*j
        cyl(9.41,y,h+.124,.011,3.128-h-.124,SHADE,6,top=False)
        turned(9.41,y,Z+h,((.253,0),(.255,.018),(.09,.144),(.037,.158)),GILT,16)
        cyl(9.41,y,h-.006,.245,.01,'light:FFEDC4',16,top=False)
    # The opposite wall has two adjacent departure displays, fitted clear
    # of the access-device return on the noren side.
    for y in (66.243,67.635):
        plate(4.85,y,1.765,1.373,.783,(1,0),'lounge_lcd_prem_dep',BLACK,.102)
    barrier(4.81,66.944,.12,2.774)


def build():
    _walls()
    _relief()
    _cloth()
    _queue()
    _reception()
    _gallery()


def _bouquet():
    """Faceted ceramic bowl and stems in the end bay of the gallery."""
    rng=Random(48)
    turned(0,0,Z,((.072,0),(.112,.106),(.081,.164),(.082,.172)),SILVER,12)
    for i in range(15):
        a=i*2.39996
        r=rng.uniform(.065,.224)
        x,y,h=cos(a)*r,sin(a)*r,rng.uniform(.26,.519)
        tube((0.,0.,Z+.105),(x,y,Z+h),.004,'565834',4,caps=(False,False))
        tone=('EADCB7','DCAB48','E9CA77','C69291','90617B')[i%5]
        for j in range(3):
            b=a+j*pi/3
            u,v=.047*cos(b),.047*sin(b)
            quad((x-u,y-v,Z+h+.032),(x+v*.55,y-u*.55,Z+h-.008),
                 (x+u,y+v,Z+h+.031),(x-v*.55,y+u*.55,Z+h),tone)
        a+=.86
        u,v=.062*cos(a),.062*sin(a)
        p=(x*.58,y*.58,Z+.105+(h-.105)*.58)
        q=(p[0]+u,p[1]+v,p[2]+.041)
        quad(p,(q[0]+.33*v,q[1]-.33*u,q[2]+.01),(q[0]+u,q[1]+v,q[2]+.003),
             (q[0]-.33*v,q[1]+.33*u,q[2]+.016),'657440')


def flowers(x,y,h):
    instance('reception.bouquet',x,y,h,_bouquet,24)


def _kit():
    # The two tall SK-II LXP packs and two cream pots are modelled from
    # the airport's campaign photograph. The marbling is simplified.
    for i,(x,r,t) in enumerate(((-.129,.045,.087),(-.044,.03,.229),
                                (.043,.035,.242),(.132,.05,.102))):
        cyl(x,0,0.,r,t*.72,'F1EBD9',10,top=False)
        cyl(x,0,t*.72,r+.0007,.004,GILT,10,bottom=False,top=False)
        cyl(x,0,t*.72+.004,r,t*.28-.004,'FBF9EE',10,bottom=False)
        part(x,r+.001,t*.46,r*.63,.005,.011,GILT,bottom=False)


def _gallery():
    # Five backlit bays and a separate lowered return. The 2025 sake
    # display was replaced during the August visit. The marketing period
    # is documented on the airport account, the shelf contents inferred:
    # https://www.sina.cn/news/detail/5324137574697605.html
    # https://flyteam.jp/airport/kansai-international-airport/lounge/review/1148
    batch('lounge.reception.gallery',55)
    panel(3.70,58.1,10.52,58.40,LIME)
    panel(3.70,58.40,3.934,59.44,LIME)
    panel(10.28,58.40,10.52,59.44,LIME)
    panel(3.934,58.4,10.28,59.187,WHEAT,h=.893,caps=(False,True))
    panel(10.52,53.2,12.70,58.58,LIME)
    part(7.107,58.862,.893,6.346,.924,.073,MARBLE,bottom=False)
    part(7.106,59.232,.857,6.333,.043,.045,COVE)
    block(3.934,59.187,10.28,59.33,Z)
    for i in range(13):
        part(4.177+i*.488,59.195,.016,.483,.022,.832,'wall:D2AF80')
    for x in (4.29,5.119,5.928,7.243,8.041,8.865):
        part(x,58.646,.965,.046,.493,2.161,'wall:785535',top=False)
    for i,(a,b) in enumerate(((4.313,5.096),(5.142,5.905),(5.951,7.22),
                              (7.266,8.018),(8.064,8.842))):
        mid=(a+b)*.5
        part(mid,58.416,.967,b-a,.034,2.155,'wall:977047',top=False)
        for h in (1.604,2.266) if i!=2 else ():
            part(mid,58.663,h,b-a,.461,.039,'wall:966944')
            part(mid,58.817,h-.012,b-a-.072,.039,.013,'light:FFE7AC')
            cyl(mid,58.679,h+.039,.196,.042,'metal:D4AC66',16,bottom=False)
            instance('gallery.skincare',mid,58.679,h+.081,_kit,25)
        if i!=2:
            cyl(mid,58.679,.966,.196,.041,SHADE,16,bottom=False)
            instance('gallery.skincare',mid,58.679,1.007,_kit,23)
    plate(6.584,58.973,2.023,1.236,2.03,(0,1),'lounge_print_gallery',GILT,.423)
    part(9.583,58.705,.967,1.39,.60,.255,COPPER,bottom=False)
    flowers(9.58,58.734,1.222)
    for i in range(7):
        lamp(4.265+.968*i,59.,3.12,.053)
    for i in range(3):
        part(6.65,59.935+.034*i,3.094,3.662,.018,.029,BLACK,top=False)
    # Walking times under the flight board outside the common passage.
    gate_board(-4.082,65.118,(0,-1))
    barrier(-4.082,65.15,1.547,.12)
    # Continuous floor-to-ceiling wayfinding wall just beyond reception.
    plate(2.332,65.163,1.561,1.669,.931,(0,-1),
          'lounge_film_kansai_directory',SHADE,.043)
    for x,y,k in ((.416,65.145,3),(3.91,65.145,4)):
        part(x,y+.035,1.46,.712,.078,.232,SHADE)
        art(x,y-.012,Z+1.576,.698,.214,TEMP,k,2,3,(0,-1))
    barrier(2.187,65.164,4.253,.091)
    # Recesses of the gallery continue on the corridor side. The ribbons
    # of ivory, translucent green and amber have independently cast fins.
    for i,(a,b) in enumerate(((-12.94,-6.21),(-6.21,-3.010),(1.22,3.7),
                               (10.521,12.701))):
        t=59.202
        y0=58.58 if i==3 else 58.10
        panel(a,y0,b,t,'wall:BFAB86')
        part((a+b)*.5,t+.043,.013,b-a,.089,.367,LIME)
        part((a+b)*.5,t+.041,2.939,b-a,.09,.19,LIME,top=False)
        count=round((b-a)/.317)
        step=(b-a)/count
        for j in range(count):
            x=a+(j+.5)*step
            for k in range(5):
                z=.38+k*.511
                q=.9*sin((x+2.3)*.507)+2.3-k
                tone='EEE9D5' if abs(q)>.81 else 'ADC2AA'
                if q>.85 and q<1.81:tone='E8C792'
                if abs(q)<.36:tone='739783'
                part(x,t+.028,z,step-.024,.064,.507,tone)
            part(x-step*.5,t+.04,.368,.025,.115,2.573,BRONZE)
        block(a-.0125,t,b,t+.098,Z)
        part((a+b)/2,t+.099,2.934,b-a,.035,.028,'light:FFEDD0')
    # Pocket to the shower hall is between the two illuminated stretches.
    for x in (-3.007,1.228):
        part(x,58.65,0,.039,1.297,3.109,GILT,top=False)
        barrier(x,58.65,.039,1.297)


def gate_board(x,y,n):
    """Three gate groups, a separate monitor, a printed travel-time card."""
    a,b=n
    plate(x,y,1.907,1.511,.87,n,'lounge_lcd_prem_dep',BLACK,.088)
    plate(x+.002*a,y+.002*b,1.087,1.54,.449,n,'lounge_panel_gates',SHADE,.084)

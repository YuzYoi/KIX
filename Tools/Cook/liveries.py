"""Draw local enamel maps for the T1 aircraft from type and vector primitives.

The small charts are in the shared sign atlas, with print response in Metal.
They never depend on network images, external models or third-party fonts.
"""
from functools import lru_cache
from math import pi, cos, sin, atan2, hypot, exp
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

# A single source of registrations, geometry and UV cuts for the model and
# its paint. The Blender kit is pure Python until the explicit export stage.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
try:
    import fleet
finally:
    sys.path.pop(0)


_FONTS = Path('/System/Library/Fonts')
_FONT = {
    'reg':'Arial Narrow Bold.ttf',
    'plain':'Arial.ttf',
    'heavy':'Arial Black.ttf',
    'round':'Arial Rounded Bold.ttf',
    'sans':'Arial Bold.ttf',
    'slant':'Arial Bold Italic.ttf',
    'serif':'Times New Roman Bold.ttf',
    'cjk':str(_FONTS/'Hiragino Sans GB.ttc'),
    'narrow':'Arial Narrow.ttf',
}
_SS=4
_WHITE=fleet.WHITE
_RED='C22133'
_GOLD='E3AF42'
_BLACK='182430'
_INK='20334A'


@lru_cache(maxsize=12)
def _font(face):
    return ImageFont.truetype(str(_FONTS/'Supplemental'/_FONT[face]),244)


class _Paint:
    """Coordinates on one artwork chart run from (0,0) to (100,100)."""
    def __init__(self,name,ground):
        l,t,r,b=fleet.RECT[name]
        w=(r-l+1)*_SS
        h=(b-t+1)*_SS
        if isinstance(ground,str):
            self.im=Image.new('RGB',(w,h),'#'+ground)
        else:
            self.im=ground.resize((w,h),Image.Resampling.BICUBIC)
        self.w=w
        self.h=h
        self.d=ImageDraw.Draw(self.im)

    def xy(self,x,y):
        return round(x*self.w*.01),round(y*self.h*.01)

    def poly(self,c,*pts):
        self.d.polygon([self.xy(*a) for a in pts],fill='#'+c)

    def line(self,c,width,*pts):
        self.d.line([self.xy(*a) for a in pts],fill='#'+c,
                    width=max(1,round(self.h*.01*width)),joint='curve')

    def oval(self,c,x,y,w,h=None):
        if h is None:h=w
        self.d.ellipse([self.xy(x-w,y-h),self.xy(x+w,y+h)],fill='#'+c)

    def star(self,c,x,y,r,n=5,ratio=.419,aspect=1,angle=-.5*pi):
        pts=[]
        for j in range(n*2):
            a=angle+j*pi/n
            q=r*(ratio if j%2 else 1.)
            pts.append((x+q*cos(a)*aspect,y+q*sin(a)))
        self.poly(c,*pts)

    def type(self,string,c,box=(3,11,97,89),face='sans',*,reverse=False):
        font=_font(face)
        l,t,r,b=font.getbbox(string)
        mask=Image.new('L',(r-l+10,b-t+10))
        ImageDraw.Draw(mask).text((5-l,5-t),string,font=font,fill=255)
        mask=mask.crop(mask.getbbox())
        x0,y0=self.xy(*box[:2])
        x1,y1=self.xy(*box[2:])
        mask=mask.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
        if reverse:mask=mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.im.paste('#'+c,(x0,y0,x1,y1),mask)


# Family painters operate in the same orthographic chart space. Imported
# only by the cooker. A False result retains the underlying scheme.
_MODULES={
    **dict.fromkeys(('JL','VN'),'marks_pacific'),
    **dict.fromkeys(('HO','ZE','LJ'),'marks_regional'),
    **dict.fromkeys(('MU','SC','ZH'),'marks_china'),
    **dict.fromkeys(('CI','JX','HX','UO'),'marks_east'),
    **dict.fromkeys(('TR','PR','VJ','GK'),'marks_asia'),
    **dict.fromkeys(('WE','TW','BX'),'marks_korea'),
}


def _mark(code,section,*args,**kw):
    from importlib import import_module
    if code=='CX':return False
    painter=import_module(_MODULES[code])
    f=getattr(painter,section,None)
    return bool(f and f(code,*args,**kw))


def _curve(p,a,b,q,n=28):
    """Cubic path in the painter's percentage coordinates."""
    points=[]
    for j in range(n+1):
        t=j/n
        v=1.-t
        points.append(tuple(v**3*h+3*v*v*t*i+3*v*t*t*k+t**3*m for h,i,k,m in zip(p,a,b,q)))
    return points


def _brushwing(s,ink,tail):
    # B-HNU orthographic proportions. See the profile taken 25 Oct 2026:
    # commons.wikimedia.org/wiki/File:Boeing_777-31H_-_Cathay_Pacific_B-HNU.jpg
    # The white stroke exits the rudder. Only the *nose* version is navy.
    if not tail:
        s.poly(ink,*_curve((6,61),(46,59),(77,35),(90,4)),
               *_curve((90,4),(86,37),(74,57),(53,70)),
               (89,93),*_curve((89,93),(64,87),(24,76),(6,64)))
        return
    # The aluminium leading edge follows the two breaks in the 777 fin.
    leading=((0.,100.),(7.9,90.8),(13.,84.6),(61.5,24.),(81.1,0.))
    for width,c in ((6.4,'15555E'),(2.9,'7E9697'),(1.94,'C1C6BF')):
        s.poly(c,*leading,*[(x+width,y) for x,y in reversed(leading)])
    # Individual bristles end at different heights. Positive tapered ink
    # strokes keep the intervening slits visible through the mip chain.
    def point(x,y):return (x+28.)/7.03,(y-31.)/6.28
    def arc(*p):return _curve(*(point(*q) for q in p))
    s.poly(ink,*arc((174,429),(260,426),(341,391),(391,347)),
           *arc((492,347),(463,403),(418,446),(360,482)),
           point(491,562),point(478,570),
           *arc((478,570),(361,530),(203,468),(174,438)))
    ends=(313,278,249,207,190,169,140,120,128,193)
    joins=(348,341,318,305,287,270,267,283,308,333)
    for j,(tip,join) in enumerate(zip(ends,joins)):
        left,right=[],[]
        for i in range(33):
            y=tip+(350.-tip)*i/32
            t=y-120.
            x0=488.-t*(.075+t*(.00104+.00000195*t))
            x1=553.-t*(.067+t*(.00079+.000001*t))
            pitch=(x1-x0)/9.
            x=x0+j*pitch
            half=min(.54*pitch,1.46+(y-tip)*.007+.17*max(0.,y-join+15.))
            left.append(point(x-half,y))
            right.append(point(x+half,y))
        s.poly(ink,*left,*reversed(right))


def _cathay_title(s,ink):
    # Wide capitals, tapered stems, fine crossbars and open bowls. Letter
    # widths come from the aircraft, not the proportions of a system font.
    spans=((0,33),(35,69),(70,101),(104,139),(141,175),(174,210),
           (232,260),(259,293),(295,327),(332,344),(350,377),(381,393),(398,431))
    for ch,(x0,x1) in zip('CATHAYPACIFIC',spans):
        def poly(*pts):
            s.poly(ink,*[(2.+96.*(x0+(x1-x0)*x/100.)/431.,4.+92.*y/100.) for x,y in pts])
        def stem(u,v):
            poly((u-2,2),(v+2,2),(v,9),(v,90),(v+2,98),(u-2,98),(u,90),(u,9))
        if ch=='C':
            outside=_curve((98,7),(35,-14),(1,11),(1,51))+_curve((1,51),(1,92),(44,111),(98,92))
            inside=_curve((98,81),(55,107),(23,84),(23,51))+_curve((23,51),(23,15),(55,-4),(98,21))
            poly(*outside,(98,81),*inside)
        elif ch=='A':
            poly((0,98),(47,1),(53,1),(100,98),(77,98),(44,29),(12,98))
            poly((25,67),(79,67),(81,75),(22,75))
        elif ch=='T':
            stem(40,60)
            poly((0,2),(100,2),(99,15),(92,10),(8,10),(0,15))
        elif ch=='H':
            stem(3,21)
            stem(79,97)
            poly((16,45),(86,45),(86,53),(16,53))
        elif ch=='Y':
            poly((0,2),(24,2),(54,48),(88,2),(100,2),(61,57),(61,98),(41,98),(41,57))
        elif ch=='P':
            stem(4,25)
            outer=_curve((11,2),(68,-2),(99,3),(99,30))+_curve((99,30),(99,52),(69,63),(26,57))
            inner=_curve((25,50),(57,56),(75,45),(75,30))+_curve((75,30),(75,10),(59,7),(23,10))
            poly(*outer,*inner)
        elif ch=='I':
            stem(22,78)
        elif ch=='F':
            stem(4,28)
            poly((16,2),(98,2),(97,15),(90,10),(16,10))
            poly((16,45),(86,45),(85,54),(16,54))


def _cathay_anniversary(s,ink,starboard):
    # The anniversary sticker sits above the last cabin windows, aft of
    # the wing. The registration sits below them. It is not part of the
    # wordmark between the first and second doors.
    def line(p,a,b,q):
        s.line(ink,5.6,*_curve(p,a,b,q))
    line((9.,50.),(-1.,44.),(.8,11.),(8.8,10.))
    line((8.8,10.),(16.,10.),(18.,42.),(9.,50.))
    line((9.,50.),(-.4,58.),(.8,91.),(8.8,91.))
    line((8.8,91.),(17.2,91.),(17.8,58.),(9.,50.))
    line((22.,11.),(34.,10.),(33.,91.),(22.,90.))
    line((22.,90.),(13.8,90.),(12.5,11.),(22.,11.))
    s.type('YEARS',ink,(39,12,76,45),'sans')
    s.type('TOGETHER',ink,(39,56,98,90),'sans')
    if starboard:
        s.im=s.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def _skin(code,colors):
    """First establish the side-elevation paint below all lettering."""
    a,b,engine,tip=colors
    base={'GK':'B4BFC5','VN':a}.get(code,_WHITE)
    s=_Paint('skin',base)
    if _mark(code,'skin',colors,s):return s.im
    if code=='CX':
        # Pearl-grey lower lobe below the window belt and light grey keel.
        s.poly('B8CBCB',(0,48),(74,48),(86,45),(93,37),(100,34),(100,100),(0,100))
        s.poly('C4CACC',(0,78),(72,78),(91,75),(100,69),(100,100),(0,100))
    return s.im


def _tail(code,colors,starboard=False):
    a,b,_,_=colors
    base={'WE':b,'CI':'CCD6E4','JX':b,'GK':'B0BEC6','MU':_WHITE,'JL':_WHITE}.get(code,a)
    s=_Paint('finR' if starboard else 'fin',base)
    if _mark(code,'tail',colors,starboard,s):return s.im
    if code=='CX':
        s.poly('004653',(0,0),(100,0),(100,100),(0,100))
        _brushwing(s,'EFF2EE',True)
    return s.im


def _title(code,s,colors,starboard=False):
    if code=='CX':
        _cathay_title(s,colors[0])
    elif code in fleet.TITLE_R:
        _mark(code,'title',colors,s,starboard=starboard)
    else:
        _mark(code,'title',colors,s)



def _trim():
    """Rounded pressure window, sunshade, brake hub and running fan detail.

    One shared map, including five glazing states, for all parked jets.
    The outline is mesh geometry so no transparent quads or halo are needed.
    """
    sheet=Image.new('RGB',tuple(k*_SS for k in fleet.TRIM_SIZE),'#78848A')
    def fit(k,img):
        x,y,*_=fleet.RECT[k]
        sheet.paste(img,(_SS*x,_SS*y))

    for i in range(5):
        chart=f'glass{i}'
        s=_Paint(chart,'78848A')
        def curve(col,a,b,r):
            s.d.rounded_rectangle((s.xy(a,b),s.xy(100-a,100-b)),
                                  radius=round(s.w*r*.01),fill='#'+col)
        curve('6D7982',0,0,36)
        curve('AFB8BD',3,2,34)
        curve('26323C',7,5,30)
        curve('101F2B',10,7,28)
        curve(('1B3343','223D50','193345','273D4B','263846')[i],12,9,25)
        s.poly(('315064','405C6D','334F60','344E5B','364B58')[i],
               (13,31),(19,18),(27,13),(40,10),(68,11),(81,17),(87,25),
               (88,45),(70,46),(52,42),(27,39),(13,42))
        s.poly('182C38',(13,69),(27,75),(62,69),(87,58),
               (87,74),(80,83),(66,89),(35,89),(21,83),(13,74))
        s.line('667981',.8,(16,26),(24,17),(39,12))
        s.line('728796',1.4,(25,85),(42,89),(67,88),(78,84))
        if i>=3:
            z=39 if i==3 else 78
            s.poly('9EA8A9',(12,27),(22,16),(34,11),(64,11),(78,15),(87,27),
                   (87,z),(12,z))
            s.line('CED3D1',2.6,(13,z-2),(86,z-2))
            s.line('5B6973',1.6,(41,z-5),(58,z-5))
        fit(chart,s.im)

    for key,n in (('rim',10),('front',8)):
        s=_Paint(key,'22282C')
        # Normalized concentric rings leave a rubber shoulder, embossed
        # sidewall, spun rim and recessed hub. Dark wells surround the axle.
        for r,col in ((49,'24292B'),(46,'20262B'),(42,'242B2F'),(38,'23272D'),
                      (35.5,'1B2126'),(34,'282C30'),(32,'181F24'),(29,'8F9696'),
                      (27,'B7BEC0'),(25,'59676D'),(23,'889496'),(16,'A6B1B2')):
            s.oval(col,50,50,r)
        for j in range(n):
            a=2*pi*j/n
            for r,col,sz in ((20,'C5CFD0',4.1),(19.5,'394547',3.65),
                             (19.2,'20272B',2.49),(13.3,'626F73',1.68),
                             (13.7,'CCD1D2',.82)):
                s.oval(col,50+r*cos(a),50+r*sin(a),sz)
        for r,col in ((10,'B8BCBB'),(8.7,'434E53'),(7,'637075'),
                      (5.8,'899399'),(4.,'9CA6A8')):
            s.oval(col,50,50,r)
        s.line('BCBBB4',.93,(48,13),(48,17))
        s.oval('AD553D',82,36,1.23)
        fit(key,s.im)
    # Long-lens view into a running engine. Low-contrast swept blade traces,
    # a recessed annulus and a narrow inner liner replace stationary spokes.
    for key,n in (('rotor',23),('rotorWide',19)):
        f=_Paint(key,'1B252D')
        pixels=f.im.load()
        for y in range(f.h):
            for x in range(f.w):
                u=(2*x+1)/f.w-1.
                v=(2*y+1)/f.h-1.
                r=hypot(u,v)
                angle=atan2(v,u)
                value=27.+13.*exp(-((r-.51)/.28)**2)+18.*exp(-((r-.968)/.021)**2)
                value+=6.*cos(n*(angle+.435*r*r))*exp(-((r-.68)/.283)**2)
                value+=3.*sin(108.*r)+4.*cos(angle+1.8)
                lum=round(value)
                pixels[x,y]=(lum,lum+9,lum+16)
        fit(key,f.im)
    return sheet.resize(fleet.TRIM_SIZE,Image.Resampling.LANCZOS)


def _undercoat(base,plane,rect,name):
    """Sample the same waterline as the loft across each inset chart.

    The outer skin follows the horizontal cheatline over the curved nose.
    Logos still use side elevation. Resample the background between the
    same rings so the small panel behind a logo cannot show as a rectangle.
    """
    u0,v0,u1,v1=rect
    left,top,right,bottom=fleet.RECT[name]
    w,h=(right+1-left)*_SS,(bottom+1-top)*_SS
    sx,sy=base.size
    L=plane.t.length
    def edge(x):
        u=u0+(u1-u0)*x/w
        start,gain=plane.waterline(u*L)
        return u*sx,(start+v0*gain)*sy,u*sx,(start+v1*gain)*sy
    stops={0,w}
    if u0*L<plane.nose:
        stops.update(round(w*(q*plane.nose/L-u0)/(u1-u0))
                     for q,*_ in plane.profile if u0*L<q*plane.nose<u1*L)
    stops=sorted(stops)
    mesh=[]
    for a,b in zip(stops,stops[1:]):
        r=edge(b)
        mesh.append(((a,0,b,h),(*edge(a),*r[2:],*r[:2])))
    return base.transform((w,h),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)


def _vehicle(row):
    code=row[0][:2]
    colors=fleet.COLORS[code]
    engine=colors[2]
    size=fleet.tile_size(code)
    paint=Image.new('RGB',tuple(e*_SS for e in size),'#'+_WHITE)
    used={}

    def insert(name,src):
        # A little edge extrusion protects the smaller subcharts all the way
        # down the mip chain. Chart slots are reused between, never within,
        # aircraft. Check the actual inserts including both edge gutters.
        x,y,right,bottom=fleet.RECT[name]
        if not (0<=x<=right<size[0] and 0<=y<=bottom<size[1]):
            raise ValueError((code,name,'outside tile',size))
        if src.size!=((right-x+1)*_SS,(bottom-y+1)*_SS):
            raise ValueError((code,name,'wrong chart dimensions',src.size))
        for other,(l,t,r,b) in used.items():
            if not (right+10<l or x>r+10 or bottom+10<t or y>b+10):
                raise ValueError((code,name,other,'overlapping chart gutters'))
        used[name]=fleet.RECT[name]
        x*=_SS
        y*=_SS
        w,h=src.size
        g=5*_SS
        frame=Image.new('RGB',(w+g*2,h+g*2))
        frame.paste(src,(g,g))
        for i in (0,1):
            strip=src.crop(((w-1)*i,0,(w-1)*i+1,h))
            frame.paste(strip.resize((g,h)),((w+g)*i,g))
        for i in (0,1):
            j=g+i*(h-1)
            strip=frame.crop((0,j,w+2*g,j+1))
            frame.paste(strip.resize((w+2*g,g)),(0,i*(h+g)))
        paint.paste(frame,(x-g,y-g))

    base=_skin(code,colors)
    plane=fleet._Airplane(row,(0.,0.,0.),row in fleet._TRAFFIC)
    for section,chart in fleet.legends(row).items():
        charts=fleet.chart_names(code,section)
        crop=_undercoat(base,plane,chart,charts[0])
        for starboard,name in enumerate(charts):
            s=_Paint(name,crop)
            if section=='title':
                _title(code,s,colors,bool(starboard))
            elif section=='reg':
                ink=_WHITE if code in ('VJ','VN') else '283139' if code=='ZE' else _BLACK
                s.type(row[2],ink,(4,9,96,87),'reg')
            elif section=='carbon':
                if not _mark(code,'carbon',colors,s):
                    s.type('1000','3C4144',(1,5,98,95),'slant')
            elif section=='aft' and code=='WE':
                s.type('A WINIX COMPANY',_INK,(3,12,94,90),'reg')
            elif section=='emblem' and code=='CX':
                _brushwing(s,colors[0],False)
            elif section=='anniversary':
                _cathay_anniversary(s,colors[0],bool(starboard))
            elif section in ('side','emblem'):
                _mark(code,'side',colors,bool(starboard),s)
            elif section=='flag':
                _mark(code,'flag',colors,s)
            elif section=='type_mark':
                if code in ('JL','VN'):
                    _mark(code,'type_mark',colors,s,starboard=bool(starboard))
                else:
                    _mark(code,'type_mark',colors,s)
            insert(name,s.im)
    # The physical window inserts have the same range as the shell.
    # A second row of dots here would alias at the tower and double the
    # windows on the moving aircraft, particularly across long titles.
    insert('skin',base)
    insert('fin',_tail(code,colors))
    insert('finR',_tail(code,colors,starboard=True))
    if code in fleet.WINGLETS:
        key=fleet.WINGLETS[code]
        for starboard in ((False,) if code in fleet.SAME_TIP else (False,True)):
            name=key+('R' if starboard else '')
            s=_Paint(name,colors[3])
            _mark(code,'wingtip',colors,starboard,s)
            insert(name,s.im)
    wing=_Paint('wing','A2ADB2')
    wing.type(row[2],'2E3B43',(12,27,88,70),'reg')
    insert('wing',wing.im)
    if code!='WE':
        s=_Paint('aft','B2BEC1')
        ident=row[2]
        number=ident[2:] if ident.startswith('HL') else ident[-2:] if code=='CX' else ident[-3:]
        s.type(number,_INK,(13,7,87,91),'reg')
        insert('aft',s.im)
    engines=('engine',fleet.ENGINE_R[code]) if code in fleet.ENGINE_R else ('engine',)
    for name in engines:
        s=_Paint(name,engine)
        if code in fleet.ENGINE_R:
            _mark(code,'engine',colors,s,starboard=name!='engine')
        elif code=='CX':
            # Small Rolls-Royce plaque on the Trent, no large brushwing.
            s.poly('3D515D',(33,37),(43,37),(43,63),(33,63))
            s.type('RR','BCC9CB',(34,42,42,58),'serif')
        else:
            _mark(code,'engine',colors,s)
        insert(name,s.im)
    # A narrow field of view from the tower resolves small markings from
    # across the runway. Twice the linear resolution on every flying jet,
    # including the Jin Air livery shared with the gate.
    if code in fleet.TOWER:
        size=tuple(2*k for k in size)
    return paint.resize(size,Image.Resampling.LANCZOS)



def signs():
    return {'paint_fleet_'+k:_vehicle(row) for k,row in fleet.paint_rows().items()} | {
        fleet.TRIM[5:]:_trim()
    }

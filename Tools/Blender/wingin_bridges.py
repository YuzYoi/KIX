"""Walkable L1 to international arrivals connections, in Blender metres.

Nomura, Kansai International Airport Co., "旅客搭乗橋設備", Airport Review
90 (1994), pp.152–153, figs.2–3. The sections show rotunda/drive column,
telescoping sleeves, cab and hood. Clear inside widths marked 2,600 mm
(fixed gallery) and 1,320 mm (PBB).
https://archiveservier-airportreview-s3.s3-ap-northeast-1.amazonaws.com/target/target4/1994%E5%B9%B490%E5%8F%B7/1994%E5%B9%B4_090%E5%8F%B7_%E3%80%8C%E6%97%85%E5%AE%A2%E6%90%AD%E4%B9%97%E6%A9%8B%E8%A8%AD%E5%82%99%E3%80%8D.pdf#page=2
References/03_Renovation/Obayashi/07_obayashi08.jpg (gate 18) and
02_obayashi02.jpg: glazed side, blue kick plate, yellow handrail, white
round house, green cladding, external stairs. See also gate_layout.py.

Fixed gallery glazing and telescoping sleeves have separate evidence.
ShinMaywa's order for 70 glass KIX tunnels was an installation plan.
The operator reports 13 renewals in FY2024 and planned nine in FY2025.
North stand 2 is pictured in 2021, outside this set of occupied stands.
The older enclosed sleeve is retained pending stand-specific evidence.
https://www.shinmaywa.co.jp/products/paxway/news/20180205_01.html
https://www.kansai-airports.co.jp/wp-content/themes/kap-corporate/assets/document/report_kixitm_2024.pdf
https://www.kansai-airports.co.jp/wp-content/themes/kap-corporate/assets/document/plan_kixitm_2025.pdf
https://ameblo.jp/jyotaki-2077/entry-12898639789.html

The drawing shows two arms. This scene fits one connected arm per occupied
rear stand. Grades, finishes, controls, light spacing and threshold details
are estimates to suit the project's parked fleet and 2F wall. The route
begins outside the closed L1 door. Preserving the existing rotunda at
G + 5.41 m gives the steepest short telescoping run a rise/run of 0.2023.
This fit to the parked fleet is not a surveyed or accessible-route grade.
"""
from math import asin, atan2, ceil, cos, hypot, pi, sin, sqrt

import jetways as j
import kit
from kit import batch, beam, box, quad


GATES = (1, 3, 4, 5, 35, 36)
WALL = 79.72
LINK = 1.30
TUBE = .66
BOOT = 1.067
ROOT_R = 1.893
CAB_R = 1.487
FLOOR = 'floor:848887'
LINING = 'wall:E3E3DC'
LAMP = 'light:FFF5DE'


def _chord(r, half):
    return sqrt(r*r-half*half)


def _angle(direction):
    return atan2(direction[1],direction[0])


def _ring(center, radius, ports):
    """CCW arcs cut at the actual width of each passage, flat across its sill."""
    x,y,z=center
    cuts=sorted((a-asin(w/radius),a+asin(w/radius)) for a,w in ports)
    arcs=[]
    for (_,lo),(hi,_) in zip(cuts,cuts[1:]+[cuts[0]]):
        if hi<lo:hi+=2*pi
        n=ceil((hi-lo)*radius/.394)
        arcs.append([(x+radius*cos(lo+(hi-lo)*i/n),
                      y+radius*sin(lo+(hi-lo)*i/n),z) for i in range(n+1)])
    return arcs


def _height(p,z):
    return p[0],p[1],p[2]+z


class _Bridge:
    def __init__(self,g,door):
        self.g,self.door=g,door
        self.wall=(g.x,WALL,j.F)
        self.root=self.world((j.ROOT_X,j.ROOT_Y,j.ROOT_Z))
        self.pod=self.hood(j.POD)
        self.lead=j._link(g)[0].lead
        self.bend=(g.x,WALL-self.lead,j.F)
        axis=j._Span(self.bend,self.root)
        self.axis=axis
        # Local trim is horizontal at both ends. This replaces the 204 mm
        # depressed visual sill on the older exterior-only bridge.
        x,y,_=axis.at(0,1.25 if self.lead else 2.32,0)
        u,v,_=axis.at(0,axis.length-_chord(ROOT_R,LINK),0)
        self.link=j._Span((x,y,j.F),(u,v,j.ROOT_Z))
        axis=j._Span(self.root,self.pod)
        x,y,_=axis.at(0,_chord(ROOT_R,TUBE),0)
        u,v,_=axis.at(0,axis.length-_chord(CAB_R,TUBE),0)
        self.arm=j._Span((x,y,j.ROOT_Z),(u,v,door[2]))
        self.head=_angle(kit.sub(self.root,self.pod))
        self.cab=_ring(self.pod,CAB_R,((self.head,TUBE),(g.stand_heading+pi,BOOT)))
        self.rot=_ring(self.root,ROOT_R,((self.head+pi,TUBE),
                                        (_angle(kit.sub(self.bend,self.root)),LINK)))

    def world(self,xyz):
        x,y,z=xyz
        return (*self.g.aircraft(x,y-self.g.template_y),z)

    def hood(self,out,side=0):
        x,y,z=self.door
        return self.world((x+out,y+side,z))

    def sections(self,u,z):
        """Continuous cross-sections with a 2.50 m clear gate opening.

        Only 36 has a 1.92 m square run before turning. Its cut bisects
        the angle between the two runs, including the handrail elbows.
        """
        pts=[(self.g.x-u,WALL,j.F+z)]
        if self.lead:
            x,y,_=self.axis.at(u,-u*self.axis.dx/(1.-self.axis.dy),0)
            pts.append((x,y,j.F+z))
        return pts+[self.link.at(u,s,z) for s in (0,self.link.length)]


def points(g,door):
    """Centreline in walking order. Heights are feet, never eye heights."""
    if g.number not in GATES:return []
    b=_Bridge(g,door)
    return [b.hood(.75),b.pod,b.arm.at(0,b.arm.length,0),b.arm.a,b.root,
            b.link.at(0,b.link.length,0),b.link.a]+([b.bend] if b.lead else [])+[b.wall]


def _edge(point,dx,dy):
    """Inward face of a solid with outward unit normal (dx,dy).

    World samples the edge of a 250 mm disc in eight directions on
    stitched flats. Allow for its loss of support between sample rays.
    """
    u,v=abs(dx),abs(dy)
    margin=.25*(1-max(u,v,(u+v)/sqrt(2)))+.001
    return dx,dy,point[0]*dx+point[1]*dy-margin


def _wall(a,c,inside):
    x,y=c[1]-a[1],a[0]-c[0]
    length=hypot(x,y)
    if x*(inside[0]-a[0])+y*(inside[1]-a[1])>0:length=-length
    return _edge(a,x/length,y/length)


def _landing(polygon,walls=(),pitch=.06):
    """Axis-aligned floor strips over a flat convex landing only.

    Keep the whole slice across an open threshold for disc support.
    At a solid wall, intersect both edges of the slice with its inside
    face so no corner of an axis-aligned strip sticks out into the wall.
    """
    z=polygon[0][2]
    lo=min(p[1] for p in polygon)
    hi=max(p[1] for p in polygon)
    limits=[]
    for dx,dy,d in walls:
        if abs(dx)>1e-8:limits.append((dx,dy,d))
        elif dy>0:hi=min(hi,d/dy)
        else:lo=max(lo,d/dy)
    n=ceil((hi-lo)/pitch)
    ys=[lo+(hi-lo)*i/n for i in range(n+1)]
    for a,b in zip(ys,ys[1:]):
        xs=[x for x,y,_ in polygon if a<=y<=b]
        for (x,y,_),(u,v,_) in zip(polygon,polygon[1:]+polygon[:1]):
            if y==v:continue
            for h in (a,b):
                if min(y,v)<h<max(y,v):xs.append(x+(u-x)*(h-y)/(v-y))
        if not xs:continue
        left,right=min(xs),max(xs)
        for dx,dy,d in limits:
            x=(d-max(a*dy,b*dy))/dx
            if dx>0:right=min(right,x)
            else:left=max(left,x)
        if right>left:kit.walk(left,a,right,b,z)


def _slope(span,width):
    a,b=span.a,span.at(0,span.length,0)
    kit.ramp(*a,*b,width)


def _post(point,w,d):
    x,y,z=point
    kit.block(x-w/2,y-d/2,x+w/2,y+d/2,z)


def _cab_window(a,c,center,heading):
    angle=(atan2(a[1]+c[1]-2*center[1],a[0]+c[0]-2*center[0])-heading)%(2*pi)
    return .54<angle<2.34


def _turn_floor(center,arcs,limits,cab_heading=None):
    walls=[]
    for arc in arcs:
        for a,c in zip(arc,arc[1:]):
            walls.append(_wall(a,c,center))
            if cab_heading is not None and _cab_window(a,c,center,cab_heading):
                _post(a,.041,.041)
        # The portal uprights and fluted cladding protrude through the
        # circular wall. Mirror the actual vertical profiles in _turn.
        for p in (arc[0],arc[-1]):_post(p,.061,.065)
        if cab_heading is None:
            for p in arc[1:-1]:_post(p,.043,.058)
    for angle,reach in limits:
        dx,dy=cos(angle),sin(angle)
        p=center[0]+reach*dx,center[1]+reach*dy
        walls.append(_edge(p,dx,dy))
    _landing(sum(arcs,[]),walls)


def _service_yaw(b):
    if b.g.number in (35,36):
        return atan2(b.link.dx+b.arm.dx,-b.link.dy-b.arm.dy)
    return 0.


def _collision(b):
    a=b.g.stand_heading
    _turn_floor(b.pod,b.cab,((a,1.261-.061/2),(a+pi/2,1.361-.213/2)),a)
    _turn_floor(b.root,b.rot,((b.g.heading+_service_yaw(b),1.907-.21/2),))
    for side in (-1,1):
        # At each end the shoulder can round the jamb from the level
        # turntable. Include the full grip end face in that approach.
        for s in (0,b.arm.length):_post(b.arm.at(side*.633,s,0),.048,.048)
        for p in b.sections(side*1.105,0)[1:]:_post(p,.05,.05)
    end=j.POD-_chord(CAB_R,BOOT)
    # Stop before the modelled fuselage. The 250 mm walking disc itself
    # keeps the eye back from the door trim and the folded rubber boot.
    _landing([b.hood(v,u) for v,u in ((.28,-.50),(end,-.92),(end,.92),(.28,.50))])
    lo,hi=(b.sections(s*1.08,0)[:-1] for s in (-1,1))
    for a,c,d,e in zip(lo,lo[1:],hi,hi[1:]):
        # Finer cuts on the oblique wall returns preserve both walking
        # lanes through the sharp bend at 35 without cutting into the rail.
        _landing([a,c,e,d],(_wall(a,c,d),_wall(d,e,a)),pitch=.03 if a[0]!=c[0] else .06)
    # The 1.32 m tunnel lining carries grab rails, joint trims and
    # rotating jambs. Keep a 1.194 m unobstructed width between them.
    _slope(b.arm,1.194)
    _slope(b.link,2.16)


def _surface(p,q,mat,flip=False):
    for i in range(len(p)-1):
        face=(p[i],q[i],q[i+1],p[i+1])
        quad(*face[::-1 if flip else 1],mat)


def _profile(b,edges,closed=False,flip=False):
    """Run a folded profile down the gallery without transverse end caps."""
    sections=[b.sections(u,h) for u,h,_ in edges]
    if closed:sections.append(sections[0])
    for p,q,(_,_,mat) in zip(sections,sections[1:],edges):
        _surface(p,q,mat,flip)


def _gallery(b):
    p,L=b.link.at,b.link.length
    # Folded metal undertray, storm rails, rain cap and interior ceiling.
    _profile(b,((-1.30,0,j.IRON),(-1.30,-.502,j.FRAME),
                (1.30,-.502,j.IRON),(1.30,0,FLOOR)),True,True)
    _profile(b,((-1.33,2.483,j.IRON),(-1.33,2.805,j.ZINC),(-1.366,2.805,j.ZINC),
                (-1.366,2.912,j.ZINC),(1.366,2.912,j.ZINC),(1.366,2.805,j.ZINC),
                (1.33,2.805,j.IRON),(1.33,2.483,LINING)),True)
    for side in (-1,1):
        def profile(rows,closed=False,reverse=False):
            _profile(b,[(u*side,h,c) for u,h,c in rows],closed,reverse!=(side<0))
        profile(((1.304,-.47,j.IRON),(1.304,.495,j.STEEL),(1.304,.516,j.BLUE),
                 (1.304,.804,j.STEEL),(1.25,.804,j.BLUE),(1.25,.50,j.PANEL),
                 (1.25,.089,j.FRAME),(1.25,0,j.FRAME),(1.30,0,j.IRON)),True,True)
        profile(((1.30,.804,j.GLASS),(1.30,2.483,None)))
        profile(((1.25,2.23,j.STEEL),(1.25,2.285,j.RAIL),
                 (1.30,2.285,j.IRON),(1.30,2.23,j.RAIL)),True)
        # Continuous yellow handrail with a sill bracket at alternate bays.
        handrail=((1.080,1.073,'D6B038'),(1.080,1.117,'EBC357'),
                  (1.130,1.117,'D6B038'),(1.130,1.073,'AF852B'))
        profile(handrail,True)
        for end in (0,-1):
            cap=[b.sections(u*side,h)[end] for u,h,_ in handrail]
            quad(*cap[::side if end else -side],'BE9331')
        start=b.sections(side*1.30,.50)
        hold=b.sections(side*1.105,1.083)
        sill=b.sections(side*1.253,.788)
        for a,c,ha,hc,sa,sc in zip(start,start[1:],hold,hold[1:],sill,sill[1:]):
            bays=max(1,round(hypot(c[0]-a[0],c[1]-a[1])/1.45))
            for i in range(bays):
                # The first upright and its handrail bracket belong fully
                # on this side of the adapter's 79.72 m cut.
                t=.061/(a[1]-c[1]) if i==0 and a[1]==WALL else i/bays
                def interp(u,v):
                    return kit.add(u,kit.mul(kit.sub(v,u),t))
                foot=interp(a,c)
                j._rail(foot,_height(foot,2.),.075,.071,j.IRON)
                if i%2==0:j._rail(interp(sa,sc),interp(ha,hc),.037,.033,j.STEEL)
        j._rail(sill[-1],hold[-1],.037,.033,j.STEEL)
        for u,h,w,d,mat in ((1.234,-.533,.118,.11,j.IRON),(.98,-.537,.108,.112,j.RAIL)):
            b.link.strip(0,L,side*u,h,w,d,mat)
    for i in range(ceil(L/1.88)):
        s=(i+.5)*L/ceil(L/1.88)
        j._rail(p(-1.255,s,-.608),p(1.255,s,-.608),.082,.087,j.FRAME)
        j._rail(p(-1.303,s,2.916),p(1.303,s,2.916),.038,.024,j.RAIL)
    if b.axis.length>32:
        s=.59*b.axis.length-hypot(b.link.a[0]-b.bend[0],b.link.a[1]-b.bend[1])
        x,y,top=p(0,s,-.5)
        if y<64.:
            j._drum(x,y,j.G,.84,.23,j.IRON,12,bottom=False)
            j._drum(x,y,j.G+.22,.37,top-j.G-.46,j.STEEL,12,bottom=False,top=False)
            beam(p(-1.27,s,-.642),p(1.27,s,-.642),.63,.31,j.FRAME)


def _turn(b,cab):
    """Clip the drum to the two door chords, including its floor/soffit."""
    arcs=b.cab if cab else b.rot
    x,y,z=b.pod if cab else b.root
    ceiling=2.49 if cab else 2.908
    base=-.48 if cab else -.577
    ring=sum(arcs,[])
    face=tuple(range(len(ring)))
    for level,col,order in ((base,j.FRAME,-1),(0,FLOOR,1)):
        kit.cur.add([_height(p,level) for p in ring],[face[::order]],col)
    # The circular roof underside also closes the little eaves outside
    # the clipped wall arcs. Use a single face across both regions.
    r=1.529 if cab else 1.948
    rim=[(x+r*cos(i*pi/12),y+r*sin(i*pi/12),z+ceiling) for i in range(24)]
    kit.cur.add(rim,[tuple(range(23,-1,-1))],LINING)
    ca,sa=cos(b.g.stand_heading),sin(b.g.stand_heading)
    def lateral(p):
        return ca*(p[1]-y)-sa*(p[0]-x)
    for arc,next_arc in zip(arcs,arcs[1:]+arcs[:1]):
        def skin(a,c,lo,hi,mat):
            quad(_height(a,lo),_height(c,lo),_height(c,hi),_height(a,hi),mat)
        for a,c in zip(arc,arc[1:]):
            skin(a,c,base,-.074,j.IRON)
            skin(a,c,-.074,.098,j.STEEL)
            if cab and _cab_window(a,c,b.pod,b.g.stand_heading):
                skin(a,c,.098,.9,j.WHITE)
                skin(a,c,.9,1.018,j.FRAME)
                skin(a,c,1.018,2.085,j.GLASS)
                skin(a,c,2.085,2.157,j.FRAME)
                skin(a,c,2.157,ceiling,j.WHITE)
                j._rail(_height(a,1.),_height(a,2.098),.041,.041,j.STEEL)
            elif cab and lateral(a)<.313 and lateral(c)>-.313 and lateral(a)<lateral(c):
                # Cut the near arc where the service door passes through
                # the drum. The far arc has the opposite winding.
                low,high=lateral(a),lateral(c)
                def at(u):
                    return kit.add(a,kit.mul(kit.sub(c,a),(u-low)/(high-low)))
                left=at(-.313) if low<-.313 else a
                right=at(.313) if high>.313 else c
                skin(a,c,.098,.985,j.WHITE)
                skin(a,c,1.812,ceiling,j.WHITE)
                if low<-.313:skin(a,left,.985,1.812,j.WHITE)
                if high>.313:skin(right,c,.985,1.812,j.WHITE)
            else:
                skin(a,c,.098,ceiling,j.WHITE)
                if not cab:
                    j._rail(_height(a,.022),_height(a,ceiling),.043,.058,j.ZINC)
        # The lower tunnel linings stop at the circular landing. Return
        # covers fill above/below the apertures only, including the jambs.
        a,c=arc[-1],next_arc[0]
        width=hypot(a[0]-c[0],a[1]-c[1])
        top=2.483 if width>2.5 else 2.226
        hood=2.<width<2.5
        skin(a,c,2.458 if hood else top,ceiling,j.WHITE)
        skin(a,c,base,-.388 if hood else 0,j.IRON)
        for v in (a,c):
            j._rail(v,_height(v,top),.061,.065,j.STEEL)
    if cab:
        j._drum(x,y,z+ceiling,1.529,.113,j.IRON,24,top=False,bottom=False)
        j._drum(x,y,z+2.603,1.558,.125,j.ZINC,bottom=False)
    else:
        j._drum(x,y,j.G,.68,.212,j.IRON,12,bottom=False)
        j._drum(x,y,j.G+.208,.416,z-j.G-.731,j.STEEL,12,bottom=False,top=False)
        j._drum(x,y,z-.796,.763,.293,j.FRAME,12,top=False)
        j._drum(x,y,z-.826,.842,.118,j.ZINC,12)
        j._drum(x,y,z+ceiling,1.948,.119,j.SEAL,24,bottom=False,top=False)
        j._drum(x,y,z+3.027,2.014,.104,j.ZINC,24,bottom=False)


def _weather_return(door,gate):
    """Seal the two upper corners between the curved hood and square frame.

    Extract the inboard lip from the same hood, so both canopy heights
    follow the parked aircraft. Only this ring ends 1.21 m from the sill.
    """
    first=len(kit.cur.v)
    j._seal(door,gate)
    dx,y,z=door
    x=dx+1.21
    rim={p for p in kit.cur.v[first:] if abs(p[0]-x)<1.e-6}
    apex=max(rim,key=lambda p:p[2])
    assert len(rim)>10 and abs(apex[1]-y)<1.e-6
    corners=[]
    for side in (-1,1):
        arc=sorted((p for p in rim if side*(p[1]-y)>=0),key=lambda p:p[2])
        corner=(x+.041,y+side*1.095,z+2.254)
        corners.append(corner)
        foot=(corner[0],corner[1],arc[0][2])
        for a,c in zip([foot]+arc,arc):
            kit.tri(*(a,c,corner)[::side],j.SEAL)
    kit.tri(apex,*corners,j.SEAL)


def _service_leaf(x,y,z):
    """Hollow pressed door. Preserve the external dimensions of
    jetways._service_door, including its 548 x 754 mm vision panel.
    The reveal and frame depths here are visual estimates.
    """
    def ring(d,w,lo,hi):
        return [(x+d,y+u,z+h) for u,h in ((-w,lo),(w,lo),(w,hi),(-w,hi))]
    last=inside=ring(1.268,.274,1.018,1.772)
    def land(q,mat):
        nonlocal last
        for i in range(4):
            quad(last[i-1],last[i],q[i],q[i-1],mat)
        last=q
    # Walk right around the section, from the inner glazing bead to
    # the outer skin, then back through the four sides of the opening.
    for d,w,lo,hi,col in (
            (1.268,.318,.975,1.821,j.FRAME),
            (1.294,.318,.975,1.821,j.RAIL),
            (1.294,.432,.046,2.079,j.WHITE),
            (1.307,.432,.046,2.079,j.FRAME),
            (1.307,.459,.011,2.111,j.SEAL),
            (1.322,.459,.011,2.111,j.IRON),
            (1.322,.515,.004,2.154,j.STEEL),
            (1.532,.515,.004,2.154,j.STEEL),
            (1.532,.447,.008,2.095,j.STEEL),
            (1.555,.447,.008,2.095,j.IRON),
            (1.555,.318,.975,1.821,j.WHITE),
            (1.571,.318,.975,1.821,j.FRAME),
            (1.571,.274,1.018,1.772,j.FRAME)):
        land(ring(d,w,lo,hi),col)
    land(inside,j.IRON)


def _service(b,detail):
    """Keep the original apron hardware in the desk and stand frames."""
    mesh=kit.cur
    first=len(mesh.v)
    x,y,z=j._link(b.g)[1]
    if not detail:
        box((x+2.412,y,z-.102),(1.426,1.478,.204),j.IRON)
        box((x+2.548,y-.726,z+1.018),(1.049,.048,.05),j.ZINC)
        box((x+3.096,y,z+1.018),(.047,1.478,.05),j.ZINC)
        for v in (-.71,.71):
            box((x+3.093,y+v,z+.51),(.049,.049,1.032),j.STEEL)
    else:
        for s in (-1,1):
            beam((x+.287,y+s*.212,z-1.63),(x+2.966,y+s*.621,z-.166),.086,.12,j.IRON)
        box((x+3.096,y,z+.529),(.029,1.448,.032),j.STEEL)
        box((x+2.561,y-.729,z+.529),(1.063,.033,.033),j.STEEL)
    j._service_door(x+1.907,y,z,detail)
    j._stairs(x+2.618,y+.739,z,.951,5.854,detail)
    b.g.place(mesh,first,origin=(0.,108.27))
    a=_service_yaw(b)
    if a:
        # At the southern fan the desk-normal catwalk would run through
        # the gallery. Clock the complete door/landing/stair assembly
        # about its pivot, midway between the two tunnel normals.
        co,si=cos(a),sin(a)
        rx,ry,_=b.root
        mesh.v[first:]=[(rx+(x-rx)*co-(y-ry)*si,ry+(x-rx)*si+(y-ry)*co,z)
                        for x,y,z in mesh.v[first:]]

    first=len(mesh.v)
    dx,y,z=b.door
    x=dx+j.POD
    if not detail:
        _weather_return(b.door,b.g.number)
        # Rigid open throat around the inboard edge of the rubber hood.
        end=x-_chord(CAB_R,BOOT)
        lo=dx+1.21
        mid=(lo+end)*.5
        box((mid,y,z-.194),(end-lo,2.293,.388),j.FRAME)
        box((mid,y,z+2.342),(end-lo,2.293,.232),j.PANEL)
        for k in (-1,1):
            box((mid,y+k*1.107,z+1.113),(end-lo,.08,2.226),j.PANEL)
            box((lo,y+k*1.121,z+1.062),(.139,.093,2.631),j.IRON)
        box((lo,y,z+2.316),(.139,2.337,.18),j.IRON)
        box((x+1.883,y,z-.081),(1.207,1.382,.162),j.STEEL)
        box((x+2.445,y,z+.994),(.047,1.381,.048),j.ZINC)
        box((x+1.948,y-.669,z+.994),(1.037,.046,.047),j.ZINC)
        for k in (-1,1):
            box((x+2.441,y+k*.666,z+.493),(.044,.044,1.01),j.STEEL)
        box((x-.226,y-.018,z+2.886),(1.217,.972,.316),j.WHITE)
        _service_leaf(x,y,z)
    else:
        start=len(mesh.m)
        j._cab((x,y,z),True)
        # Only the aircraft-end hatch is glazed through. Its normal
        # exterior-only proxy already puts a quad over this aperture.
        for i in range(start,len(mesh.m)):
            if mesh.m[i]=='384E5C':mesh.m[i]=j.GLASS
    j._stairs(x+2.043,y+.691,z,.782,(z-j.G)*1.029,detail)
    b.g.place(mesh,first,aircraft=True,origin=(0.,b.g.template_y))


def _sleeves(b,detail):
    # jetways._telescope locates its outside sleeve edges 1.156 and .986 m
    # from the endpoints. Place those edges exactly on the two door chords.
    line=b.arm
    arm=j._Span(line.at(0,-1.156,0),line.at(0,line.length+.986,0))
    j._bogie(arm,detail)
    if detail:
        j._telescope(arm,True)
        return
    p,L=line.at,line.length
    stops=(0,(L-7.17)*.516,L-7.17,L)
    for i,(a,c) in enumerate(zip(stops,stops[1:])):
        r,top=1.158+i*.074,2.523+i*.087
        j._jacket(line,a,c,r,top,False)
        for side in (-1,1):
            line.strip(a,c,side*(r-.033),-.422,.181,.196,j.IRON)
            line.strip(a,c,side*(r-.004),top-.074,.104,.131,j.WHITE)
            if i==2:
                line.strip(a+.395,c-.453,side*(r+.019),1.328,.044,2.378,j.GREEN)
            if i:beam(p(side*r,a,.006),p(side*r,a,top),.146,.184,j.ZINC)
        if i:
            beam(p(-r-.071,a,top),p(r+.071,a,top),.185,.171,j.ZINC)
            beam(p(-r-.069,a,-.348),p(r+.069,a,-.348),.19,.335,j.STEEL)
    # Open reveals instead of the opaque end plate on the sight model.
    for s,r,top in ((0,1.158,2.523),(L,1.306,2.697)):
        def panel(u,v,h,k):
            quad(p(u,s,h),p(v,s,h),p(v,s,k),p(u,s,k),j.STEEL)
        for side in (-1,1):
            panel(side*TUBE,side*r,-.35,top-.085)
        # The lintel and the sill are already part of the landing drum.


def _controls(b):
    """Inner face of the service hatch and controls under the cab light."""
    first=len(kit.cur.v)
    dx,y,z=b.door
    x=dx+j.POD
    box((x+1.289,y,z+.182),(.012,.837,.245),j.STEEL)
    box((x+1.266,y-.295,z+.878),(.061,.186,.042),j.RAIL)
    for v in (.262,1.852):
        box((x+1.292,y+.437,z+v),(.052,.05,.132),j.STEEL)
    # Restrained colour on an unlit drive control panel. The control
    # layout and sill depth are estimates.
    box((x,y+1.366,z+.821),(.648,.201,.331),j.STEEL)
    box((x,y+1.361,z+.994),(.672,.213,.035),j.FRAME)
    box((x-.093,y+1.392,z+1.124),(.324,.079,.237),j.IRON)
    box((x-.093,y+1.348,z+1.124),(.277,.016,.19),'263C46')
    for u,ink in ((.146,'557769'),(.212,'B89253'),(.278,'A94936')):
        box((x+u,y+1.31,z+1.024),(.045,.048,.032),ink)
    kit.tube((x-.26,y+1.317,z+1.007),(x-.26,y+1.31,z+1.118),.012,j.RAIL,6)
    box((x-.26,y+1.309,z+1.119),(.049,.05,.045),j.TYRE)
    b.g.place(kit.cur,first,aircraft=True,origin=(0.,b.g.template_y))


def _lining(b):
    _controls(b)
    line=b.arm
    p,L=line.at,line.length
    # Straight non-slip liner inside the concentric steel jackets. The
    # expansion plates are flush with the walking surface to within 4 mm.
    quad(p(-TUBE,0,0),p(TUBE,0,0),p(TUBE,L,0),p(-TUBE,L,0),FLOOR)
    quad(p(TUBE,0,2.226),p(-TUBE,0,2.226),p(-TUBE,L,2.226),p(TUBE,L,2.226),LINING)
    for side in (-1,1):
        u=side*TUBE
        for lo,hi,col in ((0,.104,j.FRAME),(.104,.308,'9AA2A5'),(.308,2.226,LINING)):
            face=p(u,0,lo),p(u,L,lo),p(u,L,hi),p(u,0,hi)
            quad(*face[::-side],col)
        line.strip(0,L,side*.633,.978,.046,.054,j.RAIL)
        line.strip(0,L,side*.634,2.197,.054,.058,j.PANEL)
    for s in ((L-7.17)*.516,L-7.17):
        for side in (-1,1):
            u=side*.641
            line.strip(s-.04,s+.04,u,1.1025,.04,2.197,j.STEEL)
        j._rail(p(-TUBE,s,2.201),p(TUBE,s,2.201),.083,.054,j.STEEL)
        for a,c,mat in ((-.102,-.032,j.STEEL),(-.032,.032,j.SEAL),(.032,.102,j.RAIL)):
            quad(p(-TUBE,s+a,.004),p(TUBE,s+a,.004),p(TUBE,s+c,.004),p(-TUBE,s+c,.004),mat)
    for i in range(1,round(L/1.28)):
        s=L*i/round(L/1.28)
        for side in (-1,1):
            u=.657*side
            quad(p(u,s-.007,.308),p(u,s+.007,.308),p(u,s+.007,2.178),
                 p(u,s-.007,2.178),'A4A8A4')


def _lights(b):
    for span,top,width,pitch in ((b.link,2.483,1.57,1.88),(b.arm,2.226,.718,1.97)):
        p=span.at
        count=ceil(span.length/pitch)
        for i in range(count):
            s=span.length*(i+.5)/count
            span.strip(s-.086,s+.086,0,top-.017,width+.058,.039,j.IRON)
            h=top-.043
            quad(p(-width*.5,s-.057,h),p(-width*.5,s+.057,h),
                 p(width*.5,s+.057,h),p(width*.5,s-.057,h),LAMP)
    for center,h in ((b.root,2.908),(b.pod,2.49)):
        x,y,z=center
        box((x,y,z+h-.021),(.752,.368,.047),j.IRON)
        box((x,y,z+h-.044),(.693,.301,.024),LAMP,caps=(True,False))


def boarding_bridge(g,door):
    """Take over the six parked rear links. jetways._numbers still owns signs."""
    if g.number not in GATES:return False
    b=_Bridge(g,door)
    # Retain the shell's original visibility class for the tower and apron.
    key=j.PREFIX+f'fixed{g.number}_r180'
    batch(key,279)
    _gallery(b)
    _turn(b,False)
    _turn(b,True)
    _sleeves(b,False)
    _service(b,False)
    batch(key+'.close',48)
    _sleeves(b,True)
    _service(b,True)
    batch(f'wingin.bridge.{g.number}',72)
    _lining(b)
    batch(f'wingin.lights.bridge.{g.number}',80)
    _lights(b)
    _collision(b)
    return True

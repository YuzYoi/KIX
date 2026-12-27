"""Absolute KIX gate and stop positions, in Blender metres.

X grows southwest. Y points to runway A. The original painted cabin faces
-Y and the boarding desk looks out +Y. Angles here rotate counter-clockwise
in plan, while the walk camera measures yaw clockwise from +Y.

The 2025 apron chart, GSI seamlessphoto and GSI vector building outlines
(57387–57389 / 26082–26085 at z16) guide bridge sequence and spacing.
https://maps.gsi.go.jp/development/vt.html
https://www.portalpasha.ru/charts/filecharts/Japan/RJBB.pdf#page=43
https://maps.gsi.go.jp/#18/34.4340/135.2440/&ls=seamlessphoto
https://www.kansai-airport.or.jp/faq/651
https://www.kansai-airport.or.jp/faq/656
Desk centres fit the 14.4 m structural grid. The two fan-outs are
adapted to the pier ends. A cantilevered roof overhangs the rotating
joint by about 2.4 m in this reconstruction. The bridge pivot, off-axis
forks and stopping positions are estimates, not measured stand centres.
The passenger gate labels follow the dated board rather than apron codes.
"""
from dataclasses import dataclass
from math import cos, sin, pi, radians

@dataclass(frozen=True)
class Gate:
    number: int
    section: str
    x: float
    y: float
    heading: float
    stand_x: float
    stand_y: float
    stand_heading: float

    @property
    def template_y(self):
        # Local CAD station, shared by the bridge arm, stop bars and vehicles.
        return {13:134.,18:132.5,20:136.79,24:128.5,32:133.6}.get(self.number,135.)

    def point(self, dx, dy):
        """Offset from the centre of the desk, positive Y out to the apron."""
        c,s=round(cos(self.heading),12),round(sin(self.heading),12)
        return self.x+c*dx-s*dy, self.y+s*dx+c*dy

    def local(self, x, y, *, aircraft=False):
        """World point in desk or aircraft coordinates."""
        if aircraft:
            x,y,a=x-self.stand_x,y-self.stand_y,self.stand_heading
        else:
            x,y,a=x-self.x,y-self.y,self.heading
        c,s=cos(a),sin(a)
        return c*x+s*y,c*y-s*x

    def place(self, mesh, first=0, *, aircraft=False, origin=(0.,0.)):
        """Rigid XY placement of newly authored vertices. Preserve UVs and winding."""
        if aircraft:
            x,y,a=self.stand_x,self.stand_y,self.stand_heading
        else:
            x,y,a=self.x,self.y,self.heading
        c,s=round(cos(a),12),round(sin(a),12)
        u,v=origin
        if (x,y,a)==(u,v,0.):return
        mesh.v[first:]=[(x+(i-u)*c-(j-v)*s,y+(i-u)*s+(j-v)*c,z)
                        for i,j,z in mesh.v[first:]]

    def view(self, dx, dy, relative_yaw=0, pitch=0, z=-11.7):
        """World pose for gateViews. Both camera angles are in radians."""
        x,y=self.point(dx,dy)
        return [x,y,z,(relative_yaw-self.heading+pi)%(2*pi)-pi,pitch]

    def aircraft(self, x, y):
        """From nose reference point, positive X to port, positive Y aft."""
        c,s=cos(self.stand_heading),sin(self.stand_heading)
        return self.stand_x+c*x-s*y,self.stand_y+s*x+c*y


# Door centres (multiples of 14.4 m, at half bays). Paired bridge roots
# and the two-level spines in the orthophoto are distinct from the doors.
_X = (-468.,-540.,-626.4,-698.4,-756.,-784.8,-813.6,-832.72,
      -813.6,-784.8,-712.8,-640.8,-568.8,-496.8,-424.8,-338.4,
      -266.4,-180.,-108.,-50.4,21.6,79.2,151.2,223.2,309.6,381.6,
      468.,540.,612.,684.,756.,784.8,813.6,832.72,813.6,770.4,712.8,640.8)

def _gate(n,x):
    if n in (8,34):
        y=100.9
        a=pi/2 if n==8 else -pi/2
    elif 9<=n<=33:
        y=108.27
        a=0.
    else:
        y=90.76
        a=pi
    section=('n_tip' if 5<=n<=11 else 'n_mid' if n<=14 else
             'main' if n<=26 else 's_tip' if 31<=n<=37 else 's_mid')
    # The pivot is fixed in the apron, not a constant shift from the desk.
    rx,ry=_PIVOTS[n-1]
    h=radians(_FAN.get(n,180 if a==pi else 0))
    r=Gate(n,section,x,y,a,0.,0.,h)
    u,v=r.aircraft(PIVOT_X,PIVOT_Y-r.template_y)
    return Gate(n,section,x,y,a,rx-u,ry-v,h)


PIVOT_X,PIVOT_Y=9.05,123.66
# Main stems, sampled at y=130 / y=63, intersections merged at tile seams.
# Desk number and apron branch are distinct. Lateral bays 1A and 3A are
# not independent aircraft stands in this timetable. The two pairs at
# either tip diverge towards the outer crossover instead of intersecting.
_PIVOTS=(
    (-462.9,53.7),(-542.2,53.9),(-613.8,53.0),(-687.,53.3),
    (-773.3,53.6),(-844.8,47.),(-864.,57.),(-864.8,111.9),
    (-844.5,142.3),(-795.5,136.9),(-708.8,136.9),(-642.8,136.7),
    (-564.6,137.4),(-492.1,137.8),(-419.2,137.7),(-333.9,138.1),
    (-255.1,137.8),(-174.5,137.9),(-102.1,138.4),(-36.3,137.86),
    (19.8,138.2),(84.8,138.4),(157.6,137.8),(229.5,137.8),
    (307.8,138.),(395.,137.2),(467.,137.),(545.4,137.1),
    (617.2,137.),(689.4,136.6),(776.7,136.7),(848.5,138.3),
    (868.8,127.4),(867.,76.2),(847.7,45.5),(797.8,52.6),
    (716.6,52.1),(645.8,52.7),
)
_FAN={7:138,8:90,9:28,33:-64,34:-111,35:-153}
GATES={n:_gate(n,x) for n,x in enumerate(_X,1)}

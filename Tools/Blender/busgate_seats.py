"""Back-to-back linked seating for T1's two international bus lounges.

Renzo Piano / Noriaki Okabe, Kansai airport lobby seating, Okamura.
The MoMA object dimensions give 3.480 x 1.473 x .759 m. Their catalogue
describes two steel tubes and four cast legs under the twelve-seat unit.
https://www.moma.org/collection/works/3024
https://www.moma.org/documents/moma_catalogue_455_300063133.pdf#page=79

The former international 111 and domestic 201 rooms show the raised front
roll, divided backs, exposed veneer, red and orange upholstery respectively.
https://kix-base.hatenablog.com/entry/2019/04/28/210041
https://trip.anakama.com/ana-flying-honu-charterflight2/
Those photographs are analogues. Retention and colours at 101-105, the
section curves, connections and leg locations are reconstructed. The G20
seats in References/03_Renovation/Populous_2026/02_pop0_01.webp differ.
"""
import kit
from kit import box, quad, tube


WIDTH, DEPTH, HEIGHT = 3.480, 1.473, .759
PITCH = WIDTH / 6
_SKIN = {'wing': ('C93139', 'A32831'), 'main': ('DD784E', 'B85A36')}
_BEECH = '82482F'
_ALLOY = 'metal:ADADA4'
_RAIL = 'metal:77746D'

# One (outward, height) section per cushion. The lowered rear of the seat
# pan turns up into a lumbar roll and a shallow crease below the top pad.
_PROFILE = ((.194,.341), (.705,.359), (DEPTH/2,.381), (.727,.411),
            (.688,.424), (.275,.393), (.222,.417), (.189,.535),
            (.155,.583), (.161,.614), (.110,.748), (.049,HEIGHT))


def _pad(x, side, colour):
    """Round both side returns. Keep the end plates flat and dark."""
    n=len(_PROFILE)
    vertices=[]
    for dx,edge in ((-.286,1),(-.254,0),(.254,0),(.286,1)):
        for i,(v,h) in enumerate(_PROFILE):
            if edge:
                # Draw the ends under the cushion instead of using a thin,
                # floating line for the highlights along each seat joint.
                if i in (1,2,3,4): v-=.013
                if 6<=i<=10: v-=.009
                if i in (3,4,5,10,11): h-=.009
                if i in (0,1): h+=.006
            vertices.append((x+dx,side*v,h))
    faces=[]
    for k in range(3):
        for j in range(n):
            a,b=k*n+j,k*n+(j+1)%n
            faces.append((a,b,b+n,a+n)[::side])
    kit.cur.add(vertices,faces,colour[0],len(faces))
    # Three short fans per side avoid spanning the concave waist of the
    # cushion when triangulating outside Blender for the geometry tests.
    for end,order in ((vertices[:n],-side),(vertices[-n:],side)):
        parts=((0,1,2,3,4,5),(0,5,6,7,8,11),(11,8,9,10))
        faces=[(p[0],a,b)[::order] for p in parts for a,b in zip(p[1:],p[2:])]
        kit.cur.add(end,faces,colour[1])


def _spine(side):
    # Beech-faced backs taper toward the spine. The top shows one narrow
    # strip of timber between the two rows, as in the old 111 photograph.
    profile=((.167,.317),(.207,.317),(.051,.758),(.032,.758))
    pts=[(u,side*v,h) for u in (-WIDTH/2,WIDTH/2) for v,h in profile]
    faces=[(i,(i+1)%4,(i+1)%4+4,i+4)[::side] for i in range(4)]
    kit.cur.add(pts,faces+[(3,2,1,0)[::side],(4,5,6,7)[::side]],_BEECH)
    kit.cur.m[-2:]=['A56441']*2


def _cast_leg(x,side):
    # Raked heel and a broader bearing at the rail. The bottom ring itself
    # is on the floor, even when the secondary hardware is culled.
    pts=[]
    for y,z,w,d in ((.526,0.,.022,.032),(.503,.052,.022,.023),
                    (.339,.303,.036,.041)):
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            pts.append((x+a*w,side*(y+b*d),z))
    faces=[]
    for k in (0,4):
        for i in range(4):
            a,b=k+i,k+(i+1)%4
            faces.append((a,b,b+4,a+4)[::side])
    kit.cur.add(pts,faces+[(8,9,10,11)[::side]],_ALLOY)


def _frame(colour):
    for s in (-1,1):
        _spine(s)
        tube((-1.674,s*.34,.301),(1.674,s*.34,.301),.047,_RAIL,8)
        for x in (-1.16,1.16):
            _cast_leg(x,s)
        for i in range(6):
            _pad((i-2.5)*PITCH,s,colour)


def _detail(colour):
    # Slender brackets tie the two rails together. Short collars, concealed
    # fixing plates and a rubber edge on each shoe are only legible nearby.
    for x in (-1.16,1.16):
        box((x,0,.295),(.068,.67,.046),_RAIL)
        for side in (-1,1):
            v=side*.34
            tube((x-.046,v,.301),(x+.046,v,.301),.053,_ALLOY,10)
            tube((x,side*.526,0.),(x,side*.526,.011),.042,'393A39',10,
                 caps=(False,True))
            for t in (-1,1):
                tube((x+t*.022,side*.506,.046),(x+t*.025,side*.506,.046),
                     .011,_RAIL,6,caps=(False,True))
    for side in (-1,1):
        for i in range(6):
            x=(i-2.5)*PITCH
            box((x,side*.293,.329),(.396,.231,.031),'53443B')
            # A recessed welt across the lumbar break. Both lips return
            # into the cushion at the ends of the section.
            a,b=x-.254,x+.254
            points=((.158,.577),(.1585,.583),(.1555,.589))
            for (v,h),(w,g) in zip(points,points[1:]):
                quad(*((a,side*v,h),(b,side*v,h),(b,side*w,g),(a,side*w,g))
                     [::-side],colour[1])
        for end in (-1,1):
            # Short inset plug at either steel tube end.
            v=side*.34
            tube((end*1.673,v,.301),(end*1.679,v,.301),.036,'484944',8,
                 caps=(False,True))


def seating(centers, style='wing'):
    """Place 6 + 6 seats per floor-centre point, facing +/-Y along an X rail."""
    points=list(centers)
    if not points:
        return
    colour=_SKIN[style]
    # Local-space prototypes let the caller append rows in several passes
    # while keeping precisely two meshes per style and one block per row.
    old=kit.cur
    for suffix,draw,far in (('',_frame,88),('.near',_detail,19)):
        name='busgate.seats.'+style+suffix
        if name not in kit._meshes:
            kit.prototype(name)
            draw(colour)
        for pt in points:
            kit.duplicate(name,pt,far)
    kit.cur=old
    for x,y,z in points:
        kit.block(x-WIDTH/2,y-DEPTH/2,x+WIDTH/2,y+DEPTH/2,z)

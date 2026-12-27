"""Camera invariants and known failure cases. Run with python3 -B Tests/Photo/test_check.py."""
import contextlib
import io
from itertools import product
import unittest
import numpy as np

if __package__:
    from . import check, retake
else:
    import check, retake


def support_rows(chain):
    with contextlib.redirect_stdout(io.StringIO()):
        return check.north(chain)


def section(rows):
    return 'daas01', '', '', rows


class MeshFixture(check.Mesh):
    """Small cooked-coordinate fixtures keep the tests independent of Blender."""
    def __init__(self):
        self.vertices = np.zeros(0,dtype='3f,4i1,4u1,2f2')
        self.manifest = {'surfaces':[],'walk':[]}

    def add(self,name,materials,offsets=(0,),glass=False):
        first = len(self.vertices)
        for kind,corners in materials.items():
            xyz = np.array(list(corners))
            data = np.zeros(len(xyz),dtype=self.vertices.dtype)
            data['f0'] = xyz[:,[0,2,1]]*[1,1,-1]
            data['f1'][:,3] = kind
            self.vertices = np.concatenate([self.vertices,data])
        self.indices = np.arange(len(self.vertices))
        self.manifest['surfaces'].append(dict(name=name,glass=glass,first=first,
            count=len(self.vertices)-first,instances=[[dx,0,0,235.] for dx in offsets]))


def staggered():
    mesh = MeshFixture()
    for floor,axes,start,end,z,height in [
        ('2F',[-122.4,-79.2,-64.8,-7.2,7.2,64.8,79.2,122.4],-20.01,-.8,-11.7,1.131),
        ('4F',[-129.6,-72.,-14.4,14.4,72.,129.6],-17.1,-3.335,0.,2.28),
    ]:
        name = 'Canyon links '+floor
        dx = [x-axes[0] for x in axes]
        tile = [axes[0]-2.3,axes[0]+2.3]
        sides = [axes[0]-2.2,axes[0]+2.2]
        caps = [s+d for s in sides for d in (-.026,.026)]
        mesh.add(name,{4:product(tile,[start,end],[z-.046,z]),
                       6:product(tile,[start,end],[z-1.126,z-.046]),
                       1:product(caps,[start,end],[z+height])},dx)
        mesh.add(name,{3:product(sides,[start+.047,end-.047],[z+.164,z+height-.023])},dx,True)
        mesh.manifest['walk'].extend([[x-2.2,start,x+2.2,end,z] for x in axes])
    return mesh


class SceneTests(unittest.TestCase):
    def test_split_and_legacy_decks_are_distinct(self):
        mesh = staggered()
        layout = check.crossings(mesh)
        self.assertEqual(len(layout),14)
        np.testing.assert_allclose(check.bridge_stagger(layout),(7.2,2.91),atol=.00002)
        self.assertGreater(layout[0].photo_ratio-layout[0].height/layout[0].depth,.9)
        mesh.add('Canyon links',{4:[(0,0,0)]})
        with self.assertRaisesRegex(ValueError,'mixed'):
            check.crossings(mesh)
        mesh.manifest['surfaces'] = mesh.manifest['surfaces'][-1:]
        self.assertEqual(check.crossings(mesh),())

    def test_missing_moved_or_disconnected_crossings_fail(self):
        for floor in ('2F','4F'):
            name = 'Canyon links '+floor
            for kind,label in [(1,'cap'),(4,'tile'),(6,'fascia'),(3,'glass')]:
                with self.subTest(floor=floor,kind=kind):
                    mesh = staggered()
                    group = mesh.group(name,kind==3)
                    data = mesh.vertices[group['first']:group['first']+group['count']]
                    # One wrong corner preserves the outer bounding box.
                    data['f0'][np.flatnonzero(data['f1'][:,3]==kind)[0],1] += .008
                    with self.assertRaisesRegex(ValueError,label):
                        check.crossings(mesh)
            mesh = staggered()
            mesh.group(name,True)['instances'][-1][2] += .01
            with self.assertRaisesRegex(ValueError,'glass'):
                check.crossings(mesh)
            mesh = staggered()
            mesh.group(name)['instances'].pop()
            with self.assertRaisesRegex(ValueError,'instances'):
                check.crossings(mesh)
        mesh = staggered()
        mesh.manifest['walk'][-1][2] += .01
        with self.assertRaisesRegex(ValueError,'walk'):
            check.crossings(mesh)

    def test_station_columns_follow_a_moved_concourse(self):
        mesh = MeshFixture()
        mesh.add('station.gates.jr',{1:[(1,-14.4,0),(1,0,0)]})
        mesh.add('station.interior',{1:((r*np.cos(t),y+r*np.sin(t),h)
            for r,y,t,h in product((.440,.454),(-16.7,0),np.arange(16)*np.pi/8,(0,5.28)))})
        pillars = np.asarray(check.station_columns(mesh))
        mesh.vertices['f0'] += [-8.54,-11.7,31.5]
        np.testing.assert_allclose(check.station_columns(mesh),pillars+[-8.54,-31.5,-11.7,-11.7],atol=1e-5)
        for g in mesh.manifest['surfaces']:
            g['instances'][0][:3] = [8.54,11.7,-31.5]
        np.testing.assert_allclose(check.station_columns(mesh),pillars,atol=1e-5)
        mesh.vertices['f0'][2:,0] += 8
        with self.assertRaisesRegex(ValueError,'station column'):
            check.station_columns(mesh)


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.line = np.array([[-14.4*i,-3.60,5.143] for i in range(6)])

    def test_station_fascia_ignores_atlas_bank_and_small_displays(self):
        mesh = check.Mesh.__new__(check.Mesh)
        mesh.manifest = {'surfaces': [dict(name='station.gates.jr', glass=False,
                                           instances=[[0,0,0]], first=0, count=8)]}
        mesh.vertices = np.zeros(8, dtype='3f,4i1,4u1,2f2')
        mesh.indices = np.array([6,4,7,0,5,2,1,3])
        for i in range(8):
            mesh.vertices['f0'][i] = [1+i//4, .5*(i%2), 110-14*(i//2%2)]
        tags = mesh.vertices['f1'][:,3]
        tags[4:] = 8 | (1<<4)
        for bank in range(8):
            tags[:4] = 15 | (bank<<4)
            np.testing.assert_allclose(check.jr_fascia(mesh),
                [[1,-110,.5],[1,-110,0],[1,-96,.5],[1,-96,0]])
        tags[:4] = 8
        with self.assertRaisesRegex(ValueError, 'Missing JR fascia'):
            check.jr_fascia(mesh)
        tags[4:] = 15
        mesh.vertices['f0'][4:,2] *= .03
        with self.assertRaisesRegex(ValueError, 'full-width'):
            check.jr_fascia(mesh)

    def test_camera_is_independent_of_holdouts(self):
        perturbed = self.line.copy()
        perturbed[[1,3,4,5]] += [0,8,-3]
        _,f,eye = check.north_pose(self.line)
        _,f2,eye2 = check.north_pose(perturbed)
        np.testing.assert_array_equal(eye,eye2)
        self.assertEqual(f,f2)
        check.require_north([section(support_rows(self.line))])
        with self.assertRaises(SystemExit):
            check.require_north([section(support_rows(perturbed))])

    def test_both_old_lift_bypasses_fail(self):
        for phase in (0,1):
            with self.subTest(phase=phase):
                chain = self.line.copy()
                chain[phase::2,1:] = [1.8,5.67]
                with self.assertRaises(SystemExit):
                    check.require_north([section(support_rows(self.line)),section(support_rows(chain))])

    def test_unknown_bay_cannot_fix_absolute_y(self):
        # Collinear points on another common axis produce the same pixels.
        # Only the separate truss intervals / oblique view discriminate them.
        alternative = self.line.copy()
        alternative[:,1:] = [1.8,5.67]
        first,_,_ = check.north_pose(self.line)
        second,_,_ = check.north_pose(alternative)
        np.testing.assert_allclose([first(p) for p in self.line],
                                   [second(p) for p in alternative],atol=1e-9)

    def test_bridge_translation_and_held_out_residual(self):
        # Preserve the unresolved right-side error. The camera should not
        # silently refit the held-out side supports to make the check pass.
        shift = np.array([28.8,0.,0.])
        center = self.line[0]
        project,_,eye,_ = check.bridge_pose(center)
        moved,_,moved_eye,_ = check.bridge_pose(center+shift)
        np.testing.assert_allclose(project(center),check.FRONT[0],atol=1e-9)
        np.testing.assert_allclose(eye+shift,moved_eye,atol=1e-9)
        right = center+[14.4,0.,0.]
        np.testing.assert_allclose(project(right),moved(right+shift),atol=1e-9)
        self.assertGreater(np.linalg.norm(project(right)-check.FRONT[2]),
                           check.LIMIT*check.WIDTH['jata'])

    def test_missing_or_malformed_marks_fail_closed(self):
        rows = support_rows(self.line)
        for malformed in ([],rows[:-1],rows[:-1]+[rows[-2]],
                          rows[:-1]+[(*rows[-1][:-1],float('nan'))]):
            with self.assertRaises(SystemExit):
                check.require_north([section(malformed)])
        controls = [('C',None,None,'control',0.)]*3
        for distances in ([0.,1.],[0.,1.,29.],[0.,1.,float('nan')]):
            with self.assertRaises(SystemExit):
                check.require_hall(controls+[('P',None,None,'held out',e) for e in distances])

    def test_native_hall_crop_has_no_rescale(self):
        camera = (7.108,4.018,1.65,723.909,480.511,581.623)
        for scale,rectangle in [(1,(960,1332,84,640)),(2,(1920,2664,169,1280))]:
            self.assertEqual(retake.framing(camera,scale),rectangle)
            w,h,top,rows = rectangle
            self.assertLess(abs(h/(2*.92*scale)-camera[3]),.01)
            self.assertLess(abs((h/2-top)/scale-camera[5]),.5)
            self.assertEqual((w,rows),(960*scale,640*scale))
        # A wide-angle image that does not fit must not be stretched.
        with self.assertRaises(ValueError):
            retake.framing((*camera[:3],199.,300.,200.),1)

    def test_regressions_do_not_count_towards_the_structure_gate(self):
        def marks(names,category,error):
            return [(name,None,None,category,error) for name in names]
        hall=marks(['L2','R4','Y3'],'held out',8.)
        silk=marks(['S1','S2','S3'],check.SILK,90.)
        check.require_hall(hall+silk)
        for rows in (silk,hall[:2]+silk,hall[:1]*3,marks(['S1','S2','S3'],'held out',0.)):
            with self.assertRaises(SystemExit):
                check.require_hall(rows)
        north=support_rows(self.line)
        self.assertFalse(any(cat=='held out' for *_,cat,_ in north))
        self.assertEqual({k for k,_,_,cat,_ in north if cat==check.SUPPORT},
                         {'S2','S4','S5','S6'})

    def test_width_rejects_suspension_lines_and_masks(self):
        # A 300px strip crossed by a pendant, a vertical tie on each side,
        # and a single dark horizontal line at every requested scan height.
        image=np.zeros((640,960),dtype=np.float32)
        image[:,330:630]=240
        image[:,438:524]=15
        image[:,365:367]=20
        image[:,590:591]=20
        for y in retake.MASK:
            image[y,:]=0
        for s in (1,2):
            widths,details=retake.membrane_widths(image.repeat(s,0).repeat(s,1),s)
            self.assertEqual(set(widths),{'70','100','160','200','310'})
            for y,spans in widths.items():
                self.assertTrue(details[y]['complete'])
                for span in spans.values():
                    self.assertAlmostEqual(span,300,delta=1.)
        for image in (np.zeros_like(image),np.full_like(image,255)):
            missing,_=retake.membrane_widths(image,1)
            self.assertTrue(all(not row for row in missing.values()))


if __name__=='__main__':
    unittest.main()

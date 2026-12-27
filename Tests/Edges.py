"""Run with python3 -B Tests/Edges.py. No exported geometry is required."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools' / 'Cook'))
from edges import finish_edges


def mesh(points, normals=(0, 0, 127)):
    v = np.zeros(len(points), dtype=[('p', '<f4', 3), ('n', 'i1', 3)])
    v['p'] = points
    v['n'] = normals
    return v


BOX = [[0, 0, 0], [2, 0, 0], [2, 3, 0], [0, 3, 0]]
PAIR = [0, 1, 2, 0, 2, 3]
EXPECTED = [[0, 0, 2, 3], [2, 0, 0, 3], [2, 3, 0, 0], [0, 3, 2, 0]]


class EdgeTests(unittest.TestCase):
    def test_diagonal_and_order(self):
        v = mesh(BOX)
        for indices in (PAIR, [2, 3, 0, 1, 2, 0], [1, 2, 3, 3, 0, 1]):
            result = finish_edges(v, np.array(indices, np.uint32)[:, None])
            self.assertEqual(result.dtype, np.dtype('<f2'))
            self.assertEqual(len(result.tobytes()), 8*len(v))
            np.testing.assert_array_equal(result, EXPECTED)

    def test_no_partial_faces(self):
        v = mesh(BOX + [[4, 0, 0], [4, 3, 0]] + BOX)
        # Two adjoining quads reuse the edge (1,2). The final disconnected
        # rectangle stays valid, even with the same positions as the first.
        idx = PAIR + [1, 4, 5, 5, 2, 1] + [6, 7, 8, 6, 8, 9]
        result = finish_edges(v, np.array(idx, np.uint32))
        self.assertFalse(result[:6].any())
        np.testing.assert_array_equal(result[6:], EXPECTED)
        for indices in ([0, 1, 2], [0, 1, 2, 0, 3, 2], [0, 0, 1, 2, 3, 3],
                        PAIR + [1, 4, 5], PAIR + PAIR):
            self.assertFalse(finish_edges(v, indices).any())

    def test_rejected_geometry(self):
        smooth = mesh(BOX)
        smooth['n'][0] = (0, 1, 127)
        cases = [smooth, mesh(BOX, (0, 0, -127)), mesh(BOX, (0, 127, 0))]
        for i, delta in (([2], [0, 0, .003]), ([2], [.002, 0, 0]),
                         ([2, 3], [.002, 0, 0]), ([2, 3], [0, -3, 0])):
            face = mesh(BOX)
            face['p'][i] += delta
            cases.append(face)
        for face in cases:
            self.assertFalse(finish_edges(face, PAIR).any())

    def test_random_beams(self):
        rng = np.random.default_rng(1440828)
        count = 10000
        def unit(x):
            return x / np.linalg.norm(x, axis=1, keepdims=True)
        u = unit(rng.normal(size=(count, 3)))
        n = unit(np.cross(u, rng.normal(size=(count, 3))))
        w, h = rng.uniform(.11, 14.4, size=(2, count, 1))
        v = np.cross(n, u)*h
        u *= w
        origin = rng.uniform((-836, -18, -125), (836, 20, 125), size=(count, 3))
        points = np.stack((origin, origin+u, origin+u+v, origin+v), axis=1)
        vertices = mesh(points.reshape(-1, 3), np.repeat(np.rint(n*127), 4, axis=0))
        indices = (4*np.arange(count)[:, None]+PAIR).reshape(-1, 3)
        rng.shuffle(indices)
        edges = finish_edges(vertices, indices.astype(np.uint32).ravel())
        e = edges.astype(float).reshape(count, 4, 4)
        dims = np.broadcast_to(np.column_stack((w, h))[:, None, :], (count, 4, 2))
        np.testing.assert_allclose(e[:, :, :2] + e[:, :, 2:], dims,
                                   rtol=.0005, atol=.000075)
        np.testing.assert_array_equal(e > 0, np.broadcast_to(np.array(EXPECTED) > 0, e.shape))


if __name__ == '__main__':
    unittest.main()

"""Distances to the four perimeter edges of standalone, flat rectangular faces."""

import numpy as np


def finish_edges(vertices, indices) -> np.ndarray:
    """Return a half4 per cooked vertex, in metres. Uncertain faces stay zero.

    Run per primitive before adding the global vertex offset. An accepted
    triangle pair uses all four vertices exclusively, so no partial bevel can
    bleed into an adjoining triangle, even if triangle order has changed.
    """
    out = np.zeros((len(vertices), 4), dtype='<f2')
    idx = np.asarray(indices).reshape(-1)
    if (len(vertices) < 4 or idx.size < 6 or idx.size % 3 or
            idx.max() >= len(vertices) or idx.min() < 0):
        return out

    # Rotate each eligible triangle into (A,B,D). A occurs once, and B,D
    # each occur twice in the whole primitive. Its mate must be (C,D,B).
    tris = idx.reshape(-1, 3)
    counts = np.bincount(idx)[tris]
    lone = counts == 1
    valid = (lone.sum(axis=1) == 1) & (counts.max(axis=1) == 2)
    rows = np.flatnonzero(valid)
    if rows.size < 2:
        return out
    start = lone[rows].argmax(axis=1)
    a = tris[rows, start]
    b = tris[rows, (start+1) % 3]
    d = tris[rows, (start+2) % 3]
    lookup = np.full(len(vertices), -1, dtype=np.intp)
    lookup[b] = np.arange(len(b))
    mate = lookup[d]
    c = a[mate]
    keep = (mate >= 0) & (d[mate] == b) & (b != d) & (a < c)
    if not keep.any():
        return out

    # Anchor the frame at the lowest local vertex index regardless of which
    # diagonal Blender chose. U cross V follows the triangle winding.
    face = np.stack((a[keep], b[keep], c[keep], d[keep]), axis=1)
    order = (face.argmin(axis=1)[:, None] + np.arange(4)) % 4
    face = np.take_along_axis(face, order, axis=1)
    normals = vertices['n'][face]
    flat = (normals[:, 1:] == normals[:, :1]).all(axis=(1, 2))
    if not flat.any():
        return out
    face = face[flat]
    p = vertices['p'][face].astype(np.float64)
    n = normals[flat, 0].astype(np.float64)
    # Opposite sides must coincide after translation. Average each pair to
    # cancel float32 rounding at the distant ends of the airport.
    error = (p[:, 2]-p[:, 1]) - (p[:, 3]-p[:, 0])
    u = p[:, 1]-p[:, 0] + .5*error
    v = p[:, 3]-p[:, 0] + .5*error
    width = np.linalg.norm(u, axis=1)
    height = np.linalg.norm(v, axis=1)
    short = np.minimum(width, height)
    long = np.maximum(width, height)
    # Allow two float32 spacings but never a visibly skewed skinny panel.
    mag = np.max(abs(p), axis=(1, 2)).astype(np.float32)
    tol = np.minimum(np.maximum(2*np.spacing(mag), 4e-7), .003*short)
    rectangular = ((short >= .0001) & (long <= 65504) &
                   (np.max(abs(error), axis=1) <= tol) &
                   (abs(np.einsum('ij,ij->i', u, v)) <= tol*long))
    # The GLB normal is already quantized to a signed byte by cook.py.
    expected = np.cross(u, v) * (127 / np.maximum(width*height, 1e-12))[:, None]
    rectangular &= np.max(abs(n-expected), axis=1) <= 1.25
    if rectangular.any():
        a, b, c, d = face[rectangular].T
        w, h = width[rectangular], height[rectangular]
        out[a, 2], out[a, 3] = w, h
        out[b, 0], out[b, 3] = w, h
        out[c, 0], out[c, 1] = w, h
        out[d, 2], out[d, 1] = w, h
    return out

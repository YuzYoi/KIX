"""Periodic linear microstructure for the KIX surface array.

U is the column direction and V the row direction of the PNG. Load straight
RGBA without colour conversion or alpha premultiplication. RG store tangent
normal XY * .5 + .5, B and A store reflectance and roughness offsets about .5.
The caller supplies the base finish, board layout and construction joints.
"""
import numpy as np
from PIL import Image, ImageDraw

_N = 1024
_U = (np.arange(_N, dtype='f')[None, :] + .5) / _N
_V = _U.T
_TAU = np.float32(2 * np.pi)


def _field(seed):
    rng = np.random.default_rng(seed)
    origin = np.random.default_rng(seed + 100)

    def sample(width, height=None):
        """Wrap the lattice before cubic reconstruction, including both lobes."""
        height = width if height is None else height
        a = rng.standard_normal((height, width), dtype=np.float32)
        if width == height == _N:
            return a
        padded = Image.fromarray(np.pad(a, 2, mode='wrap'))
        data = padded.resize((_N, _N), Image.Resampling.BICUBIC,
                             box=(2, 2, width + 2, height + 2))
        # Independent phases prevent several octave lattices from lining up
        # along the same rows, especially on high-frequency normal maps.
        return np.roll(np.asarray(data), origin.integers(_N, size=2), (0, 1))
    return sample


def _normal(height, slope, aspect):
    """Finite differences in metres up to a common scale. Preserve anisotropy."""
    x = np.roll(height, 1, 1) - np.roll(height, -1, 1)
    y = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) / aspect
    scale = slope / np.sqrt(np.mean(x*x + y*y))
    # Compress sharp subpixel pits so a single texel can't flip a reflection.
    length = scale / np.sqrt(1 + (scale/.25)**2 * (x*x + y*y))
    return x * length, y * length


def _encode(signal, deviation):
    signal = (signal - signal.mean()) * (deviation / signal.std())
    return signal / np.sqrt(1 + 4*signal*signal)


def _pack(height, reflectance, roughness, slope, colour_sd, rough_sd, aspect=1.):
    nx, ny = _normal(height, slope, aspect)
    rgba = np.empty((_N, _N, 4), dtype=np.uint8)
    for i, data in enumerate((.5*nx, .5*ny, _encode(reflectance, colour_sd),
                              _encode(roughness, rough_sd))):
        rgba[..., i] = np.rint(127.5 + 255*data).astype('uint8')
    return Image.fromarray(rgba)


def _quartz():
    """2 x 2 m. Saw-cut fragments in a dense, filled and honed stone matrix."""
    f = _field(2940)
    # Angular dark and clear inclusions. Supersample the fracture outlines,
    # replicating chips that straddle an edge or a corner before filtering.
    rng = np.random.default_rng(2941)
    n = _N * 3
    sheet = Image.new('L', (n, n), 128)
    paint = ImageDraw.Draw(sheet)
    count = 36000
    centre = rng.integers(0, n, size=(count, 1, 2))
    radius = rng.uniform(.82, 3.1, (count, 1))**2 + 1.8
    angle = (rng.uniform(0, _TAU, (count, 1)) + np.arange(5)*(_TAU/5)
             + rng.uniform(-.4, .4, (count, 5)))
    r = radius * rng.uniform(.59, 1.12, (count, 5))
    vertices = np.rint(centre + np.stack((r*np.cos(angle), r*np.sin(angle)), axis=-1))
    colours = np.clip(rng.normal(111, 72, count), 0, 255).astype('i')
    for points, tint in zip(vertices.astype('i').reshape(-1, 10).tolist(), colours.tolist()):
        paint.polygon(points, tint)
        if min(points) < 0 or max(points) >= n:
            xy = np.array(points).reshape(-1, 2)
            x, y = (xy.min(axis=0) < 0).astype('i') - (xy.max(axis=0) >= n)
            offsets = [(x, 0), (0, y)] + ([(x, y)] if x and y else [])
            for a, b in offsets:
                if a or b:
                    paint.polygon((xy + (a*n, b*n)).ravel().tolist(), tint)
    chips = np.asarray(sheet.resize((_N, _N), Image.Resampling.BOX), dtype='f')/128 - 1
    grit, binder, dust = f(830), f(220), f(1024)
    veins = f(17) + .54*f(45) + .27*f(100)
    pinholes = np.maximum(-grit - 1.44, 0)
    value = 2.5*chips + .30*grit + .24*dust + .12*binder + .10*veins - .63*pinholes
    # Polishing nearly levels the inclusions. Opaque flecks take a different polish.
    height = .22*f(6) + .036*binder + .011*grit + .026*chips - .041*pinholes
    rough = .39*f(11) + .42*f(154) + .18*dust - chips + .6*pinholes
    return _pack(height, value, rough, .031, .123, .102)


def _oak():
    """2 x 4 m. Quarter-sawn bands, local arches and open pores run along V."""
    f = _field(2942)
    # A common, periodic displacement bends all the fibres around the eyes.
    shift = .0073*f(5, 3) + .0021*f(13, 6) + .00046*f(37, 17)
    eyes = np.zeros_like(shift)
    for x, y, r, elong, bias in ((.053,.18,.026,2.1,.37), (.293,.70,.031,1.52,-.61),
                                 (.49,.246,.044,2.9,.38), (.74,.57,.022,1.14,.75),
                                 (.845,.86,.034,1.85,-.36), (.81,.795,.015,1.24,.49)):
        dv = (np.remainder(_V - y + .5, 1.) - .5) / (r * elong)
        du = (np.remainder(_U - x + .5, 1.) - .5) / r + .14*bias*dv
        d = du*du + dv*dv
        shift += r * (bias - .79*du) * np.exp(-d)
        eyes += abs(bias)*np.exp(-5*d) * (1 + .39*np.cos(21*np.sqrt(d)))
    # Resample streaks in the same bent coordinates. The power-of-two mask
    # wraps negative offsets too, giving the pores a continuous course.
    sample_x = (_U + shift) * _N - .5
    i = np.floor(sample_x).astype('i')
    t = sample_x - i.astype('f')
    rows = np.arange(_N)[:, None]

    def bend(a):
        return a[rows, i % _N] * (1-t) + a[rows, (i+1) % _N] * t

    tone = bend(.24*f(18, 3) + .38*f(47, 4) + .25*f(121, 6))
    phase = (_U + shift)*169 + .52*bend(f(48, 3)) + .084*f(160, 14)
    ring = .5 + .5*np.cos(phase*_TAU)
    latewood = ring**4 * (1 + .33*f(28, 10))
    cells = bend(f(840, 123) + .55*f(670, 57))
    pores = np.maximum(cells - .76, 0) * (.36 + ring)
    fibres = bend(f(659, 19)) + .28*f(1024)
    rays = np.maximum(f(104, 502) - 1.48, 0)
    value = tone - .79*latewood + .23*fibres - .83*pores + .37*rays - 1.25*eyes
    height = -.27*latewood - .49*pores + .12*fibres + .14*tone + .081*rays
    rough = .39*f(35, 14) + .52*latewood + .91*pores - .18*fibres
    return _pack(height, value, rough, .061, .116, .110, aspect=2.)


def _steel():
    """1 x 1 m. Successive passes of a belt leave fine scores parallel to U."""
    f = _field(2943)
    brush = f(27, 1024) + .66*f(62, 814) + .37*f(9, 489)
    scores = np.maximum(f(24, 1024) - 1.59, 0)
    haze = .61*f(11, 13) + .29*f(34, 29) + .19*f(2, 120)
    grit = f(1024)
    height = .83*brush - .91*scores + .13*grit + .08*f(100, 222)
    value = .59*brush + .31*haze + .21*grit - .97*scores
    rough = .6*haze - .39*brush + .27*grit + .91*scores
    return _pack(height, value, rough, .062, .067, .097)


def _paint():
    """1 x 1 m. Soft shoulders of cured powder around sparse pinholes."""
    f = _field(2944)
    skin = np.tanh(.82*f(479) + .48*f(279) + .24*f(113))
    spray = f(747)
    spots = np.maximum(-spray - 1.83, 0)
    coat = .72*f(9) + .50*f(36) + .33*f(98)
    height = skin + .23*spray - .47*spots + .07*coat
    value = .43*coat + .39*skin + .37*spray + .31*f(1024) - .49*spots
    rough = .3*coat - .34*skin + .35*spray + .28*f(620) + .81*spots
    return _pack(height, value, rough, .073, .047, .081)


def _concrete():
    """10 x 10 m. Broom finish, open pores and faint edges of drying puddles."""
    f = _field(2945)
    clouds = .24*f(5) + .35*f(12) + .43*f(26) + .31*f(64)
    run = .62*f(8, 5) + .74*f(29, 27) + .27*f(83) + .09*f(201)
    stain = np.clip((run - .81)*3, 0, 1) + .68*np.exp(-((run - .9)*7)**2)
    broom = .72*f(47, 911) + .35*f(16, 503)
    sand = f(487) + .71*f(1024)
    pits = np.maximum(-sand - 1.68, 0)
    gravel = f(202) + .31*f(92)
    value = (.45*clouds + .34*gravel + .34*sand + .18*broom - .33*stain
             - 1.32*pits + .52*np.maximum(gravel - 1.43, 0))
    height = .31*gravel + .30*broom + .22*sand - 1.42*pits + .56*clouds
    rough = .26*gravel + .26*clouds + .28*broom + .32*sand + .72*pits - .42*stain
    return _pack(height, value, rough, .104, .128, .125)


def _fabric():
    """3 x 3 m. Tensioned membrane with a V-dominant plain weave."""
    f = _field(2946)
    # Keep the individual filaments below Nyquist, then let the texture
    # mip chain average the interlacing out before the longer tension folds.
    u = _U*120 + .16*f(9, 5) + .024*f(42, 16) + .21
    v = _V*107 + .14*f(7, 8) + .029*f(17, 31) + .13
    warp, weft = np.cos(_TAU*u), np.cos(_TAU*v)
    weave = warp*warp + .57*weft*weft + .49*warp*weft
    taut = f(24, 3) + .43*f(41, 5) + .19*f(55, 9)
    creases = np.exp(-np.square(taut*2.6)) * np.clip(.34 + .42*f(6), 0, 1)
    sweep = .23*f(6, 3) + .37*taut + .10*f(23, 5)
    strand = f(695, 23)
    height = 1.18*sweep + .21*weave + .055*strand - .37*creases
    value = .45*sweep + .39*weave - .40*creases + .12*strand + .10*f(1024)
    rough = .17*f(8) - .29*weave + .28*creases + .21*strand + .13*f(109, 89)
    return _pack(height, value, rough, .084, .081, .089)


def make_materials(out):
    """Write the six slices in the Metal shader's material order."""
    out.mkdir(parents=True, exist_ok=True)
    for index, surface in enumerate((_quartz, _oak, _steel, _paint, _concrete, _fabric)):
        surface().save(out / f'P{index}.png', compress_level=2)

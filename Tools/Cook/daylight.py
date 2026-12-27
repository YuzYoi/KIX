"""Static late-summer sky for the Y-up KIX renderer. No external images.

Upper hemisphere: u = .5 + atan2(z, x)/(2*pi), v = acos(y)/(pi/2).
The RGB8 texture stores sqrt(radiance/2.14), sampled without sRGB conversion.
Keep the solar core and glare in Terminal.metal. Lighting.metal uses a
separate diffuse sky for the bake. Colours are visual estimates.
Obayashi 03, 07 and 08 in References inform the haze and cloud scale.
"""
from math import pi
import numpy as np
from PIL import Image

_WIDTH, _HEIGHT = 4096, 1024
_N, _LAYERS, _BASE = 768, 38, 59
_SUN = (.51, 1., .32)
# The volume covers elevations 4.75° to 51°. Outside it distant banks
# carry the horizon and the break overhead opens onto the ice layer.
_TOP, _BOTTOM = 444, 970
# Oblique rays traverse more cells. Subdivide progressively near the coast.
_BANDS = ((0, 161, 1), (161, 212, 2), (212, 240, 3), (240, (_BOTTOM-_TOP)//2, 4))


def _fade(a, b, value):
    v = np.clip((value-a)/(b-a), 0, 1)
    return v*v*(3-2*v)


def _noise(rng, n, m=None, width=_N, height=_N):
    """Smooth periodic noise on a horizontal plane."""
    m = n if m is None else m
    a = rng.standard_normal((m, n), dtype=np.float32)
    im = Image.fromarray(np.pad(a, 2, mode='wrap'))
    return np.asarray(im.resize((width, height), Image.Resampling.BICUBIC, box=(2, 2, n+2, m+2)))


def _sample(a, x, z, b=None):
    """Periodic bilinear lookup for one or two fields."""
    i, j = np.floor(x).astype('i'), np.floor(z).astype('i')
    u, v = x-i.astype('f'), z-j.astype('f')
    h, w = a.shape
    i %= w
    j %= h
    k, l = (i+1) % w, (j+1) % h

    def blend(field):
        return ((1-u)*field[j, i]+u*field[j, k])*(1-v) + v*((1-u)*field[l, i]+u*field[l, k])
    return blend(a) if b is None else (blend(a), blend(b))


def _clouds(rng):
    """Advect and erode a broken boundary layer from its tops down.

    About an 18 m cell horizontally and vertically. Moist regions form
    streets of cumulus. Mixing cuts into their flanks and crowns, while
    condensation starts at nearly the same height along the sea breeze.
    Only two adjacent vertical samples of each octave need to be resident.
    """
    i = np.arange(_N, dtype='f')-_N*.5
    j = i[:, None]
    weather = .49*_noise(rng, 5, 9)+.46*_noise(rng, 12, 19)+.367*_noise(rng, 33, 41)
    # A break overhead keeps the directional sunlight unobstructed.
    dist = np.hypot(i-14, j-7)
    weather -= 2.9*_fade(129., 49., dist+13*_noise(rng, 10))
    floor = np.maximum(0., 1.5+.68*_noise(rng, 16)+.39*_noise(rng, 37))
    shear = .12*_noise(rng, 15)
    scales = ((14, 49, .252), (7, 94, .185), (4, 191, .141), (2, 362, .109), (1, 650, .081))
    fields = [(None, _noise(rng, n)) for _, n, _ in scales]
    for t in range(_LAYERS):
        h = _LAYERS-1-t
        shift = .43*h
        base = np.roll(weather, int(shift), axis=1)
        base += (shift%1)*(np.roll(base, 1, axis=1)-base)
        q = base - (.775 + .012*h + .00093*h*h) + h*.031*shear
        for k, (step, n, weight) in enumerate(scales):
            if not t%step:
                fields[k] = fields[k][1], _noise(rng, n)
            a, b = fields[k]
            u = (t%step)/step
            f = u*u*(3-2*u)
            q += weight*((1-f)*a+f*b)
        yield _fade(.0, .420, q)*_fade(.0, 1.69, h-floor)


def _render(rng, x, z, y):
    """March down both sun and view rays. The blue underside receives
    skylight while attenuation along the sun ray shadows the interior.
    """
    dark = np.zeros((_N, _N), 'f')
    density = prior = dark
    opacity = np.zeros_like(x)
    value = np.zeros_like(x)
    for t, layer in enumerate(_clouds(rng)):
        h = _LAYERS-1-t
        lx = (1-_SUN[0])*dark+_SUN[0]*np.roll(dark, -1, axis=1)
        dark = (1-_SUN[2])*lx+_SUN[2]*np.roll(lx, -1, axis=0)
        grazing = np.exp(-.454*dark)
        bounced = .31*np.exp(-.095*dark)
        source = layer*(.69*grazing+bounced)*(.702+.298*float(_fade(0, 14, h)))
        dark += layer
        dd, dp = density-layer, prior-source
        for start, stop, steps in _BANDS:
            band = slice(start, stop)
            for step in reversed(range(steps)):
                u = (step+.5)/steps
                alt = _BASE+h+u
                i = _N*.5 + alt*x[band]
                j = _N*.5 + alt*z[band]
                d, p = _sample(layer+u*dd, i, j, source+u*dp)
                a = 1-np.exp((-.455/steps)*d/y[band])
                value[band] += a*(p/np.maximum(d, 1.e-6)-value[band])
                opacity[band] += a*(1-opacity[band])
        density, prior = layer, source
    return opacity, value


def _cumulus(rng):
    """Integrate extinction and lighting at the scale of the water field,
    then resolve wind-torn edges on the denser angular grid. The two fields
    follow the same displacement, including where cloud banks overlap.
    """
    alpha, light = _render(rng, *_rays(_HEIGHT//2, _TOP//2, _BOTTOM//2))
    h, w = _BOTTOM-_TOP, _WIDTH

    def turbulence():
        a = np.zeros((h, w), 'f')
        for n, weight in ((126, .75), (353, .58), (918, .399), (1775, .257), (3098, .168)):
            a += weight*_noise(rng, n, round(n*h/w), w, h)
        return a

    a, b = turbulence(), turbulence()
    scale = np.linspace(1.32, .34, h, dtype='f')[:, None]
    col = (np.arange(w, dtype='f')+.5)*.5-.5
    row = (np.arange(h, dtype='f')[:, None]+.5)*.5-.5
    cover, direct = np.empty_like(a), np.empty_like(a)
    # Keep the angular lookup grids local so the high-resolution sky never
    # needs a high-resolution 3-D density or lighting buffer.
    for start in range(0, h, 64):
        s = slice(start, start+64)
        u = col + scale[s]*a[s]
        v = row[s] + scale[s]*.69*b[s]
        opacity, sun = _sample(alpha, u, np.clip(v, 0., len(alpha)-1.), light)
        scatter = sun / np.maximum(opacity, 1.e-5)
        # Fine-scale evaporation along transitions between vapour and cloud.
        ridge = .080*a[s]-.075*b[s]
        opacity += ridge*opacity*(1-opacity)
        cover[s] = opacity*(.25+.75*_fade(.134, .708, opacity))
        direct[s] = cover[s]*np.clip(scatter+.0126*(a[s]-b[s]), 0., 1.)
    del a, b
    # Recover some boundary contrast lost to the two bilinear filters.
    # Both fields vanish at the top and bottom of the angular band during
    # compositing and the azimuth wraps. Keep transmitted light bounded.
    for field in (cover, direct):
        s = np.roll(field, 2, 0)+np.roll(field, -2, 0)
        s += np.roll(field, 2, 1)+np.roll(field, -2, 1)
        field += .271*(field-s*.25)
        np.clip(field, 0., 1., out=field)
    np.minimum(direct, cover, out=direct)
    return cover, direct


def _coast(rng):
    """Low distant banks seen through the humid air over the bay."""
    h, w = 112, _WIDTH

    def fog(n, m):
        return _noise(rng, n, m, w, h)

    k = (np.arange(h, dtype='f')[::-1, None]+.5)*pi/(2*_HEIGHT)
    fetch = .7*fog(15, 3)+.49*fog(54, 5)
    air = .59*fog(39, 6)+.36*fog(154, 11)+.24*fog(382, 19)
    puffs = .645*fog(106, 9)+.373*fog(233, 13)+.252*fog(570, 24)+.171*fog(1616, 57)
    levels = .48*fetch+.42*air+.53*puffs
    optical = _fade(.18, .81, levels-2.8*k)*_fade(.119, .072, k)*_fade(.003, .027, k)
    lit = _fade(-.18, .3, levels-np.roll(levels, 5, axis=0))
    squall = _fade(.12, .047, k)*_fade(.004, .024, k)*_fade(.04, 1.3, air+.43*puffs)
    return .445*optical*(lit-.29)+.152*squall, .039*air+.044*fetch


def _ice(fields, x, z, y):
    """Wind-stretched, broken filaments above the cumulus deck."""
    a, b = .94*x+.33*z, .94*z-.33*x
    u, v = 330+82*a, 397+109*b
    broad = _sample(fields[0], u, v)
    m = _sample(fields[1], u, v)
    p = 421+76*a+2.4*m
    q = 319+228*b+15*np.sin(1.77*a+.26*b)+5.6*broad+2.8*m
    pulse = np.zeros_like(x)
    for field, weight in zip(fields[2:], (.296, .233, .193, .157, .121)):
        pulse += weight*_sample(field, p, q)
    # The ice veil thins beyond a bank of elongated patches.
    patch = _fade(-.58, 1.26, broad+.14*m)
    return (.017+.191*patch)*_fade(-.107, 1.38, pulse)*_fade(.128, .389, y)


def _rays(height, start, stop):
    """Return x/y and z/y slopes and vertical direction cosine per texel."""
    phi = ((np.arange(4*height, dtype='f')+.5)/(4*height)-.5)*(2*pi)
    theta = ((np.arange(start, stop, dtype='f')+.5)/height*(pi/2))[:, None]
    return np.tan(theta)*np.cos(phi), np.tan(theta)*np.sin(phi), np.cos(theta)


def make_sky(path):
    """Generate a reproducible RGB8 daylight hemisphere with a clear sun."""
    opacity, direct = _cumulus(np.random.default_rng(704))
    rng = np.random.default_rng(60602)
    bank, damp = _coast(rng)
    fields = [_noise(rng, n) for n in (7, 33, 13, 29, 65, 151, 347)]
    out = np.empty((_HEIGHT, _WIDTH, 3), 'uint8')
    for start in range(0, _HEIGHT, 128):
        stop = start+128
        x, z, y = _rays(_HEIGHT, start, stop)
        mu = y*(x*_SUN[0]+1+z*_SUN[2])/(1+_SUN[0]**2+_SUN[2]**2)**.5
        ice = _ice(fields, x, z, y)
        # Relative optical path. The short wavelengths saturate first as
        # the view approaches the horizon. Aerosols scatter strongly toward
        # the sun, which the shader supplies as a separate high-energy term.
        mass = 1/(y+.114*(1-y)**1.45)
        ray = .801+.683*mu*mu
        scatter = .052/(1.157-mu)**1.65
        haze = 1-np.exp(-.058*(mass-1))
        marine = np.exp(-21.4*y)
        contrast = _fade(.085, .134, y)*_fade(.77, .709, y)*np.exp(-.061*(1/y-1))
        jitter = (rng.random(x.shape, dtype='f')-.5)*_fade(1, .98, y)*_fade(.008, .056, y)
        for k, (depth, zenith) in enumerate(((.09, .062), (.187, .162), (.467, .467))):
            base = (zenith/float(-np.expm1(-depth)))*ray*(1-np.exp(-depth*mass))
            aerosol = scatter*(1+.59*haze)+(.23, .17, .127)[k]*haze
            sky = base+aerosol*(1, .979, .922)[k]+(.546, .385, .241)[k]*marine
            if stop == _HEIGHT:
                sky[-len(damp):] += bank + damp*_fade(.131, 0, y[-len(damp):])
            sky += ice*((1.45, 1.47, 1.55)[k]-sky)
            if stop > _TOP and start < _BOTTOM:
                a, b = max(0, start-_TOP), min(stop, _BOTTOM)-_TOP
                band = slice(a+_TOP-start, b+_TOP-start)
                shadow = (.220, .286, .376)[k]
                cloud = shadow*opacity[a:b]+((2.08, 2.078, 2.006)[k]-shadow)*direct[a:b]
                sky[band] += contrast[band]*(cloud-opacity[a:b]*sky[band])
            out[start:stop, :, k] = np.clip(np.rint(255*np.sqrt(np.maximum(sky, 0)/2.14)+jitter), 0, 255)
    # One common pole, longitude-periodic banks right down to the horizon.
    out[0] = np.rint(out[0].mean(0))
    Image.fromarray(out).save(path, compress_level=3)

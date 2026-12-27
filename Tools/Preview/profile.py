#!/usr/bin/env python3
"""Compare the posed Metal depth boundary to a manually traced silhouette.

The scale and the lens are fixed by Studio.mm. The trace is a measurement
of the supplied 1254 px image, SHA-256
58daac811d7f5ac84a2e8a1b2f977935932ebf12db9fe15d9703c75b6b6d9ea6.
Do not fit or warp either contour to increase these scores. Shadows are
excluded. Crown, fingers and shoe seams carry a few px of tracing error.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

TRACE = """
615,32 646,33 680,37 715,45 745,56 769,68 795,84 823,106 848,131 870,160 889,192 903,224
918,265 930,309 938,344 944,381 899,354 899,392 896,436 891,471 863,442 845,485 826,526
812,497 793,535 780,555 764,525 751,547 764,551 771,560 774,572 774,584 782,604 782,617
778,630 772,640 801,670 818,690 829,707 833,721 832,736 825,756 813,778 800,800 784,817
774,824 764,827 756,827 750,838 750,846 754,867 753,875 748,879 742,881
754,932 768,980 780,1015 793,1035 799,1047 800,1058 796,1076 804,1097 807,1111 806,1122
814,1136 819,1150 830,1168 832,1179 838,1190 837,1207 834,1213 826,1217 799,1220 759,1222
729,1222 704,1219 686,1213 670,1205 664,1198 663,1182 668,1166 670,1136 665,1131 663,1118
657,1104 656,1090 660,1080 651,1065 647,1050 648,1020 637,986 618,935 601,898 594,897
581,934 566,989 554,1036 558,1072 557,1088 548,1109 546,1127 542,1135 543,1161 547,1166
547,1188 544,1197 532,1202 504,1208 487,1213 464,1216 432,1217 400,1215 373,1211 363,1207
359,1200 358,1187 365,1173 370,1156 381,1142 385,1131 393,1119 404,1109 404,1099 410,1084
416,1071 412,1053 413,1041 419,1028 433,1008 446,943 459,881
449,877 448,869 453,843 445,834 441,820 444,805 457,778 468,752 477,729 457,741 437,747
420,749 407,746 390,737 375,724 356,702 345,686 338,669 339,653 342,644 340,630 341,617
346,608 343,591 344,574 349,559 358,548 375,537 391,531 403,531 411,535 418,545 428,545
437,551 441,560 439,572 433,580 429,583 428,590 436,595 441,605 452,611 462,623
497,603 494,596 496,584 502,575 512,568 518,555 527,549 502,541 484,533 470,521 463,511
457,523 443,502 423,476 416,501 405,489 388,459 370,410 346,457 337,434 329,398 324,356
324,320 284,353 285,327 292,294 305,260 325,219 347,183 377,145 405,117 437,92 471,70
502,55 534,44 569,37 600,33
"""


def silhouette(points, n):
    # Analytical scan conversion with samples at pixel centres.
    x, y = np.array(points, dtype=float).T
    u, v = np.roll(x, 1), np.roll(y, 1)
    mask = np.zeros((n, n), dtype=bool)
    for row in range(n):
        t = row + 0.5
        ok = (y > t) != (v > t)
        cuts = x[ok] + (t-y[ok]) * (u-x)[ok] / (v-y)[ok]
        for a, b in np.rint(np.sort(cuts)).astype(int).reshape(-1, 2):
            mask[row, a:b] = True
    return mask


def boundary(mask):
    inner = mask.copy()
    for i in (0, 1):
        inner &= np.roll(mask, 1, axis=i) & np.roll(mask, -1, axis=i)
    return np.nonzero(mask & ~inner)


def distances(a, b):
    try:
        from scipy.spatial import cKDTree
    except ImportError:
        # Provide the same distances on hosts with only NumPy.
        return np.concatenate([np.sqrt(((a[i:i+128, None]-b)**2).sum(2).min(1))
                               for i in range(0, len(a), 128)])
    return cKDTree(b).query(a)[0]


def measure(file):
    part = np.fromfile(file, dtype='u1')
    n = math.isqrt(len(part))
    scale = n/1254.
    actual = part.reshape(n, n) != 0
    points = np.array([v.split(',') for v in TRACE.split()], float)
    target = silhouette(points * scale, n)
    a, b = (np.column_stack(boundary(m))/scale for m in (actual, target))
    y = np.concatenate([a[:, 0], b[:, 0]])
    d = np.concatenate([distances(a, b), distances(b, a)])
    out = {}
    for name, top, bottom in [('whole', 0, 1254), ('crown', 0, 323), ('tips', 323, 530),
                              ('coat', 530, 881), ('trousers', 881, 1107), ('shoes', 1107, 1254)]:
        inside = (y >= top) & (y < bottom)
        t = slice(round(scale * top), round(scale * bottom))
        iou = (target[t] & actual[t]).sum() / (target[t] | actual[t]).sum()
        out[name] = dict(overlap=round(float(iou), 5),
                         mean=round(float(np.mean(d[inside])), 2),
                         p95=round(float(np.percentile(d[inside], 95)), 2))
    out['bounds'] = np.rint([a[:, 1].min(), a[:, 0].min(), a[:, 1].max(), a[:, 0].max()]).astype(int).tolist()
    out['reference'] = points.astype(int).tolist()
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mask', type=Path, help='whole-clay/hero.u8 from studio.py')
    options = parser.parse_args()
    report = measure(options.mask)
    options.mask.with_name('comparison.json').write_text(json.dumps(report, ensure_ascii=False)+'\n')
    for k, value in report.items():
        if k != 'reference':
            print(k, value)

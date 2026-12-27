"""Free shuttle between Aeroplaza and T2. Travel is skipped at the kerb.

The operator lists separate domestic and international return stops:
https://www.nankaibus.jp/airport/kanku_02/
Stop positions and the two open doors follow the model, not a survey.
"""
from math import dist

import kit
from roadstock_nankai import DOORS


def build():
    spots = {key: pose for key, _, *pose in kit.world['spots']}
    if 'aeroBus' not in spots or 't2Shuttle' not in spots:
        return  # isolated terminal exports have no inter-terminal connection

    # Both boarding vehicles face +Y. Their named viewpoint is opposite the
    # middle door. The chained front door and both set-downs are exit-only.
    def doors(name):
        x, y, z = spots[name][:3]
        return [[x, y, z], [x, y + DOORS[0] - DOORS[1], z]]

    for key, name in [('drop', 't2Shuttle'), ('checkin', 't2ReturnD'),
                      ('arrivals', 't2ReturnE')]:
        if dist(kit.world['t2Shuttle'][key], spots[name][:3]) > .001:
            raise ValueError(f'Free bus stop disagrees with the map: {name}')
    kit.world['bus'] = dict(
        radius=1.3,
        aero=dict(board=doors('aeroBus'), drop=spots['aeroReturn']),
        t2=dict(board=[spots['t2ReturnD'][:3], *doors('t2ReturnE')], drop=spots['t2Shuttle']))

"""Measured horizontal control for the landside approach in terminal metres.

GSI seamlessphoto at z18 and std vector building footprints, rotated into
the T1 grid. Fit the three roof lights (72 m centres), the two setbacks and
the kerb edge independently. Orthophoto roof parallax and PBF simplification
limit inferred dimensions to roughly one or two metres. Not a survey.

Reference points and tests are in Tests/Approach.py. JR station, Airport
Review 90, pp.68–69: 15 m public passage, eaves at 18.9 m above grade.
"""
BAY=14.4
AXIS=5*BAY
HALL_HALF=99.
BROW_HALF=86.4
MID=-127.5
FRONT=MID+31.5
REAR=MID-31.5
BROW=FRONT+12.3
SPLIT=BROW+3.4
JOIN=-37.
EAVE=11.75  # 18.9 m above platform grade minus 7.15 m to the public level
SOFFIT=8.40  # Three courses, about 0.9 of one horizontal module (front view).
DROP_EDGE=-73.7
CURB_PIER_Y=(DROP_EDGE-51.)*.5
PARKING_AXIS=195.75
GATE_SHIFT=MID+96.
FRONT_SHIFT=FRONT+76.
REAR_SHIFT=REAR+116.

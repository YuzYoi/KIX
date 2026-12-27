"""Collision-only trim at the gallery openings and inset doorway returns.

All coordinates are the *material* edges in Blender metres. World adds the
body radius, including around the exposed corners. Keep the floor seams,
incline centre lines and the lift and train interaction bounds unchanged.
"""
from kit import block, world
from terminal import (B, F2, F3_PUBLIC, LINK_AXES, LINK_GLASS, ARCADE_EDGE, TOP,
                      LIMIT, DOORS, LIFT_X, LIFT_Y, LIFT_HALF, RED_AXES)
from immigration import F3
from airside import STOPS, STAIR_Y


def _guards(y,z,limit,openings):
    """Same gaps as terminal.guard_runs. The rounded handrail is 80 mm wide."""
    start=-limit
    for x,half in sorted(openings):
        if x-half>start:
            block(start,y-.041,x-half,y+.041,z)
        start=max(start,x+half)
    if start<limit:
        block(start,y-.041,limit,y+.041,z)


def _canyon():
    lift=[(LIFT_X,LIFT_HALF)]
    _guards(ARCADE_EDGE,F2,LIMIT,[(x,LINK_GLASS) for x in DOORS]+lift)
    _guards(ARCADE_EDGE,F3_PUBLIC,LIMIT,lift)
    _guards(TOP,0.,LIMIT,[(x,LINK_GLASS) for x in LINK_AXES]+[(x,LIFT_HALF) for x in RED_AXES])
    for side in (-1,1):
        x=LIMIT*side
        block(x-.041,TOP,x+.041,48.60,0.)
        for z in (F2,F3_PUBLIC):
            x=LIFT_X+side*LIFT_HALF
            block(x-.041,LIFT_Y+1.44,x+.041,ARCADE_EDGE+.024,z)


def _portals():
    # Airside edges in Blender metres. World adds the body radius.
    from immigration import (HALF, SEC, FRONT, REAR, STAIR, OPEN, BAY, EM,
                             START, IN, OUT, END, LEFT, RIGHT, MID, ENTRY, CIQ, CONNECT)
    from terminal import solid_intervals
    sides=(-1,1)
    for s in sides:
        a,b=sorted((s*7.12,s*HALF))
        for lo,hi in solid_intervals(a,b,[CIQ]):
            block(lo,FRONT-.188,hi,FRONT+.18,0.)
        a,b=sorted((s*7.12,s*SEC))
        block(a,54.,b,54.32,0.)
        x=s*7.12
        block(x-.09,FRONT-.18,x+.09,54.32,0.)
        # Short secondary wall at the head of the timber lobby.
        a,b=sorted((s*1.84,s*7.12))
        block(a,53.83,b,54.36,0.)
        # A glass guard and one continuous wall around each escalator.
        x=s*STAIR
        block(x-OPEN-.10,IN-.10,x+OPEN+.10,START-.78,0.)
        for side in sides:
            a,b=sorted((x+side*1.84,x+side*(OPEN+.10)))
            block(a,START-.78,b,START+.016,0.)
        for sign in sides:
            a,b=sorted((x+sign*1.84,x+sign*(BAY+.06)))
            block(a,IN-.18,b,IN,F3)
            u=x+sign*BAY
            block(u-.18,34.5,u+.18,IN,F3)
        a,b=sorted((s*(EM+2.4),RIGHT if s<0 else STAIR+BAY))
        block(a,MID-1.26,b,MID+1.26,F3)
        x=s*(STAIR+BAY)
        block(x-.18,10.4,x+.18,34.6,F3)
        a,b=sorted((s*(STAIR-BAY),0.))
        block(a,34.42,b,34.7,F3)
        a,b=sorted((s*1.84,s*7.04))
        block(a,FRONT-.88,b,FRONT+1.08,0.)
    block(-EM+2.4,MID-1.26,EM-2.4,MID+1.26,F3)
    block(-SEC,REAR-.25,SEC,REAR,0.)
    block(-STAIR-BAY,10.39,STAIR+BAY,10.6,F3)
    block(LEFT,OUT+.78,RIGHT,END+.10,F3)
    for s in sides:
        a,b=sorted((-STAIR+s*1.84,-STAIR+s*BAY))
        block(a,OUT-.02,b,OUT+.78,F3)
    for s in sides:
        a,b=sorted((-STAIR+s*1.84,-STAIR+s*BAY))
        block(a,END,b,END+.19,F2)
    for lo,hi in solid_intervals(END,44.6,[CONNECT]):
        block(LEFT-.01,lo,LEFT+.17,hi,F2)
    block(LEFT,44.399,RIGHT,44.6,F2)
    block(RIGHT-.04,END,RIGHT,ENTRY-3.6,F2)
    block(RIGHT-.04,ENTRY+3.6,RIGHT,44.6,F2)



def _wing():
    # The two direct lines flank the stairwell. Keep the same 2.4 m
    # clear stair width for each of the six flights and both directions.
    for run in world['ramp']:
        x,y,z,u,v,h,width,_=run
        if y==v==STAIR_Y and z==F2 and h==F3 and abs(abs(u-x)-12.)<1e-5:
            run[6]=min(2.4,width)
    for side in (-1,1):
        a,b=sorted((side*144.,side*835.6))
        block(a,88.6,b,88.696,F2)
        for stop in STOPS:
            x=side*stop
            # wingin._separation owns both ends of each arrival platform.
            a,b=sorted((x-side*16,x-side*4))
            u=x-side*16
            block(u-.06,STAIR_Y-1.42,u+.06,STAIR_Y+1.42,F3)
            for y in (STAIR_Y-1.42,STAIR_Y+1.42):
                block(a-.34,y-.136,b+.34,y+.136,F3)


def build():
    _canyon()
    _portals()
    _wing()

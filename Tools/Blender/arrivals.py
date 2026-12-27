"""T1 1F public arrivals. Refer to KAN_DW_122, daas01, JATA_2021 p.31,
ANA_International/02_jalt_27 and the Phase 1 update in Kansai Airports'
2023 NewStoreOpen presentation p.14. South international moved to the
centre. Door positions are snapped to structural bays, not a survey.
Finishes and fixtures are illustrative. The arrival logs cover a wider
window than the time on the clocks.
"""
from math import cos, sin, pi

import kit
from kit import batch, duplicate, box, beam, tube, quad, tri, sign, walk, block, spot, lightbox
from meeting import seating
from terminal import (B, F1, F2, CHROME, DARK, GLOW, TEAL, WALL, DOORS, CORE_AXES,
                      CLAIM_DOORS, solid_intervals,
                      RED_AXES, CORE_Y, OCHRE_Y, LIFT_FACE, slab, CORAL, FLIGHT_Y, ARRIVAL_BASE)

AL = 'metal:CED4D6'
RIM = 'metal:53616A'
BLACK = '18232E'
PANE = 'glass:73ABBA'
IVORY = 'wall:E7E4DD'
WARM = 'light:FFE6BB'
# North near B/C, international south near D/E, domestic at the south end.
GATES = (('north', DOORS[1]), ('south', DOORS[4]), ('dom', 9.5*B))
END = 159.  # main volume including the two wing roots; 144 m to the last grid


def series(name, xs, far, draw):
    name = 'arr.' + name
    batch(name, far)
    draw(xs[0])
    for x in xs[1:]:
        duplicate(name, (x-xs[0], 0, 0), far)


def fitting(x, y, z, w, d, h, mat):
    box((x, y, F1+z), (w, d, h), mat)


def panel(x, y, z, w, h, key, front=-1):
    sign((x, y, F1+z), w, h, (0, front), 'arr_'+key)


def applied(x,y,z,w,h,mat):
    """A thin opaque strip fixed to a panel facing the waiting hall."""
    l,r=x-w*.5,x+w*.5
    lo,hi=F1+z-h*.5,F1+z+h*.5
    quad((l,y,lo),(r,y,lo),(r,y,hi),(l,y,hi),mat)


def existing():
    # Exact footprints of terminal.canyon_repeat(), tree() and
    # canyon_details.services(). Leave both sides of each island accessible.
    walk(-END+.1, -26.55, END-.1, 3.7, F1)
    for i in range(-10, 11):
        block(B*i-.672, -.312, B*i+.672, 1.032, F1)
    for x in CORE_AXES:
        block(x-1.5, OCHRE_Y-4.48, x+1.5, OCHRE_Y+1.48, F1)
    for x in RED_AXES:
        block(x-1.5, CORE_Y-4.48, x+1.5, LIFT_FACE, F1)
    from grove import SITES as tree_wells
    for i in tree_wells:
        x = B*i - 3
        block(x-1.95, -17.2, x+1.95, -13.9, F1)
    for x in (-144.3, -98.7, -29.1, 30.5, 99.5, 145.7):
        block(x-2.75, -11.85, x+2.75, -10.42, F1)
        for s in (-1, 1):
            u = x + s*1.52
            block(u-.34, -10.06, u+.34, -8.90, F1)
            u = x + s*3.64
            block(u-.06, -9.8, u+.06, -9.68, F1)
            u = x + s*5.8
            block(u-1.31, -12.21, u+1.31, -11.39, F1)


def roots():
    # The public upper gallery stops at the final axis. On 1F the two
    # short extensions close against planted end windows instead.
    batch('arr.wing.roots',230)
    for side in (-1,1):
        a,b=sorted((WALL*side,(END+.12)*side))
        x=(a+b)/2
        slab(a,-27,b,4,F1)
        fitting(x,4.224,2.991,b-a,.435,5.982,IVORY)
        fitting(x,3.99625,.152,b-a,.0205,.304,RIM)
        fitting(x,-11.5,6.074,b-a,31.,.173,'roof:D1CBC2')
        fitting(x,-26.958,4.969,b-a,.094,2.037,'wall:D6D9D5')
        for j in range(6):
            l,r=a+(b-a)*j/6.,a+(b-a)*(j+1)/6.
            quad((l,-26.984,F1),(r,-26.984,F1),(r,-26.984,F1+3.951),(l,-26.984,F1+3.951),PANE)
            tube((l,-27,F1),(l,-27,F1+3.956),.075,CHROME)
        for z in (2.6,4.6):
            fitting(x,-27,z,b-a,.16,.085,DARK)
        for n in range(6):
            v=-24.+n*4.34
            fitting(x,v,5.965,b-a-.09,.165,.061,RIM)
            for t in (-4.32,0.,4.32):
                tube((x+t,v,F1+5.946),(x+t,v,F1+5.915),.066,GLOW,9)
        fitting(side*(END-.001),-11.5,4.993,.17,31.,1.99,'wall:D5D8D0')
        # One last half canopy beyond the colonnade, 7.8 m deep.
        x=side*(WALL+7.2+(END-WALL-7.2)/2)
        fitting(x,1.54,5.894,END-WALL-7.21,4.53,.118,'roof:D6D4CE')
    # Terminal.canyon_repeat starts a pier at the left of each full bay.
    fitting(WALL,.36,(F2-F1-.5)/2,1.3,1.3,F2-F1-.5,CORAL)


def colonnade(x):
    # Removable stainless plinths, lit arcade soffits and handrail-height
    # protection bands. A shadow joint separates adjacent fascia panels.
    fitting(x, .36, .145, 1.336, 1.336, .29, RIM)
    fitting(x, .36, .307, 1.342, 1.342, .037, AL)
    for z in (1.2, 2.52, 3.83, 5.14):
        fitting(x, .36, z, 1.31, 1.31, .013, '8A584C')
    for v in (-6, -3.6, -1.2, 1.2, 3.6, 6):
        u = x+v
        fitting(u, 1.54, 5.894, 2.38, 4.53, .118, 'roof:D6D4CE')
        for y in (2.69, -.1):
            tube((u,y,F1+5.791), (u,y,F1+5.84), .165, DARK, 10)
            tube((u,y,F1+5.785), (u,y,F1+5.795), .127, GLOW, 10)
    fitting(x, .66, 5.795, B, .121, .068, AL)
    # The diffuser seats against the carrier underside, with no overlap
    # at the exposed ends of the long run.
    box((x,.66,F1+5.75),(B,.083,.022),WARM,caps=(True,False))


def arcade():
    # Only the upper carrier and piers can repeat through every bay.
    # Split the low protection rails at the same jambs as Canyon grid.
    axes = [i*B for i in range(-10,11)]
    series('arcade', axes, 124, colonnade)
    for i,x in enumerate(axes):
        if i%7==0:
            batch('arr.arcade.rails.'+str(i//7),124)
        for v in (-6,-3.6,-1.2,1.2,3.6,6):
            for l,r in solid_intervals(x+v-1.195,x+v+1.195,CLAIM_DOORS):
                fitting((l+r)/2,3.94,.135,r-l,.065,.27,RIM)
                fitting((l+r)/2,3.95,1.016,r-l,.047,.041,AL)


def floor_marker(x):
    # Etched enamel only at the main entrances and service junctions.
    fitting(x, -.306, 2.15, .618, .038, .674, AL)
    fitting(x, -.327, 2.15, .590, .007, .644, BLACK)
    panel(x, -.332, 2.15, .575, .625, 'level')
    # Fix through the metal border, outside the square enamel face.
    for dx in (-.3015,.3015):
        for z in (1.823,2.477):
            tube((x+dx,-.325,F1+z),(x+dx,-.335,F1+z),.0055,AL,6,caps=(False,True))


def threshold(x):
    # The photographed 1F gates in arrivals_signs.arrival() are shown in
    # the open position here. Two sliding pairs, with the stop notices
    # facing the public hall. The returns fit the 7.56 x 3.12 m openings
    # through Canyon grid; leaf travel and casing depth are inferred.
    fitting(x,3.884,3.338,12.212,.144,1.216,'wall:CAD1D0')
    fitting(x,4.4005,2.92,7.56,.889,.40,'wall:DDE5E2')
    fitting(x,4.52,3.65,7.56,.65,1.06,'wall:CAD1D0')
    fitting(x,3.602,2.68,7.556,.708,.10,RIM)
    fitting(x,4.397,2.698,7.52,.882,.044,AL)
    fitting(x,4.592,2.668,7.38,.073,.016,GLOW)
    fitting(x,3.762,1.315,.079,.924,2.63,RIM)
    fitting(x,4.231,1.315,.07,.014,2.63,AL)
    fitting(x,3.588,3.305,12.225,.574,1.09,'wall:DDE5E2')
    fitting(x,2.363,4.029,12.65,3.13,.365,'wall:E0E5DE')
    fitting(x,.777,4.05,12.64,.057,.18,RIM)
    fitting(x,.751,4.049,12.56,.012,.044,WARM)
    for dx in (-5,-3,-1,1,3,5):
        fitting(x+dx,2.293,3.851,.012,2.79,.022,CHROME)
        tube((x+dx,1.36,F1+3.774),(x+dx,1.36,F1+3.842),.113,RIM,12)
        tube((x+dx,1.36,F1+3.763),(x+dx,1.36,F1+3.792),.088,GLOW,12)
    for s in (-1,1):
        u=x+1.892*s
        fitting(x+s*4.943,3.884,1.365,2.326,.144,2.73,'wall:CAD1D0')
        fitting(x+s*3.731,4.063,1.315,.098,1.564,2.63,RIM)
        fitting(x+s*3.676,4.134,1.307,.012,1.422,2.614,AL)
        for j in range(4):
            moving=j in (1,2)
            p=u+(-1 if j<2 else 1)*(1.347 if moving else 1.391)
            v=3.301 if moving else 3.449
            fitting(p,v+.032,1.318,.906,.047,2.556,'D4DAD9')
            quad((p-.461,v,F1+.154),(p+.461,v,F1+.154),
                 (p+.461,v,F1+2.57),(p-.461,v,F1+2.57),PANE)
            fitting(p,v-.023,.112,.929,.064,.159,AL)
            fitting(p,v-.021,2.571,.922,.065,.084,RIM)
            for t in (-1,1):
                fitting(p+t*.447,v-.025,1.321,.033,.071,2.628,AL)
            if moving:
                fitting(p,v-.038,1.538,.86,.017,.386,'2E3641')
                panel(p,v-.051,1.538,.336,.336,'print_stop')
            else:
                fitting(p,v-.039,1.218,.856,.018,.043,'metal:879C9F')
                fitting(p,v+.058,1.218,.856,.011,.042,AL)
                fitting(p,v+.061,.116,.912,.014,.16,RIM)
                for t in (-1,1):
                    fitting(p+t*.447,v+.056,1.321,.035,.024,2.618,AL)
        fitting(u,3.174,2.636,3.757,.226,.184,RIM)
        fitting(u,3.14,2.532,3.688,.067,.023,GLOW)
        fitting(u,3.011,2.576,.31,.137,.081,BLACK)
        fitting(u,2.938,2.56,.169,.016,.012,'light:7AFFCF')
        # Shadow joints around the laminated return and stainless plinth.
        p=x+5.283*s
        fitting(p-s*.345,3.555,1.921,2.33,.571,3.842,'wall:C5D3CF')
        fitting(p-s*.345,3.209,.426,2.326,.138,.844,'wall:E2E2DB')
        fitting(p-s*.345,3.151,.089,2.324,.15,.171,CHROME)
        fitting(p-s*.345,3.196,3.351,2.316,.132,.885,'wall:D0DEDD')
        fitting(p-s*1.075,3.167,1.895,.84,.17,2.085,'wall:DDE5E1')
        fitting(p-s*1.299,3.065,1.848,.354,.057,.561,AL)
        panel(p-s*1.299,3.032,1.848,.336,.083,'noentry')
        fitting(p,3.138,1.97,1.427,.175,1.968,BLACK)
        for edge in (-1,1):
            fitting(p+edge*.683,3.045,1.97,.037,.018,1.821,RIM)
        fitting(p,3.045,2.903,1.402,.018,.042,RIM)
        fitting(p,3.045,1.032,1.402,.018,.055,RIM)
    fitting(x,2.98,.012,7.554,.626,.024,RIM)
    for j in range(6):
        fitting(x,2.74+.079*j,.026,7.44,.026,.006,CHROME)
    # Two lanes of short, polished meet-and-greet rails. Both doors open
    # towards broad pedestrian lanes. No barriers across the main corridor.
    for dx in (-2.92, 0, 2.92):
        p = x+dx
        for y in (-1.995, -.83, .335, 1.5):
            tube((p,y,F1),(p,y,F1+.072),.113,RIM,10)
            tube((p,y,F1+.066),(p,y,F1+1.01),.037,AL,8)
        for z,r,mat in ((.24,.022,CHROME),(.619,.022,CHROME),(1.026,.048,AL)):
            tube((p,-1.995,F1+z),(p,1.5,F1+z),r,mat,10)
        for y,direction in ((-1.995,1),(1.5,-1)):
            beam((p,y,F1+.97),(p,y+direction*.081,F1+1.017),.063,.074,CHROME)


def entryways():
    series('arrival.threshold', [x for _,x in GATES], 126, threshold)
    for key,x in GATES:
        batch('arr.arrival.' + key, 158)
        lightbox((x,3.219,F1+3.279),3.255,1.084,(0,-1),'arr_'+key,
                 depth=.184,trim=.026)
        if key!='dom':
            # 2026 1F South: distinct hanging and lintel faces.
            lightbox((x,.179,F1+4.593),3.147,1.052,(0,-1),'arr_lit_'+key,
                     depth=.164,trim=.026)
            for dx in (-1.108,1.108):
                tube((x+dx,.179,F1+5.109),(x+dx,.179,F1+5.82),.019,AL,8)
                tube((x+dx,.179,F1+5.771),(x+dx,.179,F1+5.84),.058,AL,10)
        # The historical English board remains by each established camera.
        # Its companion is keyed to the same flight records, in Japanese.
        domestic=key=='dom'
        d=-1 if domestic else 1
        panel(x+d*5.283,3.041,1.97,1.32,1.81,'domestic' if domestic else 'flights')
        panel(x-d*5.283,3.041,1.97,1.32,1.81,'lcd_dom_ja' if domestic else 'lcd_intl_ja')
        # The public slab ends at y=4. The short walk strip bridges the
        # inset walk limit at y=3.7 and the reclaim/domestic floor.
        walk(x-3.67,3.64,x+3.67,5.10,F1)
        for side in (-1,1):
            def return_wall(a,b,near,far):
                l,r=sorted((x+side*a,x+side*b))
                block(l,near,r,far,F1)
            return_wall(3.773,6.114,3.02,4.)
            return_wall(3.67,3.78,3.28,4.845)
            return_wall(2.775,3.67,3.24,3.52)
        block(x-1.009,3.24,x+1.009,3.52,F1)
        block(x-.04,3.52,x+.04,4.238,F1)
        for dx in (-2.92,0,2.92):
            block(x+dx-.114, -2.11, x+dx+.114, 1.614, F1)


def bus_portal(x):
    # https://livejapan.com/zh-tw/in-kansai/in-pref-osaka/in-kansai-airport/article-a2001026/
    # B has a fixed central 1F identifier, sliding panels and grey reveals.
    # Show both openings in use. Project the same two-track arrangement
    # onto the other six ordinary doors. The original headers are retained.
    fitting(x, -26.75, 3.083, 6.83, .477, 1.124, 'wall:CC7667')
    fitting(x, -26.472, 2.531, 6.79, .143, .122, AL)
    fitting(x, -26.478, 2.451, 6.68, .069, .022, GLOW)
    frame='metal:47494A'
    for h in (.113,2.381):
        fitting(x,-26.837,h,.83,.112,.119,frame)
    quad((x-.392,-26.843,F1+.14),(x-.392,-26.843,F1+2.336),
         (x+.392,-26.843,F1+2.336),(x+.392,-26.843,F1+.14),PANE)
    for s in (-1,1):
        lightbox((x+s*2.551,-26.474,F1+3.078),.692,.352,(0,1),
                 'can_exit',depth=.084,trim=.019)
        u = x+s*1.261
        fitting(u, -26.414, 2.463, .291, .118, .11, BLACK)
        fitting(u, -26.349, 2.449, .148, .023, .018, 'light:41FFD3')
        fitting(x+s*.401,-26.833,1.225,.038,.131,2.45,frame)
        # Nested leaves stack behind a sidelight. One optical face avoids
        # tripling the glass tint in the relatively dark sheltered porch.
        fitting(x+s*3.336,-26.824,1.26,.13,.283,2.52,frame)
        for j in range(2):
            p=x+s*(2.369+.597*j)
            y=-26.711 if not j else -26.803
            quad((p-.276,y,F1+.132),(p-.276,y,F1+2.389),
                 (p+.276,y,F1+2.389),(p+.276,y,F1+.132),PANE)
            for t in (-1,1):
                fitting(p+t*.28,y,1.217,.036,.078,2.418,frame)
            for z,h,m in ((.094,.12,RIM),(1.126,.041,TEAL),
                          (1.177,.013,CHROME),(2.39,.074,AL)):
                fitting(p,y,z,.53,.069,h,m)
            for i in range(-2,3):
                fitting(p+.104*i,y,1.303,.043,.012,.044,IVORY)
        fitting(x+s*2.052,-26.826,1.222,.047,.098,2.44,frame)
        fitting(x+s*2.053,-26.928,1.228,.023,.027,2.435,CHROME)
    fitting(x,-26.788,2.478,6.58,.322,.089,frame)
    fitting(x,-26.812,.005,6.638,.534,.01,AL)
    for j in range(3):
        fitting(x,-26.983+j*.117,.011,6.604,.015,.004,frame)
    fitting(x, -25.84, .009, 6.753, 1.344, .018, '626F73')
    for j in range(20):
        fitting(x, -26.43+.063*j, .019, 6.694, .017, .004, RIM)


def glazing_e(x):
    # 2026 1F exit E photo, https://kaigai-note.com/kansai-airport-terminal1-map/
    # Use the established curb axis and keep the field just behind the
    # walk edge. A fixed closed centre leaf carries the '1F / E' vinyl.
    peach='wall:D5A88B'
    frame='metal:37393A'
    edge='metal:5C5856'
    fitting(x,-26.801,2.95,5.948,.216,.83,peach)
    fitting(x,-26.784,2.407,5.934,.236,.285,frame)
    for dx in (-2.88,2.88):
        fitting(x+dx,-26.807,1.15,.169,.206,2.3,peach)
    for dx in (-1.423,1.423):
        p=x+dx
        fitting(p,-26.669,2.898,.441,.091,.346,IVORY)
        fitting(p,-26.608,2.898,.343,.048,.352,frame)
        # The compact green exit marker is a square pictogram, without
        # the long terminal-side legend.
        panel(p,-26.581,2.898,.329,.333,'lit_E_exit',1)
        fitting(p,-26.631,2.268,.218,.092,.054,BLACK)
        fitting(p,-26.578,2.259,.105,.018,.012,'light:8BBBA9')
        fitting(p,-26.816,3.947,.062,.136,1.13,frame)
    for h in (3.394,4.495):
        fitting(x,-26.824,h,5.947,.103,.074,frame)
    # Open the pockets either side of the fixed vinyl. The four loose
    # leaves retract onto the outer panels, never across the footpath.
    for i in (-3,0,3):
        u=x+.799*i
        y=-26.665 if abs(i)<2 else -26.778
        quad((u-.393,y,F1+.096),(u-.393,y,F1+2.245),
             (u+.393,y,F1+2.245),(u+.393,y,F1+.096),'glass:9DB7BA')
        for dx in (-.381,.381):
            fitting(u+dx,y+.008,1.148,.033,.075,2.237,frame)
        fitting(u,y+.003,.075,.783,.078,.135,edge)
        fitting(u,y+.002,2.233,.784,.077,.044,frame)
    for s in (-1,1):
        for j in range(2):
            fitting(x+s*(1.944+.034*j),-26.663-.063*j,1.125,.04,.056,2.24,frame)
        for h in (.101,1.27,2.181):
            fitting(x+s*2.353,-26.653,h,.762,.052,.038,edge)
    fitting(x,-26.826,.005,5.516,.498,.01,AL)
    for y in (-26.942,-26.821,-26.697):
        fitting(x,y,.011,5.491,.013,.004,frame)

    # Two coloured outlines cut in the shape of the characters. The
    # glass remains visible through the letter openings.
    def decal(strokes,dx,z):
        for border,offset,colour in ((.011,-26.658,'F9F8EC'),(0,-26.654,'13182B')):
            # Draw the union in horizontal slices so the outline cannot
            # double over itself where two strokes join.
            parts=[(a-w/2-border,a+w/2+border,b-h/2-border,b+h/2+border)
                   for a,b,w,h in strokes]
            levels=sorted({round(v,6) for p in parts for v in p[2:]})
            for bottom,top in zip(levels,levels[1:]):
                xs=[(a,b) for a,b,c,d in parts if c<(bottom+top)/2<d]
                if not xs:
                    continue
                left=x-dx-max(b for _,b in xs)
                right=x-dx-min(a for a,_ in xs)
                low,high=F1+z+bottom,F1+z+top
                quad((right,offset,low),(left,offset,low),
                     (left,offset,high),(right,offset,high),colour)
    decal(((.011,0,.067,.352),(-.045,.101,.046,.074)), -.132,1.618)
    decal(((-.069,0,.052,.27),(.026,.11,.138,.05),(.012,.005,.11,.05)),.129,1.581)
    decal(((-.096,0,.066,.334),(.031,.135,.188,.064),
           (.021,0,.168,.057),(.031,-.135,.188,.064)),0.,1.111)
    fitting(x,-26.656,1.349,.663,.011,.014,'F5F6F2')

    # The currency counter is a recessed, closed return to the left of
    # E in the photograph. Its operator and rates are not reproduced.
    u=x+4.466
    fitting(u,-26.8,2.817,2.98,.234,1.084,peach)
    for s in (-1,1):
        fitting(u+s*1.314,-26.803,1.134,.344,.217,2.268,peach)
    fitting(u,-26.792,.383,2.287,.201,.765,'wall:CFD0CB')
    fitting(u-.33,-26.783,.794,1.624,.279,.049,edge)
    fitting(u,-26.813,1.442,2.284,.084,1.245,'wall:F4F3EF')
    fitting(u+.789,-26.689,1.029,.607,.073,1.768,'74222B')
    panel(u+.789,-26.648,1.03,.583,1.731,'panel_E_fx',1)
    fitting(u-.268,-26.766,2.03,1.562,.088,.035,GLOW)
    fitting(u-.268,-26.748,1.944,1.549,.052,.111,'31415B')
    for dx in (-.619,.582):
        fitting(u+dx,-26.756,1.573,.016,.042,.636,AL)
    fitting(u,-26.747,2.157,2.285,.134,.222,frame)
    for s in (-1,1):
        for i in range(6):
            fitting(u+s*.946,-26.668,2.072+i*.033,.355,.046,.011,edge)
        fitting(u+s*1.084,-26.692,1.437,.069,.045,1.238,edge)
    fitting(u-.248,-26.759,1.166,.713,.087,.396,frame)
    fitting(u+.411,-26.748,.938,.318,.123,.24,AL)
    fitting(u+.411,-26.677,.989,.212,.036,.018,frame)
    quad((u-1.053,-26.657,F1+.817),(u-1.053,-26.657,F1+2.054),
         (u+1.053,-26.657,F1+2.054),(u+1.053,-26.657,F1+.817),PANE)
    lightbox((u,-26.643,F1+2.794),1.116,.788,(0,1),'arr_lit_E_fx',
             depth=.096,trim=.019)
    panel(u-.302,-26.685,.462,1.517,.478,'panel_E_window',1)

    # Common fascia and three individual boxes. The distance belongs to
    # the photographed ferry sign; the terminal fit-out is schematic.
    for j in range(8):
        p=x-3.438+j*1.078
        fitting(p,-25.186,5.50,1.075,3.595,.213,peach)
        if j%2==1:
            tube((p,-25.657,F1+5.36),(p,-25.657,F1+5.399),.091,edge,12)
            tube((p,-25.657,F1+5.354),(p,-25.657,F1+5.371),.073,GLOW,12)
    fitting(x+.308,-26.873,4.929,8.59,.145,.922,frame)
    for j in range(4):
        fitting(x-3.437+j*2.503,-25.142,5.673,.066,3.599,.155,frame)
    for i,key in enumerate(('doorE','lit_E_rail','lit_E_dom')):
        u=x-2.38+i*2.749
        lightbox((u,-24.43,F1+4.023),2.62,.821,(0,1),'arr_'+key,depth=.174,trim=.025)
        for dx in (-.949,-.694,.694,.949):
            p=u+dx
            tube((p,-24.43,F1+4.427),(p,-24.43,F1+5.386),.017,AL,8)
            tube((p,-24.43,F1+5.354),(p,-24.43,F1+5.402),.064,AL,10)

    # Guide bars meet, but never overprint, the covered main strip.
    p=x+1.049
    a,b=-26.521,-7.513
    fitting(p,(a+b)/2,.006,.309,b-a,.012,'D5A94E')
    for dx in (-.106,-.035,.035,.106):
        fitting(p+dx,(a+b)/2,.015,.028,b-a-.007,.007,'ECC667')


def doors():
    series('curb', [x for k,x in zip('ABCDEFGH',DOORS) if k!='E'], 103, bus_portal)
    for letter,x in zip('ABCDEFGH',DOORS):
        batch('arr.curb.'+letter,135)
        if letter=='E':
            glazing_e(x)
            continue
        lightbox((x,-26.482,F1+3.078),3.52,1.004,(0,1),
                 'arr_door'+letter,depth=.178,trim=.038)


def stem(x,y,side):
    # One continuous bend with shared rings. Internal caps on dozens of
    # short cylinders used to create seams and a specular sawtooth.
    rings=48
    path=[]
    for i in range(rings+1):
        t=i/rings
        r=-.269*sin(t*pi/.47) if t<.47 else .406*sin((t-.47)*pi*1.526)
        path.append((y+side*r,F1+1.391+t*2.944))
    vertices,faces=[],[]
    for i,(v,h) in enumerate(path):
        a,b=path[max(0,i-1)],path[min(i+1,rings)]
        _,dy,dz=kit.unit((0,b[0]-a[0],b[1]-a[1]))
        for j in range(8):
            angle=j*pi/4
            w=.042*sin(angle)
            vertices.append((x+.042*cos(angle),v+dz*w,h-dy*w))
            if i<rings:
                p,q=i*8+j,i*8+(j+1)%8
                faces.append((p,q,q+8,p+8))
    faces.extend((tuple(reversed(range(8))),tuple(range(rings*8,rings*8+8))))
    kit.cur.add(vertices,faces,AL,len(faces)-2)


def clock(x):
    # Tall polished double curve seen at the actual north/south meeting
    # clocks. Two independent stems cross in projection, clear in depth.
    y = -10.76
    fitting(x,y,.059,.708,.74,.118,RIM)
    fitting(x,y,.124,.6,.644,.028,AL)
    for s in (-1,1):
        tube((x+s*.073,y,F1+.138),(x+s*.073,y,F1+1.391),.042,AL,8)
        stem(x+s*.073,y,s)
    tube((x-.161,y,F1+3.881),(x+.161,y,F1+3.881),.371,RIM,32)
    for s in (-1,1):
        u = x+s*.167
        tube((u-s*.011,y,F1+3.881),(u,y,F1+3.881),.35,AL,32)
        u += s*.004
        tube((u-s*.01,y,F1+3.881),(u,y,F1+3.881),.329,GLOW,32)
        for i in range(60):
            a = i*pi/30
            r,w=(.256,.009) if i%5==0 else (.289,.0037)
            def tick(radius,width):
                return (u+.004*s,y+s*(radius*sin(a)+width*cos(a)),
                        F1+3.881+radius*cos(a)-width*sin(a))
            quad(tick(r,-w),tick(r,w),tick(.308,w),tick(.308,-w),BLACK)
        hour, minute = kit.clock_hands()
        for a,r,w in ((hour,.177,.034),(minute,.245,.018)):
            beam((u+.017*s,y,F1+3.881),
                 (u+.017*s,y+s*r*sin(a),F1+3.881+r*cos(a)),w,w,BLACK)
        tube((u,y,F1+3.881),(u+s*.041,y,F1+3.881),.024,CHROME,10)
        beam((u,y,F1+3.487),(u,y,F1+3.516),.065,.052,RIM)
        tube((u-s*.071,y,F1+3.878),(u-s*.071,y+s*.398,F1+3.878),.019,CHROME)
    # Backlit almond-shaped meeting marker.
    for i in range(12):
        a,b=i*pi/12,(i+1)*pi/12
        z = F1 + 1.522 + i*.095
        # A fine stainless border sits behind a softly illuminated face.
        for s in (-1,1):
            u = x+.024*s
            l,r = .214*s*sin(a), .214*s*sin(b)
            if i:
                tri((u,y-l,z),(u,y+l,z),(u,y+r,z+.095),IVORY)
            if i<11:
                tri((u,y-l,z),(u,y+r,z+.095),(u,y-r,z+.095),IVORY)
        for s in (-1,1):
            tube((x,y+s*.214*sin(a),z),(x,y+s*.214*sin(b),z+.095),.016,AL,6)
    tube((x,y,F1+1.39),(x,y,F1+1.522),.027,CHROME)
    tube((x,y,F1+2.662),(x,y,F1+2.788),.024,CHROME)
    fitting(x,y,3.426,.192,.446,.107,AL)
    fitting(x,y,3.432,.196,.405,.078,GLOW)


def clocks():
    series('clocks', [-116.8,116.8], 92, clock)
    for x,key in ((-116.8,'N'),(116.8,'S')):
        block(x-.354,-11.13,x+.354,-10.39,F1)
        batch('arr.clock.'+key, 86)
        for s in (-1,1):
            sign((x+s*.028,-10.76,F1+2.096),.183,.728,(s,0),'arr_clock'+key)


# Reference for the service types, not measured shopfronts:
# KIX /service/delivery/baggage-checkroom, /spot/currencyexchange/7886,
# /spot/rentalwifisim/14016 and /13216. Bay fit-outs below are inferred.
SITES = {
    'bags': (-151.2, 151.2), 'delivery': (-136.8, 122.4),
    'mobile': (-93.6, 36, 93.6), 'exchange': (-64.8, -36, 64.8),
}
FINISH = {
    'bags': ('304E58', 'C89D69'), 'delivery': ('F2EAD6', '335262'),
    'mobile': ('ECF0E6', '377185'), 'exchange': ('253E4B', 'C1A575'),
}


def counter(x):
    # A common canopy tied to the 1F soffit. Nothing is mounted in the
    # walkway. Matching anchor rails allow the four different fit-outs.
    fitting(x,3.889,1.681,7.843,.13,3.362,'wall:D1CDC1')
    fitting(x,3.046,3.378,8.266,1.862,.288,IVORY)
    fitting(x,2.233,3.268,8.18,.22,.058,RIM)
    fitting(x,2.396,2.491,7.783,.306,.052,AL)
    fitting(x,2.398,2.451,7.719,.079,.035,WARM)
    for s in (-1,1):
        fitting(x+s*3.85,3.092,1.31,.222,1.548,2.62,AL)
        fitting(x+s*3.844,2.292,1.282,.137,.053,2.399,CHROME)
        fitting(x+s*3.85,3.064,.085,.225,1.605,.17,RIM)
    fitting(x,2.481,.095,7.477,.971,.19,RIM)


def fascia(x,key):
    # Powder-coated return tray, shadow gap, separate flush enamel insert.
    # The luminaire is under the head, not behind the opaque graphic.
    color,band=FINISH[key]
    fitting(x,2.333,2.883,7.832,.315,.737,'metal:'+color)
    fitting(x,2.160,2.574,7.83,.039,.033,'metal:'+band)
    fitting(x,2.160,2.904,4.151,.048,.688,RIM)
    fitting(x,2.142,2.904,4.117,.036,.656,color)
    panel(x,2.122,2.904,4.057,.636,key)
    for dx in (-3.10,-2.15,2.15,3.10):
        fitting(x+dx,2.173,2.914,.009,.009,.635,RIM)


def desk(x,w,face,oak=False):
    # Restrict even the rounded front edge to the existing collision line.
    fitting(x,2.402,.552,w,.671,.84,face)
    fitting(x,2.366,.978,w+.012,.914,.071,'DFDCD3')
    fitting(x,1.897,.968,w+.019,.068,.038,AL)
    fitting(x,2.058,.879,w-.013,.04,.026,RIM)
    if oak:
        n=round((w-.073)/.131)
        for i in range(n):
            fitting(x+.131*(i-(n-1)*.5),2.047,.532,.116,.047,.656,'C19B74')
    else:
        for i in (-1,1):
            fitting(x+i*(w/2-.055),2.057,.563,.019,.027,.741,AL)


def stand(x,key):
    # Edge-polished acrylic with a removable A5 insert.
    fitting(x,2.091,1.023,.187,.117,.019,AL)
    fitting(x,2.089,1.14,.162,.015,.226,PANE)
    panel(x,2.079,1.141,.148,.21,'print_'+key)


def plaque(x,y,z,key,w=.585):
    h=w*88/258
    fitting(x,y,z,w+.018,.025,h+.018,RIM)
    panel(x,y-.015,z,w,h,'panel_'+key)


def terminal_back(x):
    # Only the rear housing of a clerk's display is visible from arrivals.
    fitting(x,2.524,1.031,.289,.19,.034,BLACK)
    fitting(x,2.533,1.192,.079,.058,.291,RIM)
    fitting(x,2.522,1.335,.47,.052,.30,'30383D')
    fitting(x,2.486,1.312,.266,.037,.132,'3B4346')
    for i in range(3):
        applied(x,2.492,1.399+i*.016,.278,.005,BLACK)


def exchange_kiosk(x,w):
    # KIX lists an automatic exchange point on north 1F. Exact machine
    # and bank assignment are inferred. No fabricated rates on the face.
    fitting(x,2.865,1.28,w-.029,1.295,2.292,'wall:CDD3D2')
    fitting(x,2.212,1.246,1.435,.151,2.234,'metal:264653')
    fitting(x,2.126,1.103,1.036,.196,1.87,'metal:E3E3DB')
    fitting(x,2.036,1.525,.818,.062,.596,BLACK)
    fitting(x,1.997,1.531,.743,.025,.511,'263942')
    fitting(x,1.974,1.525,.735,.011,.507,PANE)
    fitting(x,1.956,1.108,1.051,.188,.131,RIM)
    fitting(x,1.942,1.184,.99,.192,.024,AL)
    for dx in (-.246,.246):
        fitting(x+dx,1.999,.868,.366,.078,.103,BLACK)
        fitting(x+dx,1.959,.905,.32,.042,.013,AL)
    for k in range(4):
        applied(x,2.024,.38+.033*k,.673,.012,RIM)
    plaque(x,2.127,2.202,'auto',.858)


def exchange(x,lot):
    # Different desk widths, equipment and glazing seams in the north,
    # central and south banks. Slots below the glass accept documents.
    face=('496674','wall:ECE5D8','395559')[lot]
    n=(2,3,2)[lot]
    w=7.46/n
    fitting(x,3.783,1.267,7.413,.068,2.35,'wall:B5B5A8')
    fitting(x,3.703,1.929,7.403,.131,.54,face)
    for i in range(n):
        u=x+w*(i-(n-1)/2)
        if lot==0 and i==1:
            exchange_kiosk(u,w)
            continue
        desk(u,w-.024,face,lot==1)
        tx=u+(.205 if lot==0 else -.19 if lot==2 else 0.)
        terminal_back(u+(.68 if lot==2 else -.68))
        stand(u+(-.884 if lot==2 else .884),'cash')
        fitting(tx,2.136,1.019,.537,.388,.011,RIM)
        fitting(tx,2.069,1.029,.455,.226,.012,AL)
        for side in (-1,1):
            fitting(tx+side*.256,2.132,1.048,.029,.383,.046,CHROME)
        # Each teller has a transaction hatch, a stainless speaking grille
        # and a separate square window number, not another glowing LCD.
        for a,b,z in ((u-w/2+.017,tx-.278,1.015),(tx-.278,tx+.278,1.176),
                      (tx+.278,u+w/2-.017,1.015)):
            quad((a,2.245,F1+z),(b,2.245,F1+z),(b,2.245,F1+2.471),
                 (a,2.245,F1+2.471),PANE)
            fitting((a+b)/2,2.245,z+.012,b-a,.042,.024,AL)
        if i:
            fitting(u-w/2,2.245,1.739,.04,.073,1.454,AL)
            fitting(u-w/2,2.384,1.249,.047,.666,.472,'9DB0B3')
        tube((tx,2.248,F1+1.492),(tx,2.210,F1+1.492),.091,AL,16)
        for k in range(-2,3):
            applied(tx,2.207,1.492+.021*k,.126-.009*k*k,.009,RIM)
        fitting(u,2.239,2.218,.245,.046,.245,AL)
        panel(u,2.214,2.218,.227,.227,'panel_window'+str(i+1))
        fitting(u,3.516,.655,w-.07,.461,1.267,'D9D9D2')
        fitting(u,3.508,1.294,w-.03,.5,.039,RIM)
        for k in range((2,4,3)[lot]):
            fitting(u+w*.33-k*.106,3.582,1.463,.087,.207,.292,
                    ('2F4859','DBC7A7','704538')[(k+i+lot)%3])


def suitcase(u,z,kind):
    color=('3F6173','894337','B08960','47464B','447C78','81838B')[kind%6]
    h=(.463,.575,.521,.652)[kind%4]
    w=(.337,.405,.421)[kind%3]
    fitting(u,3.438,z+h/2+.047,w,.279,h,color)
    for s in (-1,1):
        fitting(u+s*w*.361,3.438,z+.025,.053,.122,.05,BLACK)
        fitting(u+s*(w*.5-.023),3.292,z+h/2+.047,.018,.032,h-.073,RIM)
    for i in range(-2,3):
        applied(u+i*.049,3.295,z+h/2+.045,.012,h-.092,'metal:'+color)
    fitting(u,3.438,z+h+.066,.162,.033,.039,BLACK)
    if kind%3:
        fitting(u+.07,3.277,z+h*.8,.064,.011,.102,'E9DAC2')


def parcel(u,z,k):
    h=(.192,.317,.265,.219)[k%4]
    w=(.421,.471,.494)[k%3]
    fitting(u,3.442,z+h/2,w,.413,h,('C39D70','CFAC77','B89568')[k%3])
    fitting(u,3.442,z+h,.063,.416,.006,'DDC396')
    fitting(u,3.232,z+h-.038,.063,.008,.070,'DDC396')
    applied(u-.095,3.231,z+.081,.134,.093,'F1EEE2')
    for j in range(2):
        applied(u-.094,3.228,z+.071+j*.022,.094,.007,RIM)
    return h+.005


def luggage(x,lot,shipping):
    # Side roller bed, removable scale and a staffed counter. Parcel labels
    # and small receipt materials stay behind the existing collision line.
    side=1 if (lot+shipping)%2 else -1
    face='wall:D5D8D1' if shipping else '354E57'
    w=1.55 if shipping else 1.25
    bay=x+side*(3.733-w*.5)
    fitting(bay,2.441,.273,w-.01,1.129,.215,RIM)
    for i in range(10):
        v=1.944+.109*i
        tube((bay-w*.48,v,F1+.386),(bay+w*.48,v,F1+.386),.043,AL,8)
    for s in (-1,1):
        fitting(bay+s*(w/2-.016),2.44,.404,.034,1.16,.126,CHROME)
    u=x-side*w/2
    width=(7.45-w)/2
    for i in (-1,1):
        p=u+i*width/2
        desk(p,width-.022,face,not shipping)
        if i==-side and shipping:
            plaque(p,2.012,.577,'forms')
            # A writing mat and three shallow trays of waybills.
            fitting(p,2.193,1.02,1.121,.469,.012,'54736F')
            for j in range(3):
                q=p+side*(.732+j*.202)
                fitting(q,2.275,1.053,.18,.311,.073,RIM)
                fitting(q,2.257,1.095,.154,.264,.016,
                        ('F4E9CE','DFDACD','E6D4CC')[(j+lot)%3])
            stand(p-side*.91,'forms')
        else:
            code='delivery' if shipping else 'collect' if i==-side else 'deposit'
            terminal_back(p+side*.615)
            stand(p-side*.531,code)
            if not shipping:
                plaque(p,1.999,.578,code)
            fitting(p,2.224,1.109,.265,.287,.192,'36474A')
            fitting(p,2.075,1.154,.184,.019,.026,BLACK)
            fitting(p,2.05,1.155,.135,.074,.008,IVORY)
    # Rear racks are sized to real objects. Keep the tall cases below
    # the head and break runs with open sections rather than random noise.
    rack=x+side*(1.17-.23*lot)
    for dx in (-2.08,0,2.08):
        fitting(rack+dx,3.438,1.195,.046,.606,2.39,RIM)
    for j,h in enumerate((.188,.973,1.754)):
        fitting(rack,3.454,h-.024,4.181,.667,.048,AL)
        applied(rack,3.118,h-.023,4.178,.033,RIM)
        for k in (-3,-2,-1,1,2,3):
            seed=(j*3+k*5+lot*4+2*shipping)%13
            if seed in (0,3,8) or (j==2 and seed%2):
                continue
            p=rack+k*.54
            if shipping:
                dz=parcel(p,h,seed)
                if seed%2:
                    parcel(p,h+dz,seed+3)
            else:
                suitcase(p,h,seed)
    # Rolled packing material at delivery, luggage tags at storage.
    p=x-side*2.765
    fitting(p,3.535,.545,1.53,.565,1.09,IVORY)
    fitting(p,3.535,1.112,1.57,.58,.044,RIM)
    if shipping:
        for j in range(3):
            a=p+j*.21-.213
            tube((a,3.514,F1+1.134),(a,3.514,F1+1.871+.128*((lot+j)%3)),
                 .097,('D8D7C8','D7B387','F0EDE5')[j],10)
    else:
        for j in range(4):
            fitting(p+j*.282-.426,3.458,1.296,.227,.268,.325,
                    ('59818A','B59663','D5C5AA')[(j+lot)%3])


def lockers(x,n):
    w=n*.323
    fitting(x,2.358,1.216,w+.114,.923,2.196,'metal:C4CDD0')
    fitting(x,1.887,1.14,w+.022,.042,1.853,'263A43')
    for i in range(n):
        u=x+(i-(n-1)/2)*.323
        fitting(u,1.881,1.135,.314,.061,1.816,'metal:E7E5DC')
        for j in range(7):
            z=.352+j*.261
            # Inset finger pull with a pressed lower lip and a dark cavity.
            applied(u+.103,1.847,z,.059,.023,RIM)
            applied(u+.103,1.844,z-.008,.048,.005,AL)
            if j:
                applied(u,1.847,z-.131,.315,.009,'36494B')
    plaque(x,1.881,2.184,'locker',.598)


def mobile(x,lot):
    # Northern self-collection lockers, a central information desk with
    # hanging SIM sleeves, and a southern rental return on the other side.
    n=(10,0,5)[lot]
    side=-1 if lot==0 else 1
    w=n*.323+.235 if n else 0
    if n:
        lockers(x+side*(3.73-w*.5),n)
    p=x-side*w*.5
    width=7.44-w
    desk(p,width-.026,'wall:E4E4D9')
    fitting(p,2.038,.768,width-.089,.07,.13,'metal:326776')
    if lot!=0:
        terminal_back(p-width*.29)
        stand(p-width*.16,'sim')
    if lot==2:
        fitting(p+width*.29,2.178,1.235,.658,.465,.445,AL)
        fitting(p+width*.29,1.932,1.292,.454,.035,.076,BLACK)
        plaque(p+width*.29,1.929,1.129,'return',.341)
    if lot==0:
        # Coin/card module set into the case, rather than three lit TVs.
        fitting(p-width*.28,2.266,1.627,.807,.504,1.227,'metal:37697A')
        fitting(p-width*.28,1.998,1.613,.469,.057,.563,BLACK)
        fitting(p-width*.28,1.956,1.665,.332,.044,.263,'4E7275')
        fitting(p-width*.28,1.948,1.424,.315,.066,.047,AL)
        plaque(p-width*.28,1.991,2.022,'sim',.522)
    u=p+(.57,.48,-.05)[lot]
    count=(7,11,6)[lot]
    r=count*.253
    fitting(u,2.566,1.65,r+.118,.085,1.271,'ECE8DB')
    for j in range(3):
        z=1.247+j*.371
        fitting(u,2.501,z+.144,r,.055,.035,AL)
        for i in range(count):
            if (i+3*j+lot*2)%11==3:
                continue
            key=('sim','esim','wifi')[(j+lot+i//4)%3]
            v=u+(i-(count-1)/2)*.253
            fitting(v,2.446,z,.189,.061,.271,IVORY)
            panel(v,2.413,z,.189,.271,'print_pack_'+key)
            # The lower face of the peg bears on the top fold of the sleeve.
            fitting(v,2.426,z+.143,.014,.146,.015,RIM)


def services():
    series('counter',[x for xs in SITES.values() for x in xs],104,counter)
    for key,xs in SITES.items():
        series('service.'+key, xs, 104, lambda x: fascia(x,key))
        for lot,x in enumerate(xs):
            batch('arr.counter.'+key+'.'+str(lot),58)
            if key=='exchange':
                exchange(x,lot)
            elif key=='mobile':
                mobile(x,lot)
            else:
                luggage(x,lot,key=='delivery')
            block(x-3.964,1.834,x+3.964,4.,F1)


def end_screen(x):
    # Close the public walk at both extremities using terminal glazing
    # and a planted stone plinth. Match the built-in collision margin.
    for j in range(12):
        y = -26.71 + 2.56*j
        fitting(x,y+1.28,.289,.121,2.555,.561,RIM)
        fitting(x,y+1.28,.635,.127,2.555,.097,AL)
        fitting(x,y+1.28,1.139,.083,2.553,.052,TEAL)
        fitting(x,y+1.28,4.02,.113,2.553,.102,AL)
        fitting(x,y,2.032,.174,.093,4.064,CHROME)
        quad((x,y,F1+.576),(x,y+2.56,F1+.576),
             (x,y+2.56,F1+4.005),(x,y,F1+4.005),PANE)
        if j%3 != 1:
            continue
        fitting(x,y+1.28,.381,1.626,2.607,.762,'ABAEA6')
        fitting(x,y+1.28,.761,1.517,2.493,.042,'4B3F32')
        for k in range(57):
            a = k*2.4+j*.725+(.65 if x<0 else 0.)
            u = x+.441*sin(a)
            v = y+1.28+.922*cos(a*2.43)
            w = .112
            h = F1+1.073 + .566*((k+j)%6)/6
            p = (u+.23*cos(a),v+.196*sin(a),h)
            q = (p[0]-.093*sin(a),p[1]+.091*cos(a),h+.277)
            quad((u,v,F1+.762),(p[0]+w,p[1],h),q,(p[0]-w,p[1],h),
                 'leaf:'+('608556','396757','71945E','96AD63')[k%4])


def guidance():
    # Each bridge is on the actual exit axis. Rail directions at the
    # escalator mouths are attached to the steel of the two flights.
    for s in (-1,1):
        def rail(x):
            y = CORE_Y-5.38
            outward='arr_curb_l' if s<0 else 'arr_curb_r'
            lightbox((x,y,F1+3.35),3.298,.83,(s,0),'arr_rail',
                     outward,depth=.147,trim=.035)
            fitting(x,y,2.925,.117,3.167,.021,RIM)
            for v in (-1.16,1.16):
                tube((x,y+v,F1+3.733),(x,y+v,F2-1.13),.022,RIM,6)
                fitting(x,y+v,3.787,.117,.144,.051,RIM)
                box((x,y+v,F2-1.152),(.138,.165,.076),AL)
        xs=[x for x in DOORS if s*x>2*B]
        series('rail.'+('N' if s<0 else 'S'),xs,107,rail)
    # A separate overhead kerb marker hangs under the D bridge.
    x=DOORS[3]
    batch('arr.kerb.D',78)
    lightbox((x,-15.54,F1+3.352),3.298,.83,(0,1),'arr_lit_curb_ahead',
             depth=.147,trim=.035)
    for u in (x-1.21,x+1.21):
        tube((u,-15.54,F1+3.759),(u,-15.54,F2-1.12),.022,RIM,6)
        box((u,-15.54,F2-1.153),(.133,.11,.067),AL)

    # Portal posts fall entirely inside the two outer 1F newel shoes.
    # Opposite faces carry a destination and a level, respectively. The
    # blade stays above the small floor indicators on the central rail.
    for side in (-1,1):
        batch('arr.rail.landing.'+('N' if side<0 else 'S'),91)
        x=side*(ARRIVAL_BASE+1.315)
        y=FLIGHT_Y
        lightbox((x,y,F1+3.295),3.298,.830,(side,0),'arr_rail',
                 'arr_lit_landing1',depth=.145,trim=.031)
        fitting(x,y,3.761,.086,3.657,.104,BLACK)
        for edge in (-1,1):
            u=y+edge*1.795
            tube((x,u,F1),(x,u,F1+3.711),.023,RIM,10,caps=(False,True))
            tube((x,u,F1+.002),(x,u,F1+.064),.032,AL,10,caps=(False,True))
            for v in (2.952,3.624):
                fitting(x,u-edge*.071,v,.084,.151,.052,AL)

    # Turn the tactile strip around the shifted backs of the shafts.
    y,outer=-7.353,CORE_Y-5.38
    dx=2.42
    def strip(a,b,v):
        fitting((a+b)/2,v,.007,b-a-.003,.314,.014,'D6AC48')
        for i in (-1.5,-.5,.5,1.5):
            fitting((a+b)/2,v+i*.071,.017,b-a-.007,.028,.007,'E9C666')
    def turn(x):
        strip(x-dx+.157,x+dx-.157,outer)
        for u in (x-dx,x+dx):
            fitting(u,(y+outer)/2,.007,.314,y-outer+.314,.014,'D6AC48')
            for i in (-1.5,-.5,.5,1.5):
                fitting(u+i*.071,(y+outer)/2,.017,.028,y-outer-.314,.007,'E9C666')
                for j in (-1.5,-.5,.5,1.5):
                    for v in (y,outer):
                        fitting(u+i*.071,v+j*.071,.017,.035,.035,.007,'E9C666')
    series('strip.turns', RED_AXES, 76, turn)
    batch('arr.strip',105)
    a=-155.8
    for x in RED_AXES:
        b=x-dx-.157
        strip(a,b,y)
        a=x+dx+.157
    strip(a,155.8,y)


def trolley(u,v):
    # The cart is a standard airport part. Register one physical model and
    # vary actual lateral gaps and parked depths inside each 2.004 m corral.
    for dx,dy in ((-.224,-.298),(.224,-.298),(0,.349)):
        a,b = u+dx,v+dy
        tube((a-.031,b,F1+.087),(a+.031,b,F1+.087),.087,BLACK,10)
        tube((a-.035,b,F1+.087),(a+.035,b,F1+.087),.054,CHROME,8)
        for s in (-1,1):
            beam((a+s*.044,b,F1+.073),(a+s*.044,b+.021,F1+.205),.016,.029,RIM)
    for i in range(6):
        fitting(u+(i-2.5)*.083,v+.084,.213,.053,.748,.027,AL)
    for s in (-1,1):
        a = u+s*.241
        beam((a,v-.333,F1+.17),(a,v+.46,F1+.215),.058,.041,CHROME)
        tube((a,v-.208,F1+.21),(a,v-.433,F1+1.002),.024,AL)
        tube((a,v-.299,F1+.22),(a,v-.303,F1+.606),.018,RIM)
        for z in (.684,.891):
            tube((a,v-.337,F1+z),(a,v+.008,F1+z),.012,AL,6)
        fitting(a,v-.171,.793,.012,.337,.174,PANE)
    for dy,z,r,m in ((.451,.214,.032,TEAL),(-.434,1.002,.026,TEAL),
                     (-.448,.937,.013,DARK),(-.302,.221,.028,RIM),
                     (-.336,.682,.015,AL),(-.337,.891,.016,AL),
                     (.008,.682,.015,AL),(.008,.891,.015,AL)):
        tube((u-.263,v+dy,F1+z),(u+.263,v+dy,F1+z),r,m,6)
    for i in range(9):
        a = u+(i-4)*.059
        fitting(a,v+.008,.79,.011,.01,.212,AL)
        fitting(a,v-.165,.681,.011,.35,.01,AL)
    # Seat the backing on the two front basket rails. Leave both side
    # tubes outside the printed area, including where the shafts lean.
    fitting(u,v-.364,.774,.46,.028,.219,RIM)
    sign((u,v-.38,F1+.774),.419,.185,(0,-1),'can_plaque')


def waiting():
    xs = (-115.9,-57.75,12.67,55.07,114.4,141.39)
    offsets=(
        ((-.714,.014),(-.083,.070),(.682,.022)),
        ((-.672,.066),(.071,.043),(.724,.006)),
        ((-.706,.004),(.015,.067),(.671,.045)),
        ((-.711,.061),(-.052,.006),(.709,.071)),
        ((-.698,.029),(.062,.003),(.727,.047)),
        ((-.679,.004),(-.087,.044),(.703,.070)),
    )
    base=None
    assert len(xs)==len(offsets)
    for x,group in zip(xs,offsets):
        for dx,dy in group:
            u,v=x+dx,-4.527+dy
            if base is None:
                base=(u,v)
                batch('arr.carts',56)
                trolley(u,v)
            else:
                duplicate('arr.carts',(u-base[0],v-base[1],0),56)
        block(x-1.002,-4.99,x+1.002,-3.951,F1)
    # Reuse the existing twin seats with integrated charging outlets.
    # Translate the prototype down to 1F before instancing it.
    xs = (-152.4,-104.75,-76.5,-12.66,13.8,46.71,74.5,109.4,146.6)
    def twin_seats(x):
        seating(x,-15.78)
        kit.cur.v[:] = [(a,b,z+F1) for a,b,z in kit.cur.v]
    series('seats',xs,67,twin_seats)
    for x in xs:
        block(x-.731,-17.529,x+.731,-14.031,F1)


def build():
    existing()
    roots()
    arcade()
    series('marker', [i*B for i in (-9,-6,-3,0,1,6,9)], 61, floor_marker)
    entryways()
    doors()
    clocks()
    services()
    guidance()
    waiting()
    for x in (-END,END):
        batch('arr.ends.'+('N' if x<0 else 'S'),110)
        end_screen(x)
        for j in (1,4,7,10):
            y = -26.71 + 2.56*j + 1.28
            block(x-.819,y-1.31,x+.819,y+1.31,F1)
    spot('arrivals','1F · 国际到达大厅', 10.85,-8.66,F1,-24,9)

"""Reconstruction of the cluttered hallway in ReSTIR GI, figures 8 and 13.

The room runs from z=-3 at the far wall to z=5 behind the viewer, between
walls at x=-1.5 and x=1.5. Daylight enters through a missing balcony door on
the right. The camera faces the short end of the room, away from the opening.
"""
from math import cos, pi, sin, tau
from random import Random

from gpukit.shapes import cylinder, grain
from gpukit.vec import add, cross, mul, radial, unit

from .foliage import Foliage
from .materials import (DAMP, GLASS, INK, MIRROR, PAVING, PLANKS, PLASTER, RUST, SILVER,
                        TIMBER, WHITE)

DOOR = -2.28, -.65            # the opening in the right wall, along z
DIRECT_GATE, REAR_GATE = 1, 2  # tags for the walls that main.gpu slides
RUST_REPEAT = .58             # metres of rust texture, up and around a can


class Hall(Foliage):
    def __init__(self):
        super().__init__()
        # Separate streams, so more leaves do not reshuffle the planks.
        self.botany = Random(71)
        self.wear = Random(8)

    def build(self, red=False):
        self.floor()
        self.peeling()
        self.walls()
        self.trim()
        self.ceiling()
        self.fixtures()
        # The incoming sun crosses the room from +X. Put the red face
        # in the patch it strikes, clear of the wall mirror and loose beams.
        if red:
            self.box((-1.49, .012, -.52), (-1.395, 1.94, 1.08), (1.62, .052, .019), PLASTER)
        self.lumber()
        self.metalwork()
        self.litter()
        self.growth()
        self.rubble()

    # The room

    def floor(self):
        # Match the longitudinal joints in the scanned planks. Stagger
        # the end joints independently, with a dark subfloor in the gaps.
        self.box((-1.6, -.12, -3), (1.6, -.016, 5), INK)
        joints = [0, 132, 248, 358, 469, 573, 679, 794, 904]   # pixels of 1024
        edges = [(k+j/1024)*1.92 for k in (-1, 0, 1) for j in joints]
        for left, right in zip(edges, edges[1:]):
            if right < -1.5 or left > 1.5:
                continue
            z = -3
            while z < 5:
                end = min(5, z+self.wear.uniform(1.23, 2.83))
                y = self.wear.uniform(-.003, 0)
                tint = mul((1.19, 1.09, .96), self.wear.uniform(.87, 1.12))
                self.box((left+.001, -.019, z), (right-.001, y, end-.003), tint, PLANKS)
                z = end

    def peeling(self):
        for side, z, y, w, h in [(-1, .12, .49, .44, .27), (-1, .56, .66, .118, .19),
                                 (-1, 1.46, 2.12, .31, .64), (1, .43, 1.1, .16, .37),
                                 (1, 1.47, 2.06, .33, .17), (1, 1.71, 1.87, .11, .09),
                                 (1, -.39, 2.34, .23, .45), (-1, -2.19, 1.96, .29, .41)]:
            self.flaking(side, z, y, w, h)

    def flaking(self, side, z, y, width, height):
        """Irregular exposed substrate with a thin, lifted plaster rim."""
        def point(angle, radius, lift):
            return (side*(1.5-lift), y+height*sin(angle)*radius, z+width*cos(angle)*radius)
        center = (1.499*side, y, z)
        rings = []
        for i in range(56):
            a = tau*i/56
            r = .86+.12*sin(5*a+z)+.1*cos(9*a)+self.wear.uniform(-.14, .14)
            lift = self.wear.uniform(.002, .012)
            rings.append([point(a, r, .001), point(a, r+.015, lift), point(a, r+.084, 0)])
        for i, (a, b, c) in enumerate(rings):
            u, v, w = rings[i-1]
            self.tri(center, u, a, (.59, .49, .38), DAMP)
            self.quad(u, v, b, a, (.76, .68, .52), DAMP)
            self.quad(v, w, c, b, (1.11, 1.06, .94), PLASTER)

    def walls(self):
        far, near = DOOR
        self.box((-1.6, 0, -3.1), (1.6, 3.2, -3), (.97, .93, .89), PLASTER)
        self.box((-1.65, 0, -3), (-1.5, 3.2, 5), (.73, .69, .6), PLASTER)
        self.box((-1.6, 0, 5), (1.6, 3.2, 5.1), WHITE, PLASTER)
        # The adjacent bay catches sunlight behind the eye and bounces it back down the hall.
        self.box((1.5, 0, -3), (1.65, 3.2, far), WHITE, DAMP)
        self.solid((1.5, 0, near), (1.65, 3.2, 5), WHITE, PLASTER, REAR_GATE)
        self.box((1.5, 2.71, far), (1.65, 3.2, near), WHITE, PLASTER)
        # Exterior return wall shades the doorway. Only a narrow shaft enters at the jamb.
        self.solid((2.04, 0, -3.2), (2.17, 3.3, near), (.86, .82, .71), PLASTER, DIRECT_GATE)
        self.box((1.49, -.15, far-.01), (3.2, -.01, near+.01), WHITE, PAVING)

    def trim(self):
        for z in DOOR:
            self.box((1.39, 0, z-.06), (1.61, 2.8, z+.06), WHITE, TIMBER)
        for x in (-1.48, 1.48):
            self.box((x-.025, 0, DOOR[1] if x > 0 else -3), (x+.025, .11, 5), WHITE, TIMBER)
            self.box((x-.038, 2.93, -3), (x+.038, 3.06, 5), WHITE, TIMBER)

    def ceiling(self):
        self.box((-1.6, 3.09, -3), (1.6, 3.2, 5), INK)
        missing = [(0, 5), (3, 2), (4, 3)]
        for i in range(5):
            for j in range(14):
                if (i, j) in missing:
                    continue
                x, z = -1.5+.6*i, -3+.6*j
                y = self.rand(2.986, 3.016)
                self.box((x, y, z), (x+.592, 3.06, z+.592), mul(WHITE, self.rand(.81, 1.06)), PLASTER)

    def fixtures(self):
        tube = self.tube
        for x in (-.38, -.31, .78):   # pipes
            tube((x, 0, -2.91), (x, 3, -2.91), .032, .032, INK)
        for j in range(4):            # sagging wires
            a = (-1.48, 2.93, 1.6-j*.89)
            for i in range(1, 19):
                t = i/18
                b = (-1.48+2.96*t, 2.93-(.13+j*.07)*sin(pi*t), a[2]-.04)
                tube(a, b, .006, .006, INK, 4)
                a = b
        # Lamp: cord, neck, shade, white lining and bulb
        tube((-.14, 3, 0), (-.14, 2.36, 0), .009, .009, INK)
        tube((-.14, 2.39, 0), (-.14, 2.31, 0), .045, .075, INK, 24)
        tube((-.14, 2.31, 0), (-.14, 2.22, 0), .075, .22, INK, 32)
        tube((-.14, 2.304, 0), (-.14, 2.211, 0), .068, .219, (.65, .61, .48), 32)
        self.ball((-.14, 2.245, 0), .046, (.6, .63, .52))
        # Raised seams in the old plaster and an exposed electrical run.
        for z in (-.33, .71, 1.82):
            self.box((1.475, .11, z), (1.51, 2.96, z+.058), (.69, .68, .61), DAMP)
        tube((1.433, 1.39, -.56), (1.433, 3, -.56), .009, .009, INK)
        self.box((1.398, 1.36, -.604), (1.49, 1.48, -.52), (.57, .52, .5), RUST)
        # A small silvered wall mirror and a green glass float.
        self.box((-1.496, .58, -1.44), (-1.44, 2.25, -.58), WHITE, TIMBER)
        self.box((-1.44, .66, -1.37), (-1.43, 2.17, -.65), SILVER, MIRROR)
        self.ball((.62, .123, 1.18), .122, (3, .87, 1.73), GLASS)

    # What was left in it

    def beam(self, a, b, width, depth, tint=WHITE):
        """A board from a up to b. Chamfer the four long edges and wear the cut end."""
        w, d = width/2, depth/2
        e = min(.005, w*.25, d*.25)
        profile = [(-w+e, -d), (w-e, -d), (w, -d+e), (w, d-e),
                   (w-e, d), (-w+e, d), (-w, d-e), (-w, -d+e)]
        bottom = [add(a, (x, 0, z)) for x, z in profile]
        top = [add(b, (x, self.wear.uniform(-.014, .006), z)) for x, z in profile]
        rise = b[1]-a[1]
        lean = grain((b[0]-a[0])/rise, (b[2]-a[2])/rise)
        for i in range(8):
            self.tri(a, bottom[i-1], bottom[i], tint, TIMBER)
            self.tri(b, top[i-1], top[i], tint, TIMBER)
            self.quad(bottom[i-1], bottom[i], top[i], top[i-1], tint, TIMBER, lean)

    def lumber(self):
        rnd = self.rand
        for i in range(7):   # boards on the right, with screws
            z = .99+i*.16
            self.beam((.93, 0, z), (1.33, 1.43+rnd(-.02, .02), z-.13), .055, .145,
                      mul(WHITE, rnd(.61, 1.08)))
            for y in (.21, 1.22):
                self.ball((.93+y*.28-.027, y, z-.09*y), .009, (.45, .39, .32), RUST)
        for y in (.15, 1.16):
            x = .93+y*.28
            self.box((x, y, .86), (x+.076, y+.115, 2.04), WHITE, TIMBER)
        for i in range(5):
            self.beam((-.99, 0, 1.52), (-1.45, rnd(.6, 2.1), rnd(.65, 2.1)), .058, .079)
            self.beam((rnd(-.66, 0), 0, -2), (.88, rnd(1.45, 2.76), -2.39), .074, .086)
            self.beam((.98, 0, -.46+i*.16), (1.24, .68, -.46+i*.16), .063, .059)
        for y in (.1, .59):
            self.box((.93+y*.4, y, -.53), (1+y*.4, y+.09, .26), WHITE, TIMBER)

    def can(self, x, z, h, r, tint):
        """Rolled lip, pressed bands and a shallow impact dent below the rim."""
        count = 48
        wrap = cylinder(x, z, max(1, round(tau*r/RUST_REPEAT)), RUST_REPEAT)
        previous = None
        for y, scale in [(0, .92), (.02, .96), (.04, .96), (.06, .92), (.31, .943),
                         (.33, .967), (.35, .945), (.54, .96), (.69, .975), (.71, 1),
                         (.73, .98), (.956, 1), (.97, 1.034), (.99, 1.034), (1, .992),
                         (.94, .956)]:
            row = []
            for i in range(count):
                angle = tau*i/count
                dent = .105*max(0, 1-abs(y-.54)*3.7)*max(0, cos(angle-1.18))**15
                radius = r*(scale-dent+.008*sin(5*angle+3*y))
                row.append(add((x, h*y, z), radial(angle, radius)))
            if previous:
                for i in range(count):
                    self.quad(previous[i-1], previous[i], row[i], row[i-1], tint, RUST, wrap)
            previous = row
        for i in range(count):
            self.tri((x, h*.94, z), row[i-1], row[i], INK)

    def metalwork(self):
        self.can(-1.04, -2.49, 1.16, .36, (.38, .33, .29))
        self.can(-.97, -1.51, .28, .144, (1.26, .68, .47))
        self.can(.89, .75, .38, .174, (.62, .51, .33))
        self.can(.02, -2.61, .53, .237, WHITE)
        self.tube((-1.18, .081, .67), (-.16, .081, 1.02), .082, .082, (.24, .14, .083), 24)
        # Fallen metal lid resting on the pail, and a bowed wire handle.
        center = (.63, .184, .565)

        def edge(j):
            a = j*tau/32
            return add(center, (.141*cos(a), .177*cos(a), .226*sin(a)))

        def handle(j):
            a = j*pi/32
            return (.89+.18*cos(a), .33+.15*sin(a), .75+.097*sin(a))
        for i in range(32):
            self.tri(center, edge(i), edge(i+1), (.54, .64, .59), RUST)
            self.tube(edge(i), edge(i+1), .009, .009, INK, 5)
            self.tube(handle(i), handle(i+1), .005, .005, INK, 4)

    def litter(self):
        rnd = self.rand
        for i in range(32):    # sheets of fallen plaster
            x, z = rnd(-1.32, 1.2), rnd(-2.83, 2.1)
            a = (x, .003+i*.00022, z)
            u, v = radial(i, .18), radial(i+pi/2, .125)
            self.quad(a, add(a, u), add(add(a, u), v), add(a, v), mul(WHITE, rnd(.79, 1.53)), PLASTER)
        for i in range(560):   # dead leaves, clear of the middle of the view
            x = self.rng.choice([-1, 1])*rnd(.1, 1.42)**.89
            z = rnd(-2.7, 1.9)
            if abs(x) < .75 and z > -.44:
                continue
            a = (x, rnd(.004, .016), z)
            size = rnd(.027, .089)
            self.blade(a, radial(i, size, rnd(.006, .028)), radial(i+pi/2, size*.44), i%4, True)

    def vine(self, start, drop, spread=.18):
        """A single stem with irregular leaves, each on its own stalk."""
        rnd = self.botany.uniform
        phase, lean = rnd(0, tau), rnd(-.12, .12)
        a = start
        t = 0
        while t < drop:
            t = min(drop, t+rnd(.048, .113))
            b = add(start, (lean*t+.078*(sin(4*t+phase)-sin(phase)), -t,
                            .089*(cos(3*t+phase)-cos(phase))))
            self.tube(a, b, .0036, .0032, (.068, .081, .018), 4)
            turn = phase + t*29 + rnd(-.65, .65)
            size = spread*rnd(.35, .81)*(1-.23*(t/drop)**5)
            joint = add(b, radial(turn, rnd(.036, .112), rnd(-.021, .04)))
            self.tube(b, joint, .002, .0013, (.081, .123, .027), 3)
            pitch = rnd(.28, 1.38)
            axis = radial(turn, size*cos(pitch), -size*sin(pitch))
            roll = rnd(-.62, .62)
            side = radial(turn+pi/2)
            span = add(mul(side, cos(roll)), mul(unit(cross(axis, side)), sin(roll)))
            self.blade(joint, axis, mul(span, size*rnd(.44, .56)), self.botany.randrange(4))
            a = b

    def growth(self):
        rnd = self.rand
        for _ in range(15):    # a curtain across the doorway
            self.vine((rnd(.79, 1.53), 2.96, rnd(-2.32, -.59)), rnd(.72, 2.94), .222)
        self.vine((1.17, 2.96, .65), 1.43, .235)
        self.vine((1.07, 2.96, .61), .91, .195)
        for _ in range(14):
            self.vine((rnd(.12, 1.39), 2.99, rnd(-1.9, .1)), rnd(.13, .48), .18)
            self.fern((rnd(.38, 1.65), .01, rnd(-2.17, -.62)), rnd(.6, 1.68))
        for _ in range(5):
            self.fern((1.75, rnd(.02, .4), rnd(-2.27, -.75)), rnd(1, 2))

    def rubble(self):
        # Fallen plaster accumulates along the skirting.
        rnd = self.rand
        for _ in range(145):
            x = self.rng.choice([-1, 1])*rnd(.84, 1.41)
            z = rnd(-2.58, 1.15)
            a = (x, .002, z)
            radius = rnd(.014, .095)
            top = add(a, (0, radius*rnd(.22, .49), 0))
            corners = [add(a, radial(j*tau/5, radius*rnd(.49, 1.27))) for j in range(5)]
            for j in range(5):
                self.tri(corners[j-1], corners[j], top, (.86, .78, .67), DAMP)

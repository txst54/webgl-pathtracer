"""Leaves, vines, trees and scanned plants. All dimensions are metres, +Y is up."""
from math import cos, pi, sin, tau
from pathlib import Path

from gpukit import gltf
from gpukit.shapes import Shapes, uv
from gpukit.vec import add, cross, length, mul, radial, unit

from .materials import CEDAR, DRY_LEAF, FERN, LEAF, WHITE

MODELS = Path(__file__).resolve().parent.parent / 'models'
IVY = (.066, .23, .03)
BARK = (1.2, 1.12, 1.05)
# Where the stem meets each of the four scanned blades, down from the tip.
JOINTS = (.66, .78, .73, .75)


class Foliage(Shapes):
    def blade(self, base, axis, span, tile, dry=False):
        """Bend a cutout around its midrib and curl the tip away from the stem."""
        bend = mul(unit(cross(axis, span)), length(axis))
        # The petiole joins the notch between the two lobes, not the back edge.
        joint = JOINTS[tile]

        def vertex(u, v):
            """Position and texture coordinates. u runs across the leaf from -1 to 1."""
            t = (joint-v)/joint
            p = add(base, add(mul(axis, t), mul(span, u*(1+.14*t))))
            curl = .16*t*t - .085*abs(u) + .11*u*t
            if dry:
                curl *= .48
            return add(p, mul(bend, curl)), ((tile%2+.5+.5*u)/2, (tile//2+v)/2)

        def triangle(a, b, c):
            self.tri(a[0], b[0], c[0], WHITE, DRY_LEAF if dry else LEAF, uv(a[1], b[1], c[1]))

        for u in (-1, 0):
            for v, w in ((0, .33), (.33, joint), (joint, 1)):
                a, b, c, d = vertex(u, v), vertex(u+1, v), vertex(u+1, w), vertex(u, w)
                triangle(a, b, c)
                triangle(a, c, d)

    def ivy(self, start, drop, spread=.18):
        """A hanging vine with pairs of leaves at even steps."""
        p = start
        phase = self.rand(0, tau)
        for i in range(int(drop/.105)):
            q = add(start, (.085*sin(i*.59+phase), -.105*(i+1), .11*cos(i*.43+phase)))
            self.tube(p, q, .006, .005, IVY, 3)
            for j in [0, pi]:
                a = i*.89 + phase + j
                r = self.rand(.52, 1.16)*spread
                petiole = add(p, radial(a, .035, .01))
                self.tube(p, petiole, .002, .001, IVY, 3)
                self.blade(petiole, radial(a, r, -r*self.rand(.38, .92)),
                           radial(a+pi/2, .46*r), self.rng.randrange(4))
            p = q

    def branch(self, base, direction, size, radius, level):
        """A limb that splits in three until level 0, which carries the leaves."""
        end = add(base, mul(unit(direction), size))
        self.tube(base, end, radius, radius*.64, BARK, 9, CEDAR)
        if level:
            for _ in range(3):
                axis = radial(self.rand(0, tau), self.rand(.65, 1.4), self.rand(-.45, .77))
                self.branch(end, add(mul(unit(direction), .75), axis),
                            size*self.rand(.54, .82), radius*.59, level-1)
            return
        for _ in range(23):
            a = self.rand(0, tau)
            p = add(end, radial(a, self.rand(0, .38), self.rand(-.18, .16)))
            self.blade(p, radial(a, .19, self.rand(-.16, .04)),
                       radial(a+pi/2, .082), self.rng.randrange(4))

    def scan(self, name, index, position, scale, angle, material):
        """Place a mesh from the models folder, turned about the vertical axis."""
        mesh = gltf.read(MODELS / (name+'.gltf'), index)
        s, c = sin(angle), cos(angle)
        vertices = [add(position, mul((x*c+z*s, y, z*c-x*s), scale)) for x, y, z in mesh.positions]
        for corners in mesh.triangles():
            self.tri(*(vertices[i] for i in corners), WHITE, material,
                     uv(*(mesh.uvs[i] for i in corners)))

    def fern(self, position, scale):
        self.scan('fern_02', self.rng.choice([2, 3]), position, scale, self.rand(0, 6.28), FERN)

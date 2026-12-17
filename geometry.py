"""Build stackless bounding volume trees for the wgpudl ray queries."""
import json
import math
import random
from pathlib import Path

DIFFUSE, MIRROR, GLASS, WATER, LEAF = range(5)
ROOT = Path(__file__).resolve().parent / 'gardens'
UP = (0, 1, 0)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x*s for x in a)


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return (y*k-z*j, z*i-x*k, x*j-y*i)


def unit(a):
    return mul(a, 1 / max(1e-10, math.hypot(*a)))


def radial(angle, radius=1, y=0):
    return (radius*math.cos(angle), y, radius*math.sin(angle))


def area(lo, hi):
    x, y, z = sub(hi, lo)
    return x*y + y*z + x*z


class Scene:
    def __init__(self, seed=12):
        self.primitives = []
        self.rng = random.Random(seed)
        self.rand = self.rng.uniform

    def tri(self, a, b, c, color, kind=DIFFUSE):
        if kind == DIFFUSE:
            if color in [(.67,.53,.36),(.83,.76,.59),(.56,.16,.061)]:
                kind = 7
            elif color == (.18,.076,.03):
                kind = 9
        bounds = list(zip(a, b, c))
        self.primitives.append((tuple(map(min, bounds)), tuple(map(max, bounds)),
                                [*a, kind, *sub(b, a), 0, *sub(c, a), 0, *color, 0]))

    def ball(self, center, radius, color, kind=DIFFUSE):
        r = (radius,)*3
        self.primitives.append((sub(center, r), add(center, r),
                                [*center, kind, 0, 0, 0, radius, 0, 0, 0, 0, *color, 0]))

    def quad(self, a, b, c, d, color, kind=DIFFUSE):
        self.tri(a, b, c, color, kind)
        self.tri(a, c, d, color, kind)

    def box(self, lo, hi, color, kind=DIFFUSE):
        for axis in range(3):
            for side in (lo, hi):
                def p(u, v):
                    pt = list(side)
                    pt[(axis+1)%3] = u[(axis+1)%3]
                    pt[(axis+2)%3] = v[(axis+2)%3]
                    return tuple(pt)
                self.quad(p(lo, lo), p(hi, lo), p(hi, hi), p(lo, hi), color, kind)

    def tube(self, a, b, radius, end_radius, color, sides=7, kind=DIFFUSE):
        axis = unit(sub(b, a))
        u = unit(cross(axis, UP if abs(axis[1]) < .9 else (1, 0, 0)))
        v = cross(axis, u)
        def point(p, r, i):
            t = math.tau * i / sides
            return add(p, add(mul(u, r*math.cos(t)), mul(v, r*math.sin(t))))
        for i in range(sides):
            self.quad(point(a, radius, i), point(a, radius, i+1),
                      point(b, end_radius, i+1), point(b, end_radius, i), color, kind)

    def save(self, name):
        # Preorder threading. A missed node jumps past all its descendants.
        # Four primitives per leaf amortize the cost of reading a box.
        nodes, shapes = [], []
        def build(group):
            n = len(group)
            lo = tuple(map(min, zip(*(p[0] for p in group))))
            hi = tuple(map(max, zip(*(p[1] for p in group))))
            here = len(nodes)
            nodes.extend([*lo, 0, *hi, 0])
            if n <= 4:
                nodes[here+7] = 1 + len(shapes)//16
                for p in group:
                    shapes.extend(p[2])
                nodes[here+3] = -n
                return
            # Approximate surface area heuristic with seven candidate splits per axis.
            best = float('inf')
            for axis in range(3):
                items = sorted(group, key=lambda p: p[0][axis]+p[1][axis])
                cuts = sorted({i*n//8 for i in range(1, 8)} - {0})
                def costs(seq, ends):
                    last = 0
                    costs = []
                    for end in ends:
                        part = seq[last:end]
                        lows = [p[0] for p in part]
                        highs = [p[1] for p in part]
                        if last:
                            lows.append(lower)
                            highs.append(upper)
                        lower = tuple(map(min, zip(*lows)))
                        upper = tuple(map(max, zip(*highs)))
                        costs.append(end*area(lower, upper))
                        last = end
                    return costs
                left = costs(items, cuts)
                right = costs(items[::-1], [n-k for k in reversed(cuts)])
                for k, a, b in zip(cuts, left, reversed(right)):
                    if a+b < best:
                        best, order, cut = a+b, items, k
            build(order[:cut])
            build(order[cut:])
            nodes[here+3] = len(nodes)//8
        if not self.primitives:
            raise ValueError('No geometry')
        build(self.primitives)
        path = ROOT / (name + '.json')
        data = {k: [round(x, 6) for x in v] for k, v in [('nodes', nodes), ('shapes', shapes)]}
        path.write_text(json.dumps(data, separators=(',', ':'), allow_nan=False))
        print(name, len(shapes)//16, 'primitives,', len(nodes)//8, 'nodes', flush=True)

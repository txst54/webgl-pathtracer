"""Two original garden studies. All dimensions are metres, +Y is up."""
from math import sin, cos, pi, tau
from models import place, plant, BUST
from geometry import Scene, add, mul, sub, radial, unit, cross, UP, MIRROR, GLASS, WATER, LEAF

STONE = (.67, .53, .36)
LIME = (.83, .76, .59)
CLAY = (.56, .16, .061)
WOOD = (.18, .076, .03)
BARK = (.095, .05, .02)
INK = (.037, .043, .044)
FERN = (.12, .34, .037)
IVY = (.066, .23, .03)
MOSS = (.25, .41, .047)
SILVER = (.96, .975, .99)
CRYSTAL = (.12, .037, .015)  # absorption per metre
JADE = (.95, .17, .3)


class Garden(Scene):
    def leaf(self, base, tip, span, green):
        # A folded blade with two different normal directions along its vein.
        mid = add(base, mul(sub(tip, base), .42))
        vein = add(mid, (0, .32*sum(abs(x) for x in span), 0))
        for side in [-1, 1]:
            edge = add(mid, mul(span, side))
            self.tri(base, vein, edge, green, LEAF)
            self.tri(vein, tip, edge, green, LEAF)

    def rosette(self, root, size, n=19):
        for i in range(n):
            angle = i*2.4
            reach = size*self.rand(.64, 1.15)
            tip = add(root, radial(angle, reach*(.25+.7*i/n), reach*(1-.86*i/n)))
            green = mul(self.rng.choice([FERN, IVY, MOSS]), self.rand(.45, 1.15))
            self.leaf(root, tip, radial(angle+pi/2, reach*.14), green)

    def vine(self, start, drop, spread=.18):
        p = start
        phase = self.rand(0, tau)
        for i in range(int(drop/.105)):
            q = add(start, (.085*sin(i*.59+phase), -.105*(i+1), .11*cos(i*.43+phase)))
            self.tube(p, q, .006, .005, IVY, 3)
            for j in [0, pi]:
                a = i*.89 + phase + j
                r = self.rand(.52, 1.16)*spread
                self.leaf(p, add(p, radial(a, r, -r*.61)), radial(a+pi/2, .42*r),
                          mul(self.rng.choice([IVY, FERN, MOSS]), self.rand(.53, 1.05)))
            p = q

    def pot(self, x, y, z, size, color=CLAY):
        def at(h):
            return (x, y+h*size, z)
        for h, r, top, rt in [(0,.35,.65,.5),(.65,.54,.74,.54),(.74,.54,.74,.46)]:
            self.tube(at(h), at(top), size*r, size*rt, color, 16)
        self.tube(at(.68), at(.68), size*.49, 0, BARK, 16)
        plant(self, at(.68), size*2.05)

    def pedestal(self, x, z, h, r, kind, tint):
        w = r*.79
        self.box((x-w, 0, z-w), (x+w, h-.05, z+w), STONE)
        self.box((x-w-.04, h-.05, z-w-.04), (x+w+.04, h, z+w+.04), LIME)
        self.ball((x, h+r, z), r, tint, kind)

    def arch(self, z, width, spring, rim):
        # Keystone blocks around a semicircular opening.
        count = 19
        for i in range(count):
            a, b = pi*i/count, pi*(i+1)/count
            def point(t, r, d):
                return (r*cos(t), spring+r*sin(t), z+d)
            color = mul(STONE, self.rand(.88, 1.12))
            for d in (-.17, .17):
                self.quad(point(a,width,d), point(b,width,d), point(b,width+rim,d),
                          point(a,width+rim,d), color, 7)
            for r in (width, width+rim):
                self.quad(point(a,r,-.17), point(b,r,-.17), point(b,r,.17), point(a,r,.17), color, 7)
        for s in [-1, 1]:
            x = s*(width + rim/2)
            for y0, y1, half in [(0, spring, rim/2), (0,.16,.26),
                                 (spring-.16,spring-.06,.235), (spring-.06,spring,.28)]:
                self.box((x-half,y0,z-half), (x+half,y1,z+half), STONE)

    def arcade(self):
        self.box((-4,-.12,-10), (4,0,6), LIME, 8)
        self.box((-3.8,0,-9), (-3.55,5.5,6), CLAY)
        self.box((-3.8,0,-9), (3.8,6,-8.75), STONE)
        self.box((-4,0,5.9),(4,5.5,6.1),LIME)
        self.box((-4,5.05,-9),(3.75,5.2,6),LIME)
        # The sill conceals the courtyard. Sun washes the soffits and
        # the wall beside the viewer, leaving the subject in open shade.
        self.box((3.45,0,-9),(3.73,2.37,6),LIME)
        self.box((5.8,0,-11),(6.0,6,7),LIME)
        self.box((3.2,0,-10),(6,.06,6),LIME)
        for z in [-7.8, -4.65, -1.5, 1.65, 4.8]:
            self.arch(z, 2.06, 2.36, .36)
            for side in [-1,1]:
                for j in range(4):
                    self.vine((side*self.rand(1.57,2.4), self.rand(3.55,4.25), z+.13),
                              self.rand(.69,2.85))
                self.pot(side*2.32,0,z+.62,self.rand(.52,.9))
        for x in [-2.36, 2.36]:
            self.box((x-.11,3.58,-9),(x+.11,3.83,5), WOOD)
        for i in range(21):
            z = -9 + i*.68
            self.box((-3.62,4.87,z),(3.66,5.06,z+.105), WOOD)
        for i in range(24):
            plant(self,(self.rng.choice([-1,1])*self.rand(2.4,3.2),0,self.rand(-8,5)),self.rand(1.3,2.65))
        for i in range(6):
            plant(self,(self.rand(-2,2),0,self.rand(-8.45,-7.3)),self.rand(2,3.1))
        self.pedestal(-1.14,-.37,.55,.51,MIRROR,SILVER)
        self.pedestal(.97,.59,.52,.49,GLASS,CRYSTAL)
        self.box((-.53,0,-3.8),(.53,1.04,-2.74),STONE)
        self.box((-.6,1.04,-3.87),(.6,1.13,-2.67),LIME)
        place(self,'marble_bust_01',0,(0,1.21,-3.27),3.18,-.25,BUST)
        self.box((-3.5,.25,-6.9),(-3.47,3.4,3.8),SILVER,MIRROR)

    def branch(self, base, direction, length, radius, level):
        end = add(base, mul(unit(direction),length))
        self.tube(base,end,radius,radius*.64,BARK,6)
        if level:
            for i in range(3):
                axis = radial(self.rand(0,tau),self.rand(.65,1.4),self.rand(-.45,.77))
                self.branch(end,add(mul(unit(direction),.75),axis),
                            length*self.rand(.54,.82),radius*.59,level-1)
        else:
            for i in range(23):
                a = self.rand(0,tau)
                p = add(end,radial(a,self.rand(0,.38),self.rand(-.18,.16)))
                tint = mul(self.rng.choice([FERN, MOSS, IVY]),self.rand(.62,1.25))
                self.leaf(p,add(p,radial(a,.235,-.09)),radial(a+pi/2,.09),tint)

    def pond(self):
        # A sunken pool surrounded by cedar screens and a stepping path.
        self.box((-7,-.72,-9),(7,-.67,7),(.12,.26,.21))
        self.quad((-5,0,-7),(-5,0,5),(5,0,5),(5,0,-7),(.77,.24,.12),WATER)
        for z in (-6,4):
            self.box((-6,-.8,z),(6,.19,z+1.25),STONE)
        for side in [-1,1]:
            x = side*3.7
            self.box((x-1,-.8,-7),(x+1,.21,6),INK)
            for j in range(13):
                plant(self,(x+self.rand(-.68,.68),.2,self.rand(-5,4)),self.rand(1.75,3.05))
        for i in range(10):
            z = 4.3-i*.96
            x = .8*cos(i*.72)-.35
            self.box((x-.57,-.69,z-.4),(x+.57,.115,z+.4),mul(STONE,self.rand(.57,.92)))
        for i in range(110):
            self.ball((self.rand(-2.7,2.7),-.68,self.rand(-5,4)),self.rand(.1,.32),
                      mul(STONE,self.rand(.17,.7)))
        for i in range(9):
            x = i*1.22-4.88
            self.box((x-.065,.18,-5.84),(x+.065,3.44,-5.71),WOOD)
            if i != 8:
                self.box((x,.19,-5.93),(x+1.22,3.34,-5.86),LIME)
                for k in range(1,4):
                    xx = x+.305*k
                    self.box((xx-.012,.19,-5.84),(xx+.012,3.4,-5.8),WOOD)
        for i in range(9):
            y = .27+i*.38
            self.box((-5,y,-5.81),(5,y+.038,-5.73),WOOD)
        for z in [-5.95,-5.62,-5.26]:
            self.box((-5.3,3.38,z),(5.3,3.58,z+.33),INK)
        # A deep canopy shades the reflecting pool. The opening at the
        # far end lets sunlight strike the paper screens and tree crowns.
        self.box((-5,4.58,-2.1),(5,4.76,6),WOOD)
        for j in range(8):
            self.box((-5,4.29,j-2),(5,4.58,j-1.88),WOOD)
        for j in range(27):
            z = j*.39-6
            self.box((-4.35,.21,z),(-4.23,3.22,z+.068),WOOD)
        self.box((-4.39,3.14,-6),(-4.21,3.31,4.4),WOOD)
        for x,z in [(-2.9,-2.72),(3.25,-4.06),(-3.4,2.15)]:
            self.branch((x,.18,z),(-.14*x,1,.06),1.44,.145,4)
        self.box((-2.34,-.68,.48),(-1.36,.025,1.46), INK)
        self.ball((-1.85,.735,.97),.71,CRYSTAL,GLASS)
        self.ball((1.26,.61,-.82),.94,SILVER,MIRROR)
        self.box((1.58,-.68,.93),(2.22,.04,1.57),INK)
        self.ball((1.9,.43,1.25),.39,JADE,GLASS)
        for i in range(17):
            plant(self,(self.rand(-3.5,3.5),.19,-4.65),self.rand(.82,2.25))


if __name__ == '__main__':
    for name in ('arcade','pond'):
        scene = Garden()
        getattr(scene,name)()
        scene.save(name)

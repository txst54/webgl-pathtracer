"""Reconstruction of the cluttered hallway in ReSTIR GI, figures 8 and 13."""
from random import Random
from math import pi, sin, cos, tau
from build import Garden, INK, SILVER
from models import plant
from geometry import add, cross, unit, mul, radial, GLASS, MIRROR

WHITE = (1,1,1)
PLASTER, DAMP, RUST, TIMBER = range(10,14)


class Hall(Garden):
    def blade(self, base, axis, span, tile, dry=False):
        """Bend a cutout around its midrib and curl the tip away from the stem."""
        length = sum(v*v for v in axis)**.5
        bend = mul(unit(cross(axis,span)), length)
        # The petiole joins the notch between the two lobes, not the back edge.
        joint = (.66,.78,.73,.75)[tile]
        def vertex(u,v):
            t = (joint-v)/joint
            p = add(base,add(mul(axis,t),mul(span,u*(1+.14*t))))
            curl = .16*t*t - .085*abs(u) + .11*u*t
            if dry: curl *= .48
            return add(p,mul(bend,curl)), ((tile%2+.5+.5*u)/2,(tile//2+v)/2)
        def triangle(a,b,c):
            self.tri(a[0],b[0],c[0],(0,0,0),15 if dry else 14)
            data = self.primitives[-1][2]
            data[7],data[11] = -1-a[1][0],a[1][1]
            data[12:] = [*b[1],*c[1]]
        for u in (-1,0):
            for v,w in ((0,.33),(.33,joint),(joint,1)):
                a,b,c,d = vertex(u,v),vertex(u+1,v),vertex(u+1,w),vertex(u,w)
                triangle(a,b,c)
                triangle(a,c,d)

    def vine(self, start, drop, spread=.18):
        # Phyllotaxis and individual petioles break up regular pairs of leaves.
        rnd = self.botany.uniform
        phase, lean = rnd(0,tau),rnd(-.12,.12)
        a = start
        t = 0
        while t < drop:
            t = min(drop,t+rnd(.048,.113))
            b = add(start,(lean*t+.078*(sin(4*t+phase)-sin(phase)),-t,
                           .089*(cos(3*t+phase)-cos(phase))))
            self.tube(a,b,.0036,.0032,(.068,.081,.018),4)
            phase2 = phase + t*29 + rnd(-.65,.65)
            size = spread*rnd(.35,.81)*(1-.23*(t/drop)**5)
            joint = add(b,radial(phase2,rnd(.036,.112),rnd(-.021,.04)))
            self.tube(b,joint,.002,.0013,(.081,.123,.027),3)
            pitch = rnd(.28,1.38)
            axis = radial(phase2,size*cos(pitch),-size*sin(pitch))
            roll = rnd(-.62,.62)
            side = radial(phase2+pi/2)
            span = add(mul(side,cos(roll)),mul(unit(cross(axis,side)),sin(roll)))
            self.blade(joint,axis,mul(span,size*rnd(.44,.56)),self.botany.randrange(4))
            a = b

    def beam(self, a, b, width, depth, tint=WHITE, kind=TIMBER):
        # A sheared plank, with horizontal end cuts.
        ends = []
        for p in (a,b):
            ends.append([add(p,(x*width/2,0,z*depth/2)) for x,z in
                         [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for end in ends:
            self.quad(*end,tint,kind)
        u,v = ends
        for i in range(4):
            self.quad(u[i-1],u[i],v[i],v[i-1],tint,kind)

    def can(self, x,z,h,r,tint):
        def ring(y): return (x,y,z)
        self.tube(ring(0),ring(h),r*.9,r,tint,24,RUST)
        for y in (.01,h*.8,h):
            self.tube(ring(y),ring(y+.014),r+.008,r+.008,INK,24)
        for i in range(24):
            self.tri(ring(h-.04), add(ring(h-.04),radial(i*tau/24,r)),
                     add(ring(h-.04),radial((i+1)*tau/24,r)),INK)

    def room(self, red=False):
        self.botany = Random(71)
        box, tube, rnd = self.box, self.tube, self.rand
        # Daylight enters through the missing balcony door. The camera
        # faces the short end of the room, away from the opening.
        box((-1.6,-.12,-3),(1.6,0,5),(1.19,1.09,.96),9)
        box((-1.6,0,-3.1),(1.6,3.2,-3),(.97,.93,.89),PLASTER)
        box((-1.65,0,-3),(-1.5,3.2,5),(.73,.69,.6),PLASTER)
        box((-1.6,0,5),(1.6,3.2,5.1),WHITE,PLASTER)
        # The adjacent bay catches sunlight behind the eye and bounces it back down the hall.
        box((1.5,0,-3),(1.65,3.2,-2.28),WHITE,DAMP)
        box((1.5,0,-.65),(1.65,3.2,2.62),WHITE,PLASTER)
        box((1.5,2.71,-2.28),(1.65,3.2,-.65),WHITE,PLASTER)
        # Exterior return wall shades the doorway. Only a narrow shaft enters at the jamb.
        box((2.04,0,-3.2),(2.17,3.3,-1.03),(.86,.82,.71),PLASTER)
        box((1.49,-.15,-2.29),(3.2,-.01,-.64),WHITE,8)
        for z in (-2.28,-.65):
            box((1.39,0,z-.06),(1.61,2.8,z+.06),WHITE,TIMBER)
        for x in (-1.48,1.48):
            box((x-.025,0,-.65 if x>0 else -3),(x+.025,.11,5),WHITE,TIMBER)
            box((x-.038,2.93,-3),(x+.038,3.06,5),WHITE,TIMBER)
        box((-1.6,3.09,-3),(1.6,3.2,5),INK)
        for i in range(5):
            for j in range(14):
                x,z = -.3*5+.6*i,-3+.6*j
                if (i,j) in [(0,5),(3,2),(4,3)]: continue
                y = rnd(2.986,3.016)
                box((x,y,z),(x+.592,3.06,z+.592),mul(WHITE,rnd(.81,1.06)),PLASTER)
        for x in (-.38,-.31,.78):
            tube((x,0,-2.91),(x,3,-2.91),.032,.032,INK)
        for j in range(4):
            a = (-1.48,2.93,1.6-j*.89)
            for i in range(1,19):
                t = i/18
                b = (-1.48+2.96*t,2.93-(.13+j*.07)*sin(pi*t),a[2]-.04)
                tube(a,b,.006,.006,INK,4)
                a=b
        tube((-.14,3,0),(-.14,2.36,0),.009,.009,INK)
        tube((-.14,2.39,0),(-.14,2.31,0),.045,.075,INK,24)
        tube((-.14,2.31,0),(-.14,2.22,0),.075,.22,INK,32)
        tube((-.14,2.304,0),(-.14,2.211,0),.068,.219,(.65,.61,.48),32)
        self.ball((-.14,2.245,0),.046,(.6,.63,.52))
        # Raised seams in the old plaster and an exposed electrical run.
        for z in (-.33, .71, 1.82):
            box((1.475,.11,z),(1.51,2.96,z+.058),(.69,.68,.61),DAMP)
        tube((1.433,1.39,-.56),(1.433,3,-.56),.009,.009,INK)
        box((1.398,1.36,-.604),(1.49,1.48,-.52),(.57,.52,.5),RUST)
        # A small silvered wall mirror and an green glass float.
        box((-1.496,.58,-1.44),(-1.44,2.25,-.58),WHITE,TIMBER)
        box((-1.44,.66,-1.37),(-1.43,2.17,-.65),SILVER,MIRROR)
        self.ball((.62,.123,1.18),.122,(3,.87,1.73),GLASS)
        if red: box((1.33,0,-.58),(1.41,1.94,1.88),(1.62,.052,.019),PLASTER)
        for i in range(7):
            z=.99+i*.16
            self.beam((.93,0,z),(1.33,1.43+rnd(-.02,.02),z-.13),.055,.145,mul(WHITE,rnd(.48,.88)))
        for y in (.15,1.16):
            x=.93+y*.28
            box((x,y,.86),(x+.076,y+.115,2.04),WHITE,TIMBER)
        for i in range(5):
            self.beam((-.99,0,1.52),(-1.45,rnd(.6,2.1),rnd(.65,2.1)),.058,.079)
            self.beam((rnd(-.66,0),0,-2),(.88,rnd(1.45,2.76),-2.39),.074,.086)
            self.beam((.98,0,-.46+i*.16),(1.24,.68,-.46+i*.16),.063,.059)
        for y in (.1,.59):
            box((.93+y*.4,y,-.53),(1+y*.4,y+.09,.26),WHITE,TIMBER)
        self.can(-1.04,-2.49,1.16,.36,(.38,.33,.29))
        self.can(-.97,-1.51,.28,.144,(1.26,.68,.47))
        self.can(.89,.75,.38,.174,(.96,.73,.24))
        self.can(.02,-2.61,.53,.237,WHITE)
        tube((-1.18,.081,.67),(-.16,.081,1.02),.082,.082,(.24,.14,.083),24)
        # Fallen metal lid resting on the pail, and a bowed wire handle.
        center = (.63,.184,.565)
        for i in range(32):
            def edge(j):
                a = j*tau/32
                return add(center,(.141*cos(a),.177*cos(a),.226*sin(a)))
            self.tri(center,edge(i),edge(i+1),(.54,.64,.59),RUST)
            tube(edge(i),edge(i+1),.009,.009,INK,5)
            def handle(j):
                a = j*pi/32
                return (.89+.18*cos(a),.33+.15*sin(a),.75+.097*sin(a))
            tube(handle(i),handle(i+1),.005,.005,INK,4)
        for i in range(32):
            x,z=rnd(-1.32,1.2),rnd(-2.83,2.1)
            a=(x,.003+i*.00022,z)
            u,v=radial(i,.18),radial(i+pi/2,.125)
            self.quad(a,add(a,u),add(add(a,u),v),add(a,v),mul(WHITE,rnd(.79,1.53)),PLASTER)
        for i in range(560):
            x=self.rng.choice([-1,1])*rnd(.1,1.42)**.89
            z=rnd(-2.7,1.9)
            if abs(x)<.75 and z>-.44: continue
            a=(x,rnd(.004,.016),z)
            size = rnd(.027,.089)
            self.blade(a,radial(i,size,rnd(.006,.028)),radial(i+pi/2,size*.44),i%4,True)
        for i in range(15):
            self.vine((rnd(.79,1.53),2.96,rnd(-2.32,-.59)),rnd(.72,2.94),.222)
        self.vine((1.17,2.96,.65),1.43,.235)
        self.vine((1.07,2.96,.61),.91,.195)
        for i in range(14):
            self.vine((rnd(.12,1.39),2.99,rnd(-1.9,.1)),rnd(.13,.48),.18)
            plant(self,(rnd(.38,1.65),.01,rnd(-2.17,-.62)),rnd(.6,1.68))
        for i in range(5):
            plant(self,(1.75,rnd(.02,.4),rnd(-2.27,-.75)),rnd(1,2))

        # Fallen plaster accumulates along the skirting.
        for i in range(145):
            x = self.rng.choice([-1,1])*rnd(.84,1.41)
            z = rnd(-2.58,1.15)
            a = (x,.002,z)
            radius = rnd(.014,.095)
            top = add(a,(0,radius*rnd(.22,.49),0))
            corners = [add(a,radial(j*tau/5,radius*rnd(.49,1.27))) for j in range(5)]
            for j in range(5):
                self.tri(corners[j-1],corners[j],top,(.86,.78,.67),DAMP)


if __name__ == '__main__':
    for red in (False,True):
        scene = Hall()
        scene.room(red)
        scene.save('bleed' if red else 'corridor')

"""Reconstruction of the cluttered hallway in ReSTIR GI, figures 8 and 13."""
from random import Random
from math import pi, sin, cos, tau
from build import Garden, INK, SILVER
from models import plant
from geometry import add, cross, unit, mul, radial, GLASS, MIRROR

WHITE = (1,1,1)
PLASTER, DAMP, RUST, TIMBER = range(10,14)

DIRECT_GATE, REAR_GATE = -1, -2


class Hall(Garden):
    def gate(self, lo, hi, tint, gate_id):
        # Store the closed box in the BVH. Sliding its +Z face inward
        # always keeps the live wall inside these conservative bounds.
        self.primitives.append((lo, hi, [*lo, gate_id, *hi, 0, 0, 0, 0, 0, *tint, 0]))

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
        # Chamfer the four long edges and split off a corner at the cut end.
        w,d = width/2,depth/2
        e = min(.005,w*.25,d*.25)
        profile = [(-w+e,-d),(w-e,-d),(w,-d+e),(w,d-e),
                   (w-e,d),(-w+e,d),(-w,d-e),(-w,-d+e)]
        bottom = [add(a,(x,0,z)) for x,z in profile]
        top = [add(b,(x,self.wear.uniform(-.014,.006),z)) for x,z in profile]
        for i in range(8):
            self.tri(a,bottom[i-1],bottom[i],tint,kind)
            self.tri(b,top[i-1],top[i],tint,kind)
            self.quad(bottom[i-1],bottom[i],top[i],top[i-1],tint,kind)
            # Undo the plank's lean when projecting the wood grain.
            for _,_,data in self.primitives[-2:]:
                data[7] = -16-(b[0]-a[0])/(b[1]-a[1])
                data[11] = (b[2]-a[2])/(b[1]-a[1])

    def can(self, x,z,h,r,tint):
        # Rolled lip, pressed bands and a shallow impact dent below the rim.
        count = 48
        previous = None
        for y,scale in [(0,.92),(.02,.96),(.04,.96),(.06,.92),(.31,.943),
                        (.33,.967),(.35,.945),(.54,.96),(.69,.975),(.71,1),
                        (.73,.98),(.956,1),(.97,1.034),(.99,1.034),(1,.992),
                        (.94,.956)]:
            row = []
            for i in range(count):
                angle = tau*i/count
                dent = .105*max(0,1-abs(y-.54)*3.7)*max(0,cos(angle-1.18))**15
                radius = r*(scale-dent+.008*sin(5*angle+3*y))
                row.append(add((x,h*y,z),radial(angle,radius)))
            if previous:
                for i in range(count):
                    self.quad(previous[i-1],previous[i],row[i],row[i-1],tint,RUST)
                    # Spare channels hold the cylinder axis and a whole
                    # number of texture repeats so the wrap seam closes.
                    for _,_,data in self.primitives[-2:]:
                        data[7],data[11],data[15] = -16-x,z,max(1,round(tau*r/.58))
            previous = row
        for i in range(count):
            self.tri((x,h*.94,z),row[i-1],row[i],INK)

    def floor(self):
        # Match the longitudinal joints in the scanned planks. Stagger
        # the end joints independently, with a dark subfloor in the gaps.
        self.box((-1.6,-.12,-3),(1.6,-.016,5),INK)
        joints = [0,132,248,358,469,573,679,794,904]
        edges = [(k+j/1024)*1.92 for k in (-1,0,1) for j in joints]
        for left,right in zip(edges,edges[1:]):
            if right < -1.5 or left > 1.5: continue
            z = -3
            while z < 5:
                end = min(5,z+self.wear.uniform(1.23,2.83))
                y = self.wear.uniform(-.003,0)
                tint = mul((1.19,1.09,.96),self.wear.uniform(.87,1.12))
                self.box((left+.001,-.019,z),(right-.001,y,end-.003),tint,9)
                z = end

    def flaking(self, side, z, y, width, height):
        # Irregular exposed substrate with a thin, lifted plaster rim.
        def point(angle, radius, lift):
            return (side*(1.5-lift), y+height*sin(angle)*radius,z+width*cos(angle)*radius)
        center = (1.499*side,y,z)
        rings = []
        for i in range(56):
            a = tau*i/56
            r = .86+.12*sin(5*a+z)+.1*cos(9*a)+self.wear.uniform(-.14,.14)
            lift = self.wear.uniform(.002,.012)
            rings.append([point(a,r,.001),point(a,r+.015,lift),point(a,r+.084,0)])
        for i,(a,b,c) in enumerate(rings):
            u,v,w = rings[i-1]
            self.tri(center,u,a,(.59,.49,.38),DAMP)
            self.quad(u,v,b,a,(.76,.68,.52),DAMP)
            self.quad(v,w,c,b,(1.11,1.06,.94),PLASTER)

    def room(self, red=False):
        self.botany = Random(71)
        box, tube, rnd = self.box, self.tube, self.rand
        # Daylight enters through the missing balcony door. The camera
        # faces the short end of the room, away from the opening.
        self.wear = Random(8)
        self.floor()
        for side,z,y,w,h in [(-1,.12,.49,.44,.27),(-1,.56,.66,.118,.19),
                             (-1,1.46,2.12,.31,.64),(1,.43,1.1,.16,.37),
                             (1,1.47,2.06,.33,.17),(1,1.71,1.87,.11,.09),
                             (1,-.39,2.34,.23,.45),(-1,-2.19,1.96,.29,.41)]:
            self.flaking(side,z,y,w,h)
        box((-1.6,0,-3.1),(1.6,3.2,-3),(.97,.93,.89),PLASTER)
        box((-1.65,0,-3),(-1.5,3.2,5),(.73,.69,.6),PLASTER)
        box((-1.6,0,5),(1.6,3.2,5.1),WHITE,PLASTER)
        # The adjacent bay catches sunlight behind the eye and bounces it back down the hall.
        box((1.5,0,-3),(1.65,3.2,-2.28),WHITE,DAMP)
        self.gate((1.5,0,-.65),(1.65,3.2,5),WHITE,REAR_GATE)
        box((1.5,2.71,-2.28),(1.65,3.2,-.65),WHITE,PLASTER)
        # Exterior return wall shades the doorway. Only a narrow shaft enters at the jamb.
        self.gate((2.04,0,-3.2),(2.17,3.3,-.65),(.86,.82,.71),DIRECT_GATE)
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
        # A small silvered wall mirror and a green glass float.
        box((-1.496,.58,-1.44),(-1.44,2.25,-.58),WHITE,TIMBER)
        box((-1.44,.66,-1.37),(-1.43,2.17,-.65),SILVER,MIRROR)
        self.ball((.62,.123,1.18),.122,(3,.87,1.73),GLASS)
        if red: box((1.33,0,-.58),(1.41,1.94,1.88),(1.62,.052,.019),PLASTER)
        for i in range(7):
            z=.99+i*.16
            self.beam((.93,0,z),(1.33,1.43+rnd(-.02,.02),z-.13),.055,.145,mul(WHITE,rnd(.61,1.08)))
            for y in (.21,1.22):
                self.ball((.93+y*.28-.027,y,z-.09*y),.009,(.45,.39,.32),RUST)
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
        self.can(.89,.75,.38,.174,(.62,.51,.33))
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

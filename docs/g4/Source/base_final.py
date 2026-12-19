"""G4 common plinth. Coordinates in mm. No PCB, cable or connector solids."""
from build123d import Solid, Plane, Vector, Axis, Color

class Layout:
    def __init__(self,count=3):
        if count not in (1,3):raise ValueError("Only one or three slots are supported")
        self.count=count
        self.centers=(-27.,0.,27.) if count==3 else (0.,)
        self.ports=tuple(round(y-11.85,3) for y in self.centers)
        self.low=self.centers[0]-16.
        self.high=self.centers[-1]+11.5
        self.fasteners=tuple((s*19.75,y) for y in [v-6.15 for v in self.centers]+[self.high-3.4] for s in (-1,1))
        self.standoffs=tuple((s*14.95,y) for y in (self.low+4.75,self.high-5.00) for s in (-1,1))
        self.feet=tuple((s*14.35,y) for y in (self.low+1.60,self.high-1.60) for s in (-1,1))
        self.board=(-16.80,16.80,self.low+2.70,self.high-3.,73.95,77.45)
CENTERS=Layout().centers
PORTS=Layout().ports
FASTENERS=Layout().fasteners
STANDOFFS=Layout().standoffs
BOARD_BOX=Layout().board
def box(x,X,y,Y,z,Z):return Solid.make_box(X-x,Y-y,Z-z,Plane(origin=(x,y,z)))
def rod(x,y,z,Z,r):return Solid.make_cylinder(r,Z-z,Plane(origin=(x,y,z)))
def cone(x,y,z,Z,r,R):return Solid.make_cone(r,R,Z-z,Plane(origin=(x,y,z)))
def rounded(x,X,y,Y,z,Z,r,axis='Z'):
    s=box(x,X,y,Y,z,Z)
    return s.fillet(r,[e for e in s.edges() if abs(getattr(e.tangent_at(0),axis))>.999])
def tag(s,label,color):
    assert len(s.solids())==1 and s.is_valid, label
    a=s.solids()[0];a.label=label;a.color=Color('#'+color)
    return a
def cable_y(n):return PORTS[n]
def wrap(z,Z,g):
    return rounded(-23.4,23.4,g.low,g.high,z,Z,2.65)
def frame(g):
    # One machined shell. Underside opens toward +Z.
    a=wrap(72.1,77.90,g)
    a=a.fillet(.18,[e for e in a.edges()if abs(e.center().Z-72.10)<.002])
    a=a.cut(rounded(-22.,22.,g.low+1.4,g.high-1.4,73.45,78.1,1.45))
    a=a.fuse(*[rod(x,y,73.43,77.90,2.6)for x,y in g.fasteners],*[rod(x,y,73.43,73.95,1.65)for x,y in g.standoffs]).clean()
    holes=[]
    # Tapped bore modeled at nominal major diameter. No actual thread helix.
    for x,y in g.fasteners:
        holes.extend([rod(x,y,74.05,78.1,.80),cone(x,y,73.70,74.05,.22,.80)])
    for x,y in g.standoffs:
        holes.extend([rod(x,y,72.65,74.10,.70),cone(x,y,72.35,72.65,.15,.70)])
    for y in g.ports:
        holes.append(rounded(-24.4,-21.4,y-2.9,y+2.9,71.95,78.4,.40))
    for y in g.centers:
        for dy in [-1.0,3.40]:
            holes.append(rounded(21.4,23.8,y+dy-1.80,y+dy+1.80,74.62,76.20,.72,'X'))
        # Additional cross-flow slots opposite the cable mouth.
        holes.append(rounded(-23.8,-21.4,y-2.80,y+5.20,74.62,76.20,.72,'X'))
    return a.cut(*holes).clean()
def cover(g):
    lid=wrap(77.90,79.40,g)
    lid=lid.fillet(.22,[e for e in lid.edges()if abs(e.center().Z-79.40)<.002])
    cuts=[]
    for x,y in g.fasteners:
        cuts.append(rod(x,y,77.75,79.55,.90))
        cuts.append(cone(x,y,78.440,79.540,.90,2.00))
    for y in g.centers:
        for i in [-2,-1,0,1,2]:
            xspan=10.1-abs(i)*.83
            v=y+i*2.80
            cuts.append(rounded(-xspan,xspan,v-.66,v+.66,77.60,79.50,.65))
    return lid.cut(*cuts).clean()
def screw(x,y):
    # 4 mm overall, 90-degree seat, simplified cross recess.
    b=rod(x,y,75.48,78.340,.8).fuse(cone(x,y,75.30,75.48,.62,.8),
        cone(x,y,78.340,79.04,.8,1.5),rod(x,y,79.04,79.30,1.5)).clean()
    key=box(x-.93,x+.93,y-.18,y+.18,78.85,79.5).fuse(
        box(x-.18,x+.18,y-.93,y+.93,78.85,79.5)).clean()
    return b.cut(key).clean()
def make_base(count=3):
    g=Layout(count)
    parts=[tag(frame(g),'Q01_common_tray','355466'),tag(cover(g),'Q02_service_lid','203B4D')]
    for i,(x,y) in enumerate(g.fasteners,1):
        parts.append(tag(screw(x,y),f'Q03_M16_csk_{i:02d}','A4B6BF'))
    for i,y in enumerate(g.centers,1):
        for s in (-1,1):
            for suffix,a,b,v,V in [('A08',16.75,21.15,-11.45,-5.85),('A93',12.10,21.10,4.75,10.25)]:
                x,X=sorted((a*s,b*s))
                land=rounded(x,X,y+v,y+V,72.,72.10,.55)
                parts.append(tag(land,f'Q04_bond_{i}_{"L" if s<0 else "R"}_{suffix}','D6A05B'))
    for i,(x,y) in enumerate(g.feet,1):
        foot=rounded(x-3.40,x+3.40,y-1.20,y+1.20,79.40,80.20,1.15)
        parts.append(tag(foot,f'Q05_isolator_{i:02d}','26343B'))
    return parts
if __name__=='__main__':
    parts=make_base()
    print(len(parts),[(s.label,round(s.volume,2))for s in parts])


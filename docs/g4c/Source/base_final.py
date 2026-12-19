"""G4 closed common plinth. Coordinates in mm. No PCB, cable or connector solids."""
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
        self.mounts=tuple((s*22.10,y)for y in (self.fasteners[0][1]+2.20,self.fasteners[-1][1]-2.20)for s in (-1,1))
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
    return rounded(-24.3,24.3,g.low,g.high,z,Z,1.25)
def frame(g):
    # One machined shell. Underside opens toward +Z.
    a=wrap(72.1,77.90,g)
    a=a.cut(rounded(-22.,22.,g.low+1.4,g.high-1.4,73.45,78.1,1.45))
    a=a.fuse(*[rod(x,y,73.43,77.90,2.6)for x,y in g.fasteners],*[rod(x,y,73.43,77.90,1.95)for x,y in g.mounts],*[rod(x,y,73.43,73.95,1.65)for x,y in g.standoffs]).clean()
    holes=[]
    # Tapped bore modeled at nominal major diameter. No actual thread helix.
    for x,y in g.fasteners+g.mounts:
        holes.extend([rod(x,y,74.05,78.1,.80),cone(x,y,73.70,74.05,.22,.80)])
    for x,y in g.standoffs:
        holes.extend([rod(x,y,72.65,74.10,.70),cone(x,y,72.35,72.65,.15,.70)])
    for y in g.ports:
        # M-covered top access slot. No break through the side or the bottom lid.
        holes.append(rounded(-22.85,-22.05,y-2.45,y+2.45,71.95,73.60,.32))
        # Bottom-milled inside channel, including the extra corner relief for the thin variant.
        holes.append(rounded(-22.96,-16.70,y-2.48,y+2.48,73.45,78.30,.26))
    return a.cut(*holes).clean()
def cover(g):
    lid=wrap(77.90,79.40,g)
    cuts=[]
    for x,y in g.fasteners:
        cuts.append(rod(x,y,77.75,79.55,.90))
        cuts.append(cone(x,y,78.440,79.540,.90,2.00))
    for x,y in g.mounts:
        cuts.append(rod(x,y,77.75,79.55,.90))
    return lid.cut(*cuts).clean()
def screw(x,y):
    # 4 mm overall, 90-degree seat, simplified cross recess.
    b=rod(x,y,75.48,78.340,.8).fuse(cone(x,y,75.30,75.48,.62,.8),
        cone(x,y,78.340,79.04,.8,1.5),rod(x,y,79.04,79.30,1.5)).clean()
    key=box(x-.93,x+.93,y-.18,y+.18,78.85,79.5).fuse(
        box(x-.18,x+.18,y-.93,y+.93,78.85,79.5)).clean()
    return b.cut(key).clean()
def host(g):
    # 1.00 mm mating panel. 90 deg countersink D3.56, depth .88.
    panel=wrap(79.40,80.40,g)
    holes=[]
    for x,y in g.mounts:
        holes.extend([rod(x,y,79.20,80.50,.90),cone(x,y,79.52,80.52,.90,1.90)])
    return panel.cut(*holes).clean()
def host_screw(x,y):
    # M1.6 x 5, head top Z80.38, engagement envelope 2.52.
    a=rod(x,y,75.56,79.42,.8).fuse(cone(x,y,75.38,75.56,.62,.8),
        cone(x,y,79.42,80.12,.8,1.50),rod(x,y,80.12,80.38,1.50)).clean()
    key=box(x-.93,x+.93,y-.18,y+.18,79.93,80.50).fuse(
        box(x-.18,x+.18,y-.93,y+.93,79.93,80.50)).clean()
    return a.cut(key).clean()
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
    parts.append(tag(host(g),'M80_host_plate_100','7E949F'))
    for i,(x,y) in enumerate(g.mounts,1):
        parts.append(tag(host_screw(x,y),f'M81_host_M16x5_{i:02d}','5B7384'))
    return parts
if __name__=='__main__':
    parts=make_base()
    print(len(parts),[(s.label,round(s.volume,2))for s in parts])




"""A19 rear optical shield. Coordinates mm, +Z into the battery well."""
import math
from build123d import Solid, Plane, Vector, Wire, Face, Color
Y0=-.035
R=10.250
TOP=70.120
SKIN=70.200
BACK=70.800
BRIDGE=71.120
def _box(x,X,y,Y,z,Z):
    return Solid.make_box(abs(X-x),Y-y,Z-z,Plane(origin=(min(x,X),y,z)))
def _disc(x,y,r,z,Z):
    return Solid.make_cylinder(r,Z-z,Plane(origin=(x,y,z)))
def _link(a,b,r,z,Z):
    x,y=a;X,Y=b
    n=math.hypot(X-x,Y-y);dx=r*(y-Y)/n;dy=r*(X-x)/n
    wire=Wire.make_polygon([(x+dx,y+dy,z),(X+dx,Y+dy,z),(X-dx,Y-dy,z),(x-dx,y-dy,z)],close=True)
    return Solid.extrude(Face(wire),(0,0,Z-z)).fuse(_disc(x,y,r,z,Z),_disc(X,Y,r,z,Z)).clean()
def _section(z,Z,r=R):
    return _link((-10.25,Y0),(10.25,Y0),r,z,Z)
def _open(s,z,Z):
    return [_link((s*15.65,5.70),(s*19.30,8.75),1.21,z,Z),_disc(s*13.10,5.80,1.21,z,Z)]
def _backtools(s,z,Z):
    return [_link((s*13.10,5.80),(s*13.10,8.15),1.055,z,Z),
            _link((s*13.10,8.15),(s*16.95,9.52),1.055,z,Z),
            _box(s*16.34,s*22.,-12.,-5.29,z,Z)]
def _tag(obj,name,col):
    assert obj.is_valid and len(obj.solids())==1,(name,len(obj.solids()))
    q=obj.solids()[0]
    q.label=name
    q.color=Color('#'+col)
    return q
def make_floor():
    parts=[]
    front=_section(TOP,SKIN,10.340)
    core=_section(SKIN,BACK)
    through=[];rear=[];supports=[]
    for s in (-1,1):
        through.extend(_open(s,69.8,71.40))
        rear.extend(_backtools(s,70.05,71.40))
        # Raised support cheeks meet the A93 rear plates.
        ear=_box(s*11.59,s*15.95,4.28,7.98,70.72,BRIDGE)
        supports.append(ear.fillet(.35,[e for e in ear.edges()if abs(e.tangent_at(0).Z)>.95]))
    face=front.cut(*through).clean()
    core=core.fuse(*supports).clean().cut(*through,*rear).clean()
    parts.append(_tag(face,'A19a_floor_skin','273E49'))
    parts.append(_tag(core,'A19b_floor_carrier','385461'))
    return parts
if __name__=='__main__':
    for s in make_floor(): print(s.label,s.volume,s.bounding_box())


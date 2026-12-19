"""B07 one-piece backing for six low-profile probes. Nominal mm."""
from build123d import *
import math
def outline(box,y,Y,c=0):
    a=box(.58-c,3.52+c,y,Y,47.55-c,62.73+c).fuse(box(-3.12-c,1.50,y,Y,51.86-c,58.41+c)).clean()
    def pick(e):
        return abs(e.tangent_at(0).Y)>.99 and abs(e.center().X-.58+c)<1.e-5 and 51.<e.center().Z<59.
    outer=[e for e in a.edges() if abs(e.tangent_at(0).Y)>.99 and not pick(e)]
    a=a.fillet(1.32+c,outer)
    return a.fillet(.58-c,[e for e in a.edges() if pick(e)]).clean()
def port(box):
    return outline(box,-11.,-9.15,.13)
def base(box,yrod,y,Y,r):
    for x,z,d in [(2.05,49.015,2.24),(2.05,59.015,2.24),(-1.65,53.535,0),(-1.65,56.735,0)]:
        a=yrod(x,z,y,Y,r)
        if d:a=a.fuse(yrod(x,z+d,y,Y,r),box(x-r,x+r,y,Y,z,z+d)).clean()
        yield a
def build(box,yrod,board):
    carrier=outline(box,-10.42,-9.04)
    carrier=carrier.fillet(.15,[e for e in carrier.edges() if e.bounding_box().min.Y>-9.041])
    carrier=carrier.fuse(*base(box,yrod,-10.675,-10.40,1.22)).clean()
    film=outline(box,-10.45,-10.42,-.03).cut(*base(box,yrod,-10.50,-10.39,1.29)).clean()
    bores=[]
    for row in board['pads']:
        if not row['id'].startswith('J'):continue
        x=7.5-row['u'];z=66.4-row['v']
        def h(y,Y,r):return yrod(x,z,y,Y,r)
        tool=h(-10.80,-10.17,.985).fuse(h(-10.18,-9.87,.885),h(-9.88,-8.90,.820)).clean()
        bores.append(tool)
    carrier=carrier.cut(*bores).clean()
    lips=[e for e in carrier.edges()if e.geom_type==GeomType.CIRCLE and abs(e.center().Y+9.04)<1e-4 and abs(e.radius-.820)<1.e-5]
    assert len(lips)==6,len(lips)
    carrier=carrier.chamfer(.045,None,lips).clean()
    return carrier,film



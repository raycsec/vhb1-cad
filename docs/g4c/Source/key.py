from build123d import Edge,Wire,Face,Solid,Axis
from math import sqrt
KEY_Z=0.0
KEY_T=1.40
BACK_Z=3.92
TRAVEL=4.40
def bridge(thin=False,d=0.):
    """Nominal rear web and tangent shoulders. Set d=4.40 for swept envelope."""
    z=KEY_T
    rad=11.12
    X=10.25+sqrt(rad**2-9.40**2)
    def v(x,y):return (x,y,z)
    mid=13.25
    m=-sqrt(rad**2-(mid-10.25)**2)
    edges=[Edge.make_line(v(-10.25,-rad),v(10.25,-rad)),
           Edge.make_three_point_arc(v(10.25,-rad),v(mid,m),v(X,-9.40))]
    side=[(X,-9.40),(19.55,-9.40),(19.55,-11.72),(16.20,-11.72)]
    if thin:side.extend([(15.70,-11.78)])
    else:side.extend([(16.0,-12.12),(16.0,-14.95)])
    pts=side+[(-x,y)for x,y in side[::-1]]
    edges.extend(Edge.make_line(v(*a),v(*b))for a,b in zip(pts,pts[1:]))
    edges.append(Edge.make_three_point_arc(v(-X,-9.40),v(-mid,m),v(-10.25,-rad)))
    a=Solid.extrude(Face(Wire(edges)),(0,0,BACK_Z+d-z))
    return a
KEY_Y=-13.75
PITCH=27.0
def pad(box,rod,z,Z,face=False):
    y=KEY_Y
    p=box(-3.45,3.45,y-1.55,y+1.55,z,Z).fuse(*[rod(x,y,z,x,y,Z,1.55) for x in [-3.45,3.45]]).clean()
    if face:
        p=p.fillet(.30,[e for e in p.edges() if abs(e.center().Z-z)<1e-5])
        for x in [-1.20,0.,1.20]:
            p=p.cut(rod(x,y-.91,z-.055,x,y+.91,z-.055,.145))
    return p.clean()
def yoke(box,rod,d=0.):
    post=pad(box,rod,KEY_T,BACK_Z+d)
    return bridge(False,d).fuse(post).clean()
def add_key(add,box,rod,tag):
    add(yoke(box,rod),'C02_center_synchronizer','4C6470')
    add(pad(box,rod,0.,KEY_T,True),'C03_top_key_10mm','DB7230')

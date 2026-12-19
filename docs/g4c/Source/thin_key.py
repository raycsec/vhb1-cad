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
R=11.20
RT=sqrt(2)
def xy(t,r,z):
    return (10.38+(t+r)/RT,(t-r)/RT-.13,z)

def pad(z,Z,face=False):
    """10 mm true diagonal chord extent, circular relief concentric with the pack rim."""
    def p(t,r):return xy(t,r,z)
    lo,hi=-5.10,4.90
    outer=14.33
    top=(21.50-10.25)*RT
    bottom=11.40*RT
    a=p(lo,sqrt(R*R-lo*lo))
    b=p(hi,sqrt(R*R-hi*hi))
    v=[b,p(hi,top-hi),p(top-outer,outer),p(outer-bottom,outer),p(lo,bottom+lo),a]
    loop=Wire([Edge.make_three_point_arc(a,p(0,R),b)]+[Edge.make_line(u,w)for u,w in zip(v,v[1:])])
    sh=Solid.extrude(Face(loop),(0,0,Z-z))
    sh=sh.fillet(.23,sh.edges().filter_by(Axis.Z))
    if face:
        sh=sh.fillet(.16,[e for e in sh.edges()if abs(e.center().Z-z)<1e-5])
    return sh

def yoke(box=None,rod=None,d=0.):
    post=pad(KEY_T,BACK_Z+d)
    return bridge(True,d).fuse(post).clean()
def add_key(add,box,rod,tag):
    add(yoke(box,rod),'C02_hidden_synchronizer','566B77')
    face=pad(0.,KEY_T,True)
    for t in (-1.32,0.,1.32):
        face=face.cut(rod(*xy(t,11.72,-.04),*xy(t,13.90,-.04),.13))
    add(face.clean(),'C03_diagonal_key_10mm','ED882E')

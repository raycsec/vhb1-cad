"""G3 inlet, dimensions in mm.  +Z is insertion and actuation.  Only C* moves."""
from build123d import Edge,Wire,Face,Solid,Axis
from math import sqrt

KEY_Z=-9.15
BACK_Z=-.61
TRAVEL=4.40
R=11.20
RT=sqrt(2)
def xy(t,r,z):
    return (10.25+(t+r)/RT,(t-r)/RT,z)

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

def yoke(box,d=0):
    # d=TRAVEL constructs a conservative full-stroke envelope for checking.
    v=[box(-17.35,13.20,-11.68,-11.12,-3.40,.75+d),
       box(13.20,17.35,-11.68,-11.12,-2.70,.75+d),
       box(-17.35,-16.00,-11.68,-9.65,-3.40,.75+d),
       box(16.00,17.35,-11.68,-9.65,-2.70,.75+d),
       box(-19.55,-17.35,-11.68,-9.45,-3.40,BACK_Z+d),
       box(17.35,19.55,-11.68,-9.45,-2.70,BACK_Z+d)]
    return v[0].fuse(*v[1:],pad(KEY_Z if d else -8.15,BACK_Z+d)).clean()

def guard(box):
    # Dark front return lip. Right-hand corner is stepped back so the pad remains accessible.
    v=[box(-21.90,13.06,-11.94,-11.76,-3.85,5.30),
       box(13.06,21.90,-11.94,-11.76,-3.05,5.30),
       box(-21.90,13.06,-11.76,-11.10,-3.85,-3.40),
       box(-21.90,-17.10,-11.76,-9.34,-3.85,-3.40),
       box(13.34,21.90,-11.76,-11.53,-3.05,-2.70),
       box(-21.90,-19.62,-11.76,-6.40,-3.85,5.30),
       box(21.64,21.90,-11.76,-4.04,-3.05,5.30),
       box(19.62,21.64,-11.76,-6.40,3.94,5.30)]
    return v[0].fuse(*v[1:]).clean()

def add_key(add,box,rod,tag):
    """Called from frame(), in place of C02_press_bar. C01 ends at Z = -0.61."""
    add(yoke(box),'C02_hidden_synchronizer','566B77')
    face=pad(KEY_Z,-8.15,True)
    for t in (-1.32,0,1.32):
        face=face.cut(rod(*xy(t,11.72,KEY_Z-.04),*xy(t,13.90,KEY_Z-.04),.13))
    add(face.clean(),'C03_diagonal_key_10mm','ED882E')
    add(guard(box),'A21_entrance_guard','415661')

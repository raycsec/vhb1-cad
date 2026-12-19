"""G4 top button. Local +Z goes down. Duplicate once per bay at pitch 27.00 in Y."""
from build123d import Axis
KEY_Z=-8.80
KEY_Y=-13.75
KEY_T=1.0
TRAVEL=4.40
PITCH=27.
def pad(box,rod,z,Z,face=False):
    y=KEY_Y
    p=box(-3.45,3.45,y-1.55,y+1.55,z,Z).fuse(*[rod(x,y,z,x,y,Z,1.55) for x in [-3.45,3.45]]).clean()
    if face:
        p=p.fillet(.30,[e for e in p.edges() if abs(e.center().Z-z)<1e-5])
        for x in [-1.20,0.,1.20]:
            p=p.cut(rod(x,y-.91,z-.055,x,y+.91,z-.055,.145))
    return p.clean()
def yoke(box,rod,d=0.):
    # d = TRAVEL extends all rear faces to form a conservative swept envelope.
    v=[box(-17.35,17.35,-11.68,-11.12,-3.40,.75+d),
       box(-5.,5.,-15.30,-11.12,-3.40,.75+d),
       pad(box,rod,KEY_Z if d else KEY_Z+KEY_T,-3.40+d)]
    for s in [-1,1]:
        v.extend([box(*sorted((s*16.00,s*17.35)),-11.68,-9.65,-3.40,.75+d),
                  box(*sorted((s*17.35,s*19.55)),-11.68,-9.45,-3.40,-.61+d)])
    return v[0].fuse(*v[1:]).clean()
def guard(box):
    # Symmetric return stops and local guide under the key. No feature extends beyond Z 5.30.
    v=[box(-21.90,21.90,-11.94,-11.10,-3.85,-3.40),
       box(-5.52,5.52,-15.70,-15.46,-3.85,5.30)]
    for s in [-1,1]:
        def side(a,b,y,Y,z,Z):return box(*sorted((s*a,s*b)),y,Y,z,Z)
        v.extend([side(5.16,21.90,-11.94,-11.76,-3.40,5.30),
                  side(5.16,5.52,-15.46,-11.94,-3.85,5.30),
                  side(17.10,21.90,-11.10,-9.34,-3.85,-3.40),
                  side(19.62,21.90,-11.76,-6.40,-3.40,5.30)])
    return v[0].fuse(*v[1:]).clean()
def add_key(add,box,rod,tag):
    add(yoke(box,rod),'C02_center_synchronizer','4C6470')
    add(pad(box,rod,KEY_Z,KEY_Z+KEY_T,True),'C03_top_key_10mm','DB7230')
    add(guard(box),'A21_key_guide','3F555F')

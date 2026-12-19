"""XM2 widened one-piece G4 follower, same left running flank and stroke.
Call make_xm2(blade, pin) after making the standard bore and D-pin solids.
No side effects when imported. Direct invocation accepts an X01/X02 STEP.
"""
from build123d import Solid,Plane,Face,Wire,Edge,Color,export_step,import_step
from pathlib import Path
from math import sqrt
import sys

def make_xm2(blade,pin,extra=.100,root_radius=.120):
    """Return a single unlabelled built-in-coordinate solid, mm."""
    # Remove the previous exposed head before making the extended one.
    if pin is None:raw=blade.solids()[0]
    else:
        flush=pin.intersect(Solid.make_box(4,.50,4,Plane(origin=(-1,-10.96,13.5)))).solids()[0]
        raw=blade.fuse(flush).clean().solids()[0]
    # Keep the full original Y=-10.46 blade face and add a rightward capsule.
    x,z,y=.40,15.41,-10.50
    r=.70; flat=.45; u=sqrt(r*r-flat*flat)
    a=(x-u,y,z+flat);b=(x,y,z-r);c=(x+extra,y,z-r);d=(x+extra+u,y,z+flat)
    edges=[Edge.make_three_point_arc(a,(x-r,y,z),b),Edge.make_line(b,c),
           Edge.make_three_point_arc(c,(x+extra+r,y,z),d),Edge.make_line(d,a)]
    boss=Solid.extrude(Face(Wire(edges)),(0,-9.58-y,0))
    solid=raw.fuse(boss).clean().solids()[0]
    def shoulder(e):
        q=e.bounding_box();o,p=q.min,q.max
        return abs(o.Y+10.46)<1e-5 and abs(p.Y+10.46)<1e-5 and o.X>-.31 and p.X<1.11+extra and o.Z>14.70 and p.Z<15.87
    blend=[e for e in solid.edges() if shoulder(e)]
    assert len(blend)>=4,[(e.length,e.center()) for e in blend]
    res=solid.fillet(root_radius,blend).clean()
    assert res.is_valid and len(res.solids())==1
    return res.solids()[0]
def leaves(s):
    if not s.children:yield s
    for a in s.children:yield from leaves(a)
if __name__=='__main__':
    items=list(leaves(import_step(sys.argv[1])))
    get=lambda k:next(s for s in items if s.label.startswith(k)).solids()[0]
    mono=make_xm2(get('X01_'),get('X02_'))
    mono.label='X01_XM2_reinforced_slider';mono.color=Color('#B19B73')
    path=Path(__file__).parent/'XM2_7075_R012.step'
    export_step(mono,path)
    check=import_step(path)
    assert check.is_valid and len(check.solids())==1
    print('valid',check.volume,len(check.faces()))




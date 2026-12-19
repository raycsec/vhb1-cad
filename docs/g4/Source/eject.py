"""G4 twin side ejectors. Millimetres, A3.3 pack frame, +Z inwards.

e is the ejection carriage displacement from the seated contact position.
The cranked rods retract the ejector shoes by pulling from two side pockets.
H91 is a spring sweep envelope. A91 includes a keyed anti-rotation channel.
"""
from functools import lru_cache
from math import hypot
from build123d import Solid, Plane, Face, Wire, Location, Color

CX, CY = 19.30, 8.75
PX, PY = 15.65, 5.70
SLEEVE = 10.88
EJECT_LIMIT, PRESS_LIMIT = -4.50, 1.56
SPRING_RATE = 78500 * .32**4 / (8 * 2.40**3 * 34)
SPRING_FREE = 29.10


def _box(x1, x2, y1, y2, z1, z2):
    return Solid.make_box(abs(x2-x1), y2-y1, z2-z1,
                          Plane(origin=(min(x1,x2),y1,z1)))


def _rod(x, y, r, z1, z2):
    return Solid.make_cylinder(r, z2-z1, Plane(origin=(x, y, z1)))


def _shoe(sign, radius, z1, z2, ends=((CX, CY), (PX, PY))):
    """Rounded straight strap, centred on the guide axis and the pack pad."""
    a, b = [(sign*x,y) for x,y in ends]
    ln = hypot(a[0]-b[0], a[1]-b[1])
    u, v = (a[1]-b[1])*radius/ln, (b[0]-a[0])*radius/ln
    points = [(a[0]+u,a[1]+v,z1),(b[0]+u,b[1]+v,z1),
              (b[0]-u,b[1]-v,z1),(a[0]-u,a[1]-v,z1)]
    bridge = Solid.extrude(Face(Wire.make_polygon(points,close=True)),(0,0,z2-z1))
    return bridge.fuse(_rod(*a,radius,z1,z2),_rod(*b,radius,z1,z2)).clean()


def shell_cuts():
    """Cut these two narrow windows in the R10.88 outer shell before assembly."""
    return [_shoe(sign, 1.30, 63.70, 71.12) for sign in (-1,1)]


def _tag(body, key, color):
    assert len(body.solids()) == 1 and body.is_valid, key
    solid = body.solids()[0]
    solid.label, solid.color = key, Color('#'+color)
    return solid


def _place(body, dz):
    solid = body.moved(Location((0,0,dz)))
    solid.label, solid.color = body.label, body.color
    return solid


@lru_cache(maxsize=1)
def _geometry():
    fixed, movable = [], []
    for sign, suffix in ((-1,'L'), (1,'R')):
        x = sign*CX
        def billet(z0,z1):
            blank = _box(sign*16.70,sign*21.65,5.90,10.80,z0,z1)
            blank = blank.fillet(.45,[e for e in blank.edges() if abs(e.tangent_at(0).Z)>.95])
            return blank.cut(_rod(sign*10.25,0,SLEEVE,z0-1,z1+1)).clean()
        # Front-loaded barrel. The long bore also guides the moving piston.
        cartridge = billet(39.50,71.12)
        cartridge = cartridge.cut(_rod(x,CY,1.50,39.00,62.30),
                                  _rod(x,CY,.80,62.29,64.0),
                                  _shoe(sign,1.30,63.70,71.60)).clean()
        fixed.append(_tag(cartridge,'A91_guide_'+suffix,'6B8490'))
        fixed.append(_tag(billet(38.50,39.50),'A92_travel_stop_'+suffix,'3D5762'))
        # Closed back with a separate compression land at the 1.56 overtravel stop.
        plate = _box(sign*11.50,sign*21.65,4.20,10.80,71.12,72.00)
        plate = plate.fillet(.45,[e for e in plate.edges() if abs(e.tangent_at(0).Z)>.95])
        seat = _rod(sign*13.10,5.80,1.15,69.96,71.22)
        # A return rib carries stop load to the curved land and avoids the sliding shoe.
        rib1 = _shoe(sign,1.00,70.22,71.24,((13.10,5.80),(13.10,8.15)))
        rib2 = _shoe(sign,1.00,70.22,71.24,((13.10,8.15),(16.95,9.52)))
        rib = rib1.fuse(rib2).clean().intersect(_rod(sign*10.25,0,SLEEVE,70,71.5)).solids()[0]
        rib = rib.cut(_shoe(sign,1.30,70,71.5)).clean()
        fixed.append(_tag(plate.fuse(seat,rib).clean(),'A93_rear_bridge_'+suffix,'415E71'))
        # The 0.20 low-friction insert faces the battery. The arm rides in the slot.
        arm = _shoe(sign,1.10,68.60,69.40)
        rod = _rod(x,CY,.70,45.00,68.87)
        movable.append(_tag(arm.fuse(rod).clean(),'E91_drawbar_'+suffix,'129184'))
        movable.append(_tag(_rod(x,CY,1.40,44,45),'E92_piston_'+suffix,'127065'))
        movable.append(_tag(_rod(sign*PX,PY,1.07,68.40,68.60),'E93_shoe_'+suffix,'86CDD0'))
    return fixed, movable


def rear(e):
    """Return coloured solids, with the unloaded position at e=-4.50."""
    if not EJECT_LIMIT-1.e-7<=e<=PRESS_LIMIT+1.e-7:
        raise ValueError('Clip the rod position to [-4.50, 1.56] mm.')
    fixed, movable = _geometry()
    parts = [_place(s,0) for s in fixed] + [_place(s,e) for s in movable]
    for sign,suffix in ((-1,'L'), (1,'R')):
        x = sign*CX
        annulus = _rod(x,CY,1.36,45+e,62.30).cut(_rod(x,CY,1.04,44.8+e,62.50))
        parts.append(_tag(annulus,'H91_spring_'+suffix,'A78BAD'))
    return parts


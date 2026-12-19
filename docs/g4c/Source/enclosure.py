"""G4C sleeve, end stop, host frame, mm. z=0 exposed surface, +z insertion."""
from g4 import box,rod,tag,move,liner
from build123d import *
import key, thin_key
from math import sqrt
W=24.30
def rounded(x,X,y,Y,z,Z,r):
    p=box(x,X,y,Y,z,Z)
    return p.fillet(r,p.edges().filter_by(Axis.Z))
def stadium(y,r,z,Z):
    return Solid.extrude(Face(liner.contour(z,r,y)),(0,0,Z-z))
def taper(y):
    return Solid.make_loft([liner.contour(z,r,y)for z,r in ((-.5,11.02),(2.61,11.02),(2.80,10.74),(3.10,10.74))],ruled=True)
def keyhole(thin,y):
    p=thin_key.pad(-1,4) if thin else key.pad(box,rod,-1,4)
    wire=p.faces().sort_by(Axis.Z)[0].outer_wire()
    q=wire.offset_2d(.15,kind=Kind.ARC)
    return Solid.extrude(Face(q),(0,0,5.)).moved(Location((0,y,0)))
def tool(thin):
    x,y=(10.38+12.765/sqrt(2),-.13-12.765/sqrt(2)) if thin else (0.,-13.75)
    def r(a,b,t):return rod(x,y,a,x,y,b,t)
    tip=r(-11,0,1.20)
    tip=tip.fillet(.18,[e for e in tip.edges() if abs(e.center().Z)<.001])
    grip=r(-24,-11,3.70)
    grip=grip.fillet(.60,grip.edges().filter_by(GeomType.CIRCLE))
    return tag(grip.fuse(tip).clean(),'V20_detachable_press_stylus','E2B464')
def enclosure(spec,thin):
    h=spec.high;l=spec.low
    # Outer section continues directly onto Q01. No side or bottom ventilation openings.
    def wrap(z,Z,top=h):return rounded(-W,W,l,top,z,Z,1.25)
    sleeve=wrap(1.4,72.1)
    if thin:
        # 80 micron perimeter with half-depth reliefs across the front, seated on the two lips.
        void=box(-23.05,23.05,-11.88,10.70,1.,73)
        sleeve=sleeve.cut(void,box(-22.95,22.95,-12,-11.87,1.,73))
        shield=box(-22.95,22.95,-11.96,-11.88,1.4,72.10)
        # Keep the perimeter continuous. Etch from the inner face only.
        for z,Z in ((9.75,27.38),(44.00,66.80)):
            relief=box(-16.38,16.38,-11.92,-11.8,z,Z)
            relief=relief.fillet(.28, relief.edges().filter_by(Axis.Y))
            shield=shield.cut(relief).clean()
        sleeve=sleeve.cut(stadium(0,10.845,2.8,5.24))
    else:
        void=rounded(-23.05,23.05,l+.35,h-.48,1.,73,.38)
        sleeve=sleeve.cut(void)
    # The cover's downturned throat ends directly on the flared A17 lip.
    cap=wrap(1.,1.40)
    trim=wrap(0,1.,11.45 if thin else h)
    if thin:
        # Host return for the projecting rim, kept separate from the 22.84 insert.
        trim=trim.fuse(box(-14.5,14.5,10.90,11.45,.85,2.80)).clean()
    for y in spec.centers:
        cut=taper(y); opening=keyhole(thin,y)
        shoulder=stadium(y,11.075,1.39,2.80)
        sleeve=sleeve.cut(shoulder)
        if thin:shoulder=shoulder.cut(box(-22,22,10.90,12,0,3))
        cap=cap.fuse(shoulder).cut(cut,opening).clean()
        trim=trim.cut(cut,opening).clean()
    trim=trim.fillet(.10,[e for e in trim.edges() if e.bounding_box().max.Z<.00001 and (abs(e.center().X)>23. or e.length>40) and e.length>5])
    parts=[]
    def add(shape,n,col='334651'):
        parts.append(tag(shape.clean(),n,col))
    add(sleeve,'M10_unibody_channel' if thin else 'M10_closed_extrusion')
    if thin:add(shield,'M14_front_insulated_foil','334651')
    add(cap,'M11_single_stop_deck','425965')
    add(trim,'M70_host_aluminium_frame_100','728793')
    # Dry contact shoulders for a module that enters from the top. Bond on closure only.
    for i,y in enumerate(spec.centers):
        for s in (-1,1):
            def strip(x,X,y,Y,z,Z):return box(*sorted([s*x,s*X]),y,Y,z,Z)
            # Left channel contains V12. Anchor left rail to the top part of the sidewall above the feed.
            zmin=9.40
            for j,(a,b)in enumerate([(zmin,20.60),(28.30,44.60),(53.5,67.4)]):
                if s<0 and j>0:
                    # Keep x- wall available for the cable all the way to the base.
                    if thin:continue
                    v,V=y-9.35,y-6.50
                else:v,V=y-10.90,y-6.50
                add(strip(21.90,22.00,v,V,a,b),f'M02_bond_{s}_{i}_{j}','7D9E97')
                add(strip(22.00,23.05,v,V,a,b),f'M06_key_rail_{s}_{i}_{j}')
            add(strip(21.65,21.75,y+6.85,y+9.85,41.,62.),f'M03_bond_{s}_{i}','76958A')
            add(strip(21.75,23.05,y+6.85,y+9.85,41.,62.),f'M06_rear_rail_{s}_{i}')
    # Integrate the fixed ribs and side panels as one real solid.
    rails=[o for o in parts if o.label.startswith('M06')]
    first=parts[0];unified=first.fuse(*rails).clean()
    parts[0]=tag(unified,first.label,'334651')
    return [o for o in parts if not o.label.startswith('M06')]


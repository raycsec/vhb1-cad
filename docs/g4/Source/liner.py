"""Formed insulating liner A17. All dimensions mm, battery coordinates."""
from build123d import Solid, Wire, Edge
import eject,shroud
R=10.285
Y=-.035
WALL=.080
START=2.80
END=70.120
def contour(z,r,y):
    h=10.25
    a=(-h,y-r,z);b=(h,y-r,z);c=(h,y+r,z);d=(-h,y+r,z)
    return Wire([Edge.make_line(a,b),Edge.make_three_point_arc(b,(h+r,y,z),c),
                 Edge.make_line(c,d),Edge.make_three_point_arc(d,(-h-r,y,z),a)])
def stock(t,delta):
    return Solid.make_loft([contour(z,r+t,y) for z,r,y in [
        (START-delta,10.74,0),(4.10,10.74,0),(5.20,R,Y),(END+delta,R,Y)]],ruled=True)
def liner(box,yrod,board):
    blank=stock(WALL,0).cut(stock(0,.2)).clean()
    holes=[shroud.port(box)]
    slot=box(-.55,4.87,-11,-9.2,14.46,16.54)
    slot=slot.fillet(.90,[e for e in slot.edges()if abs(e.tangent_at(0).Y)>.95])
    return blank.cut(*holes,slot,*eject.shell_cuts()).clean()


"""Three independently driven modules and two structural side plates. mm."""
from check import *
import base64,hashlib
from itertools import product
PITCH=27.00
def rail_parts():
 ps=[]
 for s in [-1,1]:
    def strip(x,X,y,Y,z,Z):return box(*sorted([s*x,s*X]),y,Y,z,Z)
    panel=strip(22.,22.80,-38.70,37.65,5.55,71.55)
    def radius(a,v):return a.fillet(v,[e for e in a.edges()if abs(e.tangent_at(0).X)>.99])
    panel=radius(panel,2.0)
    for i in [-1,0,1]:
        y=PITCH*i
        panel=panel.cut(radius(strip(21.9,23,y-3.85,y+4.65,17.0,54.0),3.9))
        for z in [9.4,11.9,59.8,62.3,64.8]:
            panel=panel.cut(radius(strip(21.9,23,y-5.80,y+5.8,z,z+1.15),.55))
        if s<0:
            panel=panel.cut(radius(strip(21.9,23,y-12.52,y-11.24,21.95,27.35),.38))
        for j,(a,b)in enumerate([(7.,20.60),(28.30,44.60),(53.5,67.4)]):
            ps.append(tag(strip(21.9,22.,y-10.90,y-6.5,a,b),f'M02_film_{s}_{i}_{j}','7D9E97'))
        ps.append(tag(strip(21.65,21.75,y+6.85,y+9.85,41.,62.),f'M03_bond_{s}_{i}','76958A'))
        ps.append(tag(strip(21.75,21.90,y+6.85,y+9.85,41.,62.),f'M04_shim_{s}_{i}','8BA1AA'))
        ps.append(tag(strip(21.90,22.,y+6.85,y+9.85,41.,62.),f'M05_outer_bond_{s}_{i}','76958A'))
    ps.append(tag(panel.clean(),f'M01_vented_side_080_{s}','29676E'))
 return ps

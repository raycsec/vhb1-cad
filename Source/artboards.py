"""Original vector artwork in board coordinates (mm). No photography, no circuit netlist."""
from pathlib import Path
from html import escape
import resvg_py
import lettering
import json
class Layer:
    def __init__(self,name,w,h,col):
        self.name=name;self.w=w;self.h=h
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">']
        self.svg.append('<title>'+name+' · optical reconstruction · not manufacturing artwork</title>')
        self.rect(0,0,w,h,col)
    def path(self,d,col,width=0):
        prop=f'stroke="{col}" stroke-width="{width}" fill="none" stroke-linecap="round" stroke-linejoin="round"' if width else f'fill="{col}"'
        self.svg.append(f'<path d="{d}" {prop}/>')
    def circle(self,x,y,r,col):
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
    def rect(self,x,y,w,h,c,r=0):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def save(self):
        s='\n'.join(self.svg+['</svg>'])
        assert '<image' not in s
        Path(self.name+'.svg').write_text(s,encoding='utf-8')
        raster=s.replace(f'{self.w}mm"',f'{round(100*self.w)}"').replace(f'{self.h}mm"',f'{round(100*self.h)}"')
        Path(self.name+'.png').write_bytes(resvg_py.svg_to_bytes(svg_string=raster,width=4096))
def fpc(I):
    a=Layer('DJ27_FPC',44.88,7,'#543522')
    for v in (2.445,12.445):
        a.rect(v-2.38,.24,4.76,2.42,'#be874a',1.14);a.rect(v-2.28,.36,4.56,2.19,'#754422',1)
    for v in (5.845,9.045):
        a.circle(v,5.15,1.21,'#9a693d');a.circle(v,5.15,1.09,'#432512')
    for j in range(12):
        u=62.58-59.72-j//3*.49;v=3.5+1.80-j%3*.52
        a.circle(u,v,.183,'#a77a46')
    a.circle(16.32,5.38,1.02,'#bda37a')
    for j in [I['front_post_z'],I['foot_post_z']]:
        u=62.58-j;v=3.50-I['front_post_x']
        a.circle(u,v,1.47,'#956744');a.circle(u,v,1.36,'#43261b')
    a.rect(41.45,2.27,3.39,3.96,'#b99352',.38)
    u=62.58-I['foot_post_z'];v=3.5-I['front_post_x'];a.circle(u,v,1.42,'#795133')
    for j in range(12):a.circle(62.58-22.6-j//3*.49,3.5-1.2-j%3*.52,.194,'#805735')
    lettering.silk(a);a.save()
def pcb(I):
    a=Layer('DJ27_PCB',56.23,8.30,'#164e39')
    for x,z in [(-.75,I['rear_post_z']),(-.75,I['foot_post_z'])]:
        a.circle(66.44-z,4.15+x,1.32,'#092c21');a.circle(66.44-z,4.15+x,1.19,'#2c5848')
    for x,y,n,m in [(22.8,.36,4,3),(32.3,6.75,4,3),(40.41,6.34,6,3)]:
        for i in range(n):
            for j in range(m):
                a.circle(x+i*.48,y+j*.46,.165,'#3d7553');a.circle(x+i*.48,y+j*.46,.107,'#0c3127')
    for x,y in [(15.94,4.04),(16.35,7.6),(23.75,2.20),(35.48,3.87),(43.58,.91),(44.69,5.62)]:
        a.circle(x,y,.53,'#698d69');a.circle(x,y,.405,'#c6c4a6')
    for h in [39.97,37.61,35.25,32.89,30.53]:a.rect(66.44-h-1.08,.13,2.16,2.50,'#af995d',.24)
    for x in (2.29,6.01):a.rect(8.21,x-.535,1.69,1.07,'#b39a60',.51)
    a.rect(16.79,.35,3.98,2.53,'#bea56b',.23);a.rect(53.26,2.81,2.84,3.54,'#bfa573',.16)
    lettering.silk(a);a.save()
def make():
    I=json.loads(Path('interior.json').read_text(encoding='utf-8-sig'));lettering.registry.clear();pcb(I);fpc(I);lettering.log()
if __name__=='__main__':make()

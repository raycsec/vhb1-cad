"""Plotter lettering. Coordinates are manually observed advances, not a font or a copied bitmap."""
from html import escape
import csv
# Units: 6 wide by 10 high. The two boards have different stroke widths and advances.
G={
'A':'M0 10V3Q0 0 3 0Q6 0 6 3V10M0 6H6',
'B':'M0 10V0H3.6Q5.85 0 5.85 2.45Q5.85 5 3.3 5H0M3.3 5Q6 5 6 7.45Q6 10 3.4 10H0',
'C':'M6 2.1Q5.85 0 3.24 0Q0 0 0 3.23V6.5Q0 10 3.1 10Q5.77 10 6 7.79',
'D':'M0 10V0H2.2Q6 0 6 4.55V5.45Q6 10 2.2 10Z','F':'M6 0H0V10M0 5H4',
'H':'M0 0V10M6 0V10M0 5H6','J':'M6 0V7Q6 10 3.05 10Q0 10 0 7.5',
'L':'M0 0V10H6','N':'M0 10V0L6 10V0','O':'M0 5Q0 0 3 0T6 5T3 10T0 5Z',
'P':'M0 10V0H3.5Q6 0 6 2.66T3.48 5.32H0',
'R':'M0 10V0H3.75Q6 0 6 2.45Q6 4.95 3.45 4.95H0M3.15 5L6 10',
'S':'M5.82 1Q4.75 0 2.96 0Q0 0 0 2.37Q0 4.18 3.16 5Q6 5.65 6 7.53Q6 10 2.97 10Q.95 10 0 9.02',
'V':'M0 0L3 10L6 0',
'0':'M0 3.35Q0 0 3 0T6 3.35V6.65Q6 10 3 10T0 6.65Z','1':'M.2 1.4L3 0V10',
'2':'M.15 2.33Q.66 0 3.17 0Q5.95 0 5.95 2.38Q5.95 3.68 4.86 5.14L.11 10H6',
'3':'M.4 0H5.65L2.41 4.25Q6 4.16 6 7.1Q6 10 3 10Q.92 10 0 8.62',
'4':'M4.65 10V0L0 6.3V7.18H6','7':'M0 0H6L1.30 10',
'9':'M5.95 5.82H2.53Q.1 5.82 .1 3Q.1 0 3.14 0Q6 0 6 3V6.4Q6 10 2.86 10Q1.53 10 .6 9.2',
'-':'M0 5.65H6','−':'M0 5.65H6','+':'M0 5H6M3 1.45V8.55','.':'M2.8 9.72H3.05'}
registry=[]
def mark(art,x,y,s,h,width,color='#e6e8d7',ang=0,*,centres=None,sw=None,dx=0):
    # x, y locate the left and lower bounds, height and width are the full ink extents
    brown=art.name.endswith('FPC')
    if sw is None:sw=(.177 if brown else .145)*h
    if centres is None:
        centres=[(i+.5)/len(s)for i in range(len(s))]
    assert len(centres)==len(s),(s,len(centres))
    art.svg.append(f'<g aria-label="{escape(s)}" transform="translate({x} {y}) rotate({ang})" stroke="{color}" fill="none" stroke-width="{sw:.5f}" stroke-linecap="round" stroke-linejoin="round">')
    registry.append([art.name,s,x,y,round(h,4),round(width,4),ang,round(sw,5)])
    import re
    for i,c in enumerate(s):
        if c==' ':continue
        mid=width*centres[i]
        diff=min([(centres[i+1]-centres[i]) if i+1<len(s) and s[i+1] not in ' .' else 1,centres[i]-centres[i-1] if i and s[i-1] not in ' .' else 1])*width
        w=min((.515 if brown else .52)*h,diff-.10-sw,2*min(mid,width-mid)-sw)
        if s=='HFROHS':w=min(.686*h,diff-sw-.103)
        if s=='2223':w=.40*h
        if c=='1':w=.34*h
        if c=='.':w=.16*h
        if c in '-−':w=.48*h
        x0=y0=0
        d=''
        for cmd,args in re.findall(r'([A-Z])([^A-Z]*)',G[c]):
            vals=list(map(float,args.split()))
            if cmd=='H':cmd='L';vals=[vals[0],y0]
            elif cmd=='V':cmd='L';vals=[x0,vals[0]]
            if vals:x0,y0=vals[-2:]
            d+=cmd+' '.join(map(str,vals))
        values=iter(re.findall(r'\d*\.?\d+',d))
        flat=list(map(float,values));assert len(flat)%2==0
        coords=[]
        for xx,yy in zip(flat[::2],flat[1::2]):
            coords.extend([mid+(xx/6-.5)*w+dx*(.5-yy/10),-h+sw/2+yy/10*(h-sw)])
        it=iter(coords)
        path=re.sub(r'\d*\.?\d+',lambda m:format(next(it),'.5f'),d)
        art.svg.append(f'<path d="{path}"/>')
    art.svg.append('</g>')
def silk(a):
    if a.name.endswith('FPC'):
        mark(a,20.86,3.63,'DJ27-CON-R0D.FPCB',.94,11.02,centres=[(x-153)/1309 for x in [191,261,336,410,502,586,665,747,835,914,991,1070,1126,1178,1253,1342,1423]],sw=.143,dx=.022)
        mark(a,23.93,4.97,'94V-0 ASF-1',.90,7.59,centres=[(x-514)/921 for x in [555,658,745,830,917,964,1020,1119,1199,1294,1389]],sw=.152,dx=.02)
        # Marsupilami, Wikimedia Commons, Recognized Component Mark logo.svg (see Marks/SOURCES.md)
        # Main outline only. Projected envelope in sample 12, excluding the indecipherable registration area.
        a.svg.append('<g aria-label="UR" transform="matrix(.0020428 .00003024 .00047122 .00188589 21.97153 4.103985)" fill="#e6e8d7"><path d="M 817.76368,438.08105 C 817.76368,428.05175 814.97071,418.68652 810.20508,410.64453 L 810.51758,410.46386 L 662.21192,0.1123 L 508.30079,0.12695 L 632.48047,343.74511 L 545.89356,343.74511 L 419.63868,0.1123 L 56.37207,0.12207 C 55.576172,0.09277 54.804687,-5.6843419e-14 53.999023,-5.6843419e-14 C 24.174805,-5.6843419e-14 0,24.18457 0,54.0039 C 0,63.00293 2.236327,71.45996 6.123047,78.92578 L 70.419922,260.52734 C 74.658202,286.11328 96.826172,305.64941 123.61328,305.64941 L 123.62793,306.28418 L 192.18262,306.27929 L 149.80469,492.72461 L 304.48731,494.01855 L 347.31934,305.5664 L 376.11328,305.5664 L 443.74512,492.71972 L 765.16114,492.71972 C 793.98438,491.58203 817.76368,467.17285 817.76368,438.08105 M 200.52735,193.26171 L 171.09864,110.15625 L 305.48828,110.15625 L 335.52246,193.26171 L 200.52735,193.26171"/></g>')
        mark(a,22.64,6.32,'HFROHS',.88,5.02,centres=[.074,.238,.431,.597,.763,.927],sw=.173)
        mark(a,28.29,6.41,'2223',.95,2.94,sw=.159)
        for x,y,t,w in [(1.84,6.92,'SCL',1.85),(11.74,6.94,'SDA',1.86),(5.04,3.94,'P+',1.38),(12.58,4.17,'P−',1.43)]:mark(a,x,y,t,.90,w,sw=.148)
        mark(a,43.10,1.41,'B+',.89,1.32,'#60462e',sw=.15)
    else:
        mark(a,13.66,6.17,'DJ27-R0D.PCB',.97,8.94,centres=[(x-218)/1270 for x in [265,370,475,587,715,825,948,1053,1122,1206,1330,1444]],sw=.126,dx=.055)
        mark(a,18.17,4.30,'B1',.79,1.10,sw=.122)
        for x,y,s in [(10.10,1.27,'P−'),(10.10,5.42,'P−'),(54.81,.47,'B−'),(37.72,3.39,'SCL'),(36.58,3.39,'SDA')]:
            mark(a,x,y,s,.82,1.28 if len(s)==2 else 1.83,ang=90,sw=.13)
def log():
    with open('letters.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Board','Legend','U mm','V mm','Cap height mm','Span mm','Degrees','Stroke mm']);w.writerows(registry)


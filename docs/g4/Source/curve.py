"""Nominal constant developed length using a smooth bow in the moving FPC. All units mm."""
import numpy as np,math,json
from pathlib import Path
u=np.linspace(0,1,2049)
def ribbon(u,t,A):
    return -10.725-(.075+t)*u*u*(3-2*u)-16*A*u*u*(1-u)*(1-u)
def arc(t,A):
    return float(np.sum(np.hypot(16/(len(u)-1),np.diff(ribbon(u,t,A)))))
target=arc(.58,0)
def amp(t):
    a=0.;b=.6
    for _ in range(36):
        x=(a+b)/2
        if arc(t,x)>target:b=x
        else:a=x
    return (a+b)/2
def cs(t):
    A=amp(t);x=ribbon(u,t,A)
    y=np.gradient(x,16/(len(u)-1),edge_order=2)
    r=1/np.max(np.abs(np.gradient(y,16/(len(u)-1),edge_order=2)/(1+y*y)**1.5))

    return dict(t=t,A=A,length=arc(t,A),rmin=float(r),gap_skin=float(min(x)-.1+11.94))
if __name__=='__main__':
    c=[cs(round(i/1000,3)) for i in range(581)]
    for k in ['gap_skin','rmin']:print(k,min(c,key=lambda d:d[k]))
    print(c[0],c[-1])
    Path('curve.json').write_text(json.dumps(c,indent=1))

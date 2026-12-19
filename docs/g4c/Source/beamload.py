"""Elastic beam screen only. mm,N,MPa. Both key variants use steel shoulders."""
import math
import numpy as np
import json
E=193000.
nu=.30
G=E/(2*(1+nu))
L=36.90
d=2.52
x=np.linspace(-L/2,L/2,10001)
r=11.12
y1=np.minimum(-9.40,-np.sqrt(r*r-np.maximum(np.abs(x)-10.25,0.)**2))
def analysis(thin,P):
    y0=(np.interp(abs(x),[0.,15.70,16.20,18.45],[-11.78,-11.78,-11.72,-11.72])if thin else np.interp(abs(x),[0.,15.999,16.00,16.20,18.45],[-14.95,-14.95,-12.12,-11.72,-11.72]))
    width=y1-y0
    EI=E*width*d**3/12
    a=np.maximum(d,width)
    b=np.minimum(d,width)
    GJ=G*a*b**3*(1-.63*b/a+.052*(b/a)**5)/3
    for case in (['guided','cantilever']if thin else ['simple_center','simple_offset']):
        if thin:
            # Apply reaction to left arm, hold right shoulder, no extra width credit from right pad
            F=P/2.
            offset=np.trapezoid((x+L/2)/EI,x)/np.trapezoid(1/EI,x) if case=='guided'else 0.
            M=F*(x+L/2-offset)
            t=x+L/2
            # Extreme screening case routes entire operator eccentricity through the thin web.
            wind=P*abs(11.45-.13-12.765/math.sqrt(2.))
            torque=np.ones_like(x)*wind
        else:
            z=0 if case=='simple_center' else 3.
            F=P*(L/2+z)/L
            M=P*np.minimum((x+L/2)*(L/2-z)/L,(L/2-x)*(L/2+z)/L)
            torque=np.where(x<z,P-F,F)*3.22
        defl=np.trapezoid(M**2/EI,x)/(P/2 if thin else P)
        sig=6*abs(M)/(width*d*d)
        tau=1.4*(3.*torque)/(a*b*b)
        eq=np.sqrt(sig*sig+3*tau*tau)
        print('Slim'if thin else 'Std',case,P,'remote N %.2f bend mm %.5f sig %.2f tau %.2f eq %.2f'%(F,defl,sig.max(),tau.max(),eq.max()))
        yield dict(style='slim' if thin else 'normal',case=case,P=P,arm_force=F,bending_displacement=defl,nominal_bending=float(sig.max()),screening_shear=float(tau.max()),equivalent=float(eq.max()))
if __name__=='__main__':
 data=[s for thin in (False,True)for P in (9.,12.,20.)for s in analysis(thin,P)]
 print('guide yaw estimated %.4f'%(L*.08/(62.-8.45)))
 print('Spherical finger limit through 3.4 opening',8.-math.sqrt(8**2-1.7**2))
 print('Spherical finger via inner bay',8.-math.sqrt(8**2-2.35**2))
 with open('keyload.json','w')as f:json.dump(data,f,indent=1)


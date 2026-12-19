"""Sheet outlines and bends. X = across cells, Y = front to rear, Z = cap to jack. mm."""
from math import sqrt
def slab(plane,lo,hi,seq):
    rows=[];p=seq[0]
    for a in seq[1:]+seq[:1]:
        if isinstance(a[0],(tuple,list)):rows.append([p,*a]);p=a[-1]
        else:
            if p!=a:rows.append([p,a])
            p=a
    return ['slab',plane,lo,hi,rows]
def routing(I,C,z,top,a,b,w,y,out,B,Z,Y,U,cut,add,holes,loc,drilled):
    root='J  FPC + FR4 stiffener + contact pads'
    board='K  Main board and DC socket'
    g='H  Nickel interconnections'
    t=I['nickel_t'];ri=I['nickel_inside_r']
    ro=ri+t;u=sqrt(.5)
    # Continuous PI section. 180 degree return at left of the stiffener, then two 90 degree returns.
    th=b-a;rf=I['flex_bend_r'];R=rf+th
    web=-.68;edge=web-R
    h1=a+R;h2=h1+R+rf;h3=out-rf
    # Board references 01/03/04/05/11. Keep the two clearance slots tied to the same five centres.
    pitch=I['flex_joint_pitch']
    zmesh=[I['flex_joint_start_z']-i*pitch for i in range(5)]
    fmin,fmax=zmesh[-1]-1.14,zmesh[0]+1.14
    fold=slab('xy',fmin,fmax,[
        (-w,a),((-w-R,h1),(-w,h1+R)),(edge,h1+R),
        ((edge+rf*u,h2-rf*u),(edge+rf,h2)),(edge+rf,h3),
        ((edge+rf*u,h3+rf*u),(edge,out)),(-3.57,out),(-3.57,out+th),(edge,out+th),
        ((edge+R*u,h3+R*u),(web,h3)),(web,h2),
        ((edge+R*u,h2-R*u),(edge,h1+rf)),(-w,h1+rf),((-w-rf,h1),(-w,b))])

    fork=[B(-3.7,-1.78,out-.05,out+th+.05,zz-pitch/2-.17,zz-pitch/2+.17,.145,'y') for zz in zmesh[:-1]]
    edge_relief=[Y(-w-.22,a-.1,stiff_y+.1,h,.61)for stiff_y,h in [(b+I['fr4_t'],fmin-.64),(b+I['fr4_t'],fmax+.64)]]
    fpc=cut(drilled(B(-w,w,a,b,17.70,62.58,.14,'y')),*edge_relief)
    add(root,'F01  DJ27-CON-R0D folded FPC','fpc',U(fpc,cut(fold,*fork)))
    stiff=b+I['fr4_t']
    add(root,'F02  FR4 drilled stiffener','fr4',cut(drilled(B(-w,w,b,stiff,17.70,62.58,.14,'y')),*edge_relief))
    # Five solder lands wrap from the PCB face to the PI fingers. Overall volumes of the joints only.
    for i,h in enumerate(zmesh):
        m=out+th
        crown=['common',['ball',-2.60,m-.256,h,1.046],B(-3.8,-1.4,m+.21,m+1.2,h-1.20,h+1.20)]
        fillet=U(B(-3.96,-3.57,out,out+th+.28,h-.695,h+.695,.065,'y'),
            B(-3.96,-1.42,m,m+.29,h-.966,h+.966,.72,'y'),crown)
        add(board,'D%d  Flex solder fillet'%(i+1),'blue',fillet)
    # Model the visible faces of the backing film and the exposed area on the MAIN board only.
    add(board,'T01  PCB inward masked area','bond',cut(B(-2.63,2.63,6.30,y,18.48,54.95,.21,'y'),
        B(-1.33,-.42,6.18,y+.1,fmin-.21,fmax+.23),*[Y(x,6.2,y+.05,zz,.98)for x,zz in loc]))
    add(board,'T02  PCB partial visible cluster','tin',B(.38,3.17,6.40,y,14.68,17.67,.105))
    # One continuous web around two cylindrical seats. Posts are integral, with end recesses.
    span=I['web_end_span']/2
    # Capped hourglass foot in the 16.33 s end view. Crown ledge and axial round mark at 18.85 s.
    toe=I['web_end_width']/2;h=I['web_crown_z'];m=I['web_front_w']/2
    bridge=U(B(-toe,toe,-span,span,I['web_foot_z'],z+1.56,.15,'z'),
        B(-3.26,3.26,-span,span,z+1.51,h),
        B(-m,m,stiff,-span+.4,17.88,h,.145,'z'),
        B(-2.62,2.62,span-.4,6.30,10.30,55.20),
        B(-2.74,2.74,6.24,y,10.30,14.55),
        B(-2.51,2.51,6.24,y,17.8,18.48),
        B(-2.34,2.34,span-.5,5.27,55.12,h),
        B(-1.50,1.50,-3.75,3.75,h-.1,top-.32,.22,'z'))
    rm=I['web_round_d']/2
    bridge=U(bridge,cut(Z(.0,-5.38,h-.05,h+.32,rm),Z(.0,-5.38,h+.04,h+.55,rm*.54)))
    radius=I['wrapped_diameter']/2+I['web_clearance']
    bridge=cut(bridge,Z(-C,0,z,top,radius),Z(C,0,z,top,radius),
        B(-1.00,-.5,stiff-.1,6.5,fmin-.17,fmax+.17),
        B(-4,-.5,stiff-.1,h2+.025,fmin-.17,fmax+.17))
    # Apparent rolled lips with dark centres. Head volume inferred, manufacturing process unconfirmed.
    def post(x,zz,key,face,sign,rooty):
        O,Ht,Ri,P=[I[key+'_'+k] for k in ('head_r','head_h','sink_r','post_r')]
        def q(r,d):return (r,face+sign*d)
        outer=Ht*.78
        seq=[(0,rooty),(P,rooty),q(P,0),q(O,0),q(O,Ht-outer),
           (q(O-outer*(1-u),Ht-outer*(1-u)),q(O-outer,Ht)),q(Ri+.16,Ht),
           (q(Ri+.16*(1-u),Ht-.16*(1-u)),q(Ri,Ht-.16)),q(Ri*.86,-.09),
           (q(Ri*.75,-.21),q(Ri*.49,-.25)),q(0,-.25)]
        return ['stake',x,zz,slab('xy',0,1,seq)[-1]]
    pins=[post(x,zz,'front',a,-1,stiff+.35)for x,zz in holes]
    pins.extend([post(x,zz,'rear',out,1,5.46)for x,zz in loc])
    add('W  Continuous polymer carrier','W01  Twin saddle with four flared stakes','standoff',U(bridge,*pins))
    # Stamped sheet stock. A shallow spherical cap is subtracted per observed weld mark.
    spots=[]
    def spot(body,ref,axis,side,level,xc,dc,sx,sd,r,depth,src):
        R=(r*r+depth*depth)/(2*depth)
        tools=[]
        for i,(xx,dd)in enumerate([(-sx,-sd),(sx,-sd),(-sx,sd),(sx,sd)]):
            coord=[xc+xx,dc+dd,level];j=2 if axis=='z' else 1
            if j==1:coord[1],coord[2]=coord[2],coord[1]
            spots.append([ref+'-'+str(i+1),*map(lambda x:round(x,4),coord),axis,side,2*r,depth,src])
            centre=coord.copy();centre[j]+=side*(R-depth)
            tools.append(['ball',*centre,R])
        return cut(body,*tools)
    def slits(x,z1):
        f=I['slot_len']/2;d=I['nickel_slot_width']/2
        return B(x-f,x+f,-d,d,z1-.4,z1+.4,d-.003,'z')
    def cellspot(body,name,xc,level,side):
        return spot(body,name,'z',side,level,xc,0,I['weld_spacing_x']/2,I['weld_spacing_y']/2,
                    I['cell_spot_d']/2,I['cell_indent'],'插孔端 20.55、27.10 s' if side>0 else '贴片端 16.33、30.15 s')
    def land(body,ref,side,level,xc,zc,source):
        return spot(body,ref,'y',side,level,xc,zc,.47,.49,I['tab_spot_d']/2,I['tab_indent'],source)
    # The bridge strip, both dog-bone slots and the curved root of its B1 branch.
    d=I['bridge_width']/2
    cross=B(-C-d,C+d,-d,d,top,top+t,d-.008,'z')
    # At 29.42 s the sense leg runs outside the board over the left cell.
    yb=I['B1_surface']; on=yb-ri; xl,xr=I['B1_outside'],I['B1_inside']
    branch=slab('xy',top,top+t,[(-11.1,d-.8),(-6.18,d-.8),(-6.14,d),
        ((-6.60,d+.18),(-6.67,d+.72)),(xr,on-.53),(xr,on),(xl,on),
        (-9.25,d+.75),((-9.83,d+.10),(-10.27,d-.015))])
    b1=slab('yz',xl,xr,[(on,top),((on+ri*u,top-ri+ri*u),(yb,top-ri)),
        (yb,50.65),(yb+t,50.65),(yb+t,top-ri),((on+ro*u,top-ri+ro*u),(on,top+t))])
    bend=slab('xz',yb,yb+t,[(xl,50.65),(xr,50.65),(xr,46.06),((xr-(xr-xl)*u,46.06+(xr-xl)*(1-u)),(xl,46.06+xr-xl))])
    xp=xr+ri+ro; yp=out+ro
    jog=slab('xy',46.06,49.5,[(xr,yb),((xr+ri*u,on+ri*u),(xr+ri,on)),(xr+ri,yp),
        ((xp-ro*u,yp-ro*u),(xp,out)),(xp,out+t),((xp-ri*u,yp-ri*u),(xp-ri,yp)),(xp-ri,on),
        ((xr+ro*u,on+ro*u),(xr,yb+t))])
    palm=slab('xz',out,out+t,[(xp,49.5),(-1.92,49.5),((-1.64,49.38),(-1.52,49.10)),
        (-1.52,46.46),((-1.64,46.18),(-1.92,46.06)),(xp,46.06)])
    sh=cut(U(cross,branch,b1,bend,jog,palm),slits(-C,top),slits(C,top))
    sh=cellspot(cellspot(sh,'A-L',-C,top+t,1),'A-R',C,top+t,1)
    add(g,'L1  Slotted series bridge with B1 return','link',land(sh,'B1',1,out+t,-3.02,47.79,'图 02、04、11 及 29.42 s'))
    # Two round-ended lower tabs. Each outline is cut and bent as one continuous sheet.
    # Positive tab wraps to the FPC side. Its folded-over lap is visible beneath amber film.
    def lower_pos():
        front=-7.60;cy=front+ri
        # A single neck rotates inward as it crosses the folded edge.
        face=slab('xy',z-t,z,[(-C-1.33,-1.37),(-3.75,cy+.25),(-3.75,cy),(-.43,cy),
            (-.43,cy+1.82),(-C+1.42,1.60)])
        bend=slab('yz',-3.75,-.43,[(cy,z),((cy-ri*u,z+ri-ri*u),(front,z+ri)),(front,5.25),
            (front-t,5.25),(front-t,z+ri),((cy-ro*u,z+ri-ro*u),(cy,z-t))])
        tab=slab('xz',front-t,front,[(-3.75,5.25),(-.43,5.25),(-.43,5.62),(1.52,5.62),
            ((1.8,5.73),(1.92,6.02)),(1.92,8.54),((1.8,8.82),(1.52,8.94)),(-3.35,8.94),((-3.63,8.82),(-3.75,8.54))])
        s=cut(U(Z(-C,0,z-t,z,I['positive_head_d']/2),face,bend,tab),slits(-C,z))
        return cellspot(s,'C-L',-C,z-t,-1)
    s=land(lower_pos(),'LP',-1,-7.60-t,.16,7.24,'图集 06，包覆下搭接压痕')
    add(g,'L2  Lower positive round pad and L return','link',s)
    # Negative return with jog to the height of the PCB. Round outer pad joins diagonal neck.
    v0=6.90;cy=v0-ri
    lo,hi=.60,3.91
    face=slab('xy',z-t,z,[(C+.3,1.28),(hi,cy-.18),(hi,cy),(lo,cy),(lo,cy-1.32),(C-.9,-1.34)])
    # S-offset in the rear lead, sketched with four tangent radii.
    start=7.66;u0=v0+ro;u1=out-ri
    heel=slab('yz',lo,hi,[(cy,z),((cy+ri*u,z+ri-ri*u),(v0,z+ri)),(v0,3.04),(v0+t,3.04),(v0+t,z+ri),((cy+ro*u,z+ri-ro*u),(cy,z-t))])
    shift=slab('xz',v0,v0+t,[(lo,3.04),(hi,3.04),(hi,3.58),((3.61,4.37),(2.89,4.75)),(2.46,4.85),
        ((2.10,5.04),(1.97,5.47)),(1.97,start),(-1.34,start),(-1.34,5.56),((-1.03,4.56),(-.24,3.99)),(.27,3.79),((.51,3.63),(lo,3.34))])
    bend=slab('yz',-1.34,1.97,[
        (v0,start),((u0-ro*u,start+ro*u),(u0,start+ro)),(u1,start+ro),
        ((u1+ri*u,start+ro+ri-ri*u),(out,start+ro+ri)),(out,12.68),
        (out+t,12.68),(out+t,start+ro+ri),
        ((u1+ro*u,start+ro+ri-ro*u),(u1,start+ri)),(u0,start+ri),
        ((u0-ri*u,start+ri*u),(v0+t,start))])
    neg=cut(U(Z(C,0,z-t,z,I['negative_head_d']/2),face,heel,shift,bend),slits(C,z))
    neg=cellspot(neg,'C-R',C,z-t,-1)
    add(g,'L3  Lower negative round pad with jog','link',land(neg,'BN',1,out+t,.27,11.58,'图 02、04、11'))
    # Positive lead laps. The hidden part under KT15 is intentionally an outline only.
    pos=land(B(-2.15,1.49,a-t,a,15.13,20.91,.31,'y'),'BP',-1,a-t,-.37,19.42,'图集 05、06，图 12')
    add(g,'L4  B positive FPC terminal','link',pos)
    pos2=B(-1.51,1.65,-7.60,-7.60+t,5.84,9.61,.20,'y')
    add(g,'L5  Positive overlap','link',pos2)
    add(g,'L6  Covered KT15 span - exterior only','amber',B(-2.08,2.19,-7.97,-7.21,9.61,15.13,.065))
    return spots

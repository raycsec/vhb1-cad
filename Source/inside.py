"""VHB1 A3 | Interior packaging study, image-derived envelopes. Units mm.
The node tree is shared by build123d and the native FreeCAD generator.
No electrical connectivity, pin functions, supplier or board revision is asserted.
"""
def layout(P,I):
    from routing import routing,slab
    H=P['height'];C=I['cell_pitch']/2; r=I['wrapped_diameter']/2
    h=I['cell_length']; z=I['cell_z']; top=z+h
    r0=r+I['radial_gap']; q=I['seat_z']; t=H-I['roof']
    f=-P['body_thickness']/2+P['guide_depth']+P['pad_recess']+P['pad_thickness']
    a=I['board_outer_y'];b=a+I['board_t'];w=I['board_width']/2
    xj=P['jack_x'];yj=P['jack_y'];zj=H-P['jack_depth']-.25
    groups={};colors={
        'link':'B8BDC2','can':'ADAFAB','wrap':'A5CE44','gasket':'424955','paper':'EBE4D4','nickel':'8C9299',
        'fr4':'AD934E','standoff':'27292D','foam':'374149','signal':'BF7436','pcb':'164E39','tin':'C2CACF',
        'gold':'E4AE54','ic':'222831','ceramic':'B49263','legend':'E9E8D7','bond':'292E35','fpc':'543522','amber':'DAA311','ivory':'EAE8D6','blue':'275354'}
    def Z(x,y,u,v,R,corner=0):return ['z',x,y,u,v,R,corner]
    def Y(x,u,v,zz,R):return ['y',x,u,v,zz,R,0]
    def B(x1,x2,y1,y2,z1,z2,corner=0,axis='all'):return ['box',x1,x2,y1,y2,z1,z2,corner,axis]
    def cut(shape,*holes):return ['cut',shape,*holes]
    def U(*pieces):return ['fuse',*pieces]
    def donut(x,lo,hi,R,Ri):return cut(Z(x,0,lo,hi,R),Z(x,0,lo-.1,hi+.1,Ri))
    def add(group,name,material,desc):groups.setdefault(group,[]).append([name,material,desc])
    # Machine tool for the twin bores and the stepped front throat. Allow a pocket for the prismatic connector can.
    # Image 06 and reverse angle 13. A continuous inclined surface follows the
    # outer entrance. The twin cylindrical seats trim its flanks into a trapezoid.
    from math import hypot
    flat=I['front_inner_flat_y'];lip=I['front_inner_lip_y'];land=I['rear_land_y']
    d1=I['front_ramp_start_d'];d2=I['front_ramp_end_d'];ramp_r=I['front_ramp_blend']
    rise=lip-flat;run=d2-d1;length=hypot(rise,run)
    assert rise>0 and run>0 and d1>I['roof']
    u=rise/length;v0=run/length; inset=ramp_r*rise/(length+run)
    a1=(flat,H-d2);a2=(lip,H-d1)
    def blend(pt,sign):
        y0,z0=pt
        s=sign*inset
        ya,za=y0,z0-s
        yb,zb=y0+u*s,z0+v0*s
        yc,zc=ya+sign*ramp_r,za
        ny,nz=ya+yb-2*yc,za+zb-2*zc
        scale=ramp_r/hypot(ny,nz)
        mid=(yc+ny*scale,zc+nz*scale)
        return [(ya,za),(mid,(yb,zb))] if sign>0 else [(yb,zb),(mid,(ya,za))]
    throat=slab('yz',-C,C,[(flat,q),*blend(a1,1),*blend(a2,-1),(lip,t),(land,t),(land,q)])
    throat[0]='throat'
    # Relief around the continuous raised strip. Profile in the X,d plane as seen inside the front shell.
    path=[(-C,1.20),(-4.11,1.20),(-4.11,20.77),((-3.684,21.802),(-2.65,22.23)),
          (-.68,22.23),((-.086,22.35),(.416,22.684)),(2.071,24.34),((2.39,24.82),(2.50,25.375)),(2.50,50.70),
          ((2.075,51.726),(1.05,52.15)),(-1.05,52.15),((-2.125,52.595),(-2.57,53.67)),
          (-2.57,60.75),((-2.13066,61.81066),(-1.07,62.25)),(4.57,62.25),((5.369,61.919),(5.70,61.12)),
          (5.70,1.20),(C,1.20),(C,H-q),(-C,H-q)]
    seg=[];last=path[0]
    for u in path[1:]+[path[0]]:
        if type(u[0])is tuple:seg.append([last,*u]);last=u[1]
        else:seg.append([last,u]);last=u
    recess=['profile',-9.35,-6.14,seg]
    # Roll the left contact ledge before trimming with both cylindrical seats.
    # The two short edges on the narrow lip then seed the tangent flank chains.
    # Coordinates are geometric selectors, never persistent edge indices.
    from math import sqrt
    pad=['edgeRoll','ContactLedgeRound',-4.11,flat,H-12,I['front_pad_edge_r'],U(throat,recess)]
    trimmed=U(pad,Z(-C,0,q,t,r0),Z(C,0,q,t,r0))
    throat_edge=C-sqrt(r0*r0-lip*lip)
    core=['edgeRoll','RampFlankRound',throat_edge,lip,(t+a2[1]+inset)*.5,I['front_flank_r'],trimmed]
    cavity=U(core,B(-2.74,2.74,5.73,9.81,zj-.02,H-.85),B(-4.01,4.01,-8.02,-7,2.7,16.55))
    # Flat-back copper blocks contact the flex over the entire footprint.
    # No separate stand-off, pedestal or solder thickness imposed.
    assert abs(f-a)<1.e-6, 'Contact thickness must terminate on board_outer_y'
    for i,X in enumerate([-C,C]):
        g=('E  Cell L' if i==0 else 'F  Cell R')+' - NCR18650GA envelope'
        def loc(u,v):return (z+u,z+v) if i else (top-v,top-u)
        def can(u,v,R,rf=0):return Z(X,0,*loc(u,v),R,rf)
        def washer(u,v,R,Ri):return donut(X,*loc(u,v),R,Ri)
        e='CL' if not i else 'CR'
        def spin(path):
            seg=slab('xy',0,1,path)[-1]
            return ['spun',X,[[(rad,z+u if i else top-u)for rad,u in row] for row in seg]]
        # Visible ring at the positive end, with a continuous outer jacket following the recessed neck.
        def shell_line(R):
            from math import sqrt
            rad=(.21**2+.52**2)/.42
            offset=rad-sqrt(rad*rad-.26*.26)
            return [(R,.73),(R,h-3.84),((R-offset,h-3.58),(R-.21,h-3.32)),
              ((R-.37,h-2.90),(R-.21,h-2.48)),((R-offset,h-2.22),(R,h-1.96)),(R,h-1.05)]
        a1=r-.105
        inner=shell_line(a1)
        path=[(0,.15),(r-.71,.15),((r-.27,.32),(a1,.73)),*inner[1:],((r-.20,h-.79),(r-.44,h-.64)),(0,h-.64)]
        add(g,e+'1  Steel can with rolled neck','can',spin(path))
        reverse=[(a1,h-1.96),(inner[4][0],inner[3][1]),(inner[3][0],inner[2][1]),(inner[2][0],inner[1]),(a1,.73)]
        from math import sqrt
        shoulder=(.34**2+.518**2)/.68
        arc_inset=shoulder-sqrt(shoulder**2-.32**2)
        base=(.71**2+.68**2)/1.42
        foot=base-sqrt(base**2-.485**2)
        add(g,e+'2  Heat shrink jacket','wrap',spin([(r-.71,.05),((r-foot,.245),(r,.73)),*shell_line(r)[1:],
            ((r-arc_inset,h-.73),(r-.34,h-.532)),(r-.34,h-.64),(r-.44,h-.64),
            ((r-.20,h-.79),(a1,h-1.05)),*reverse,((r-.27,.32),(r-.71,.15))]))
        add(g,e+'3  Bottom disc','nickel',can(0,.15,r-1.5,.056))
        add(g,e+'4  Terminal gasket','gasket',washer(h-.64,h-.18,r-.98,4.15))
        add(g,e+'5  Pressed terminal','nickel',spin([(0,h-.64),(4.1,h-.64),(4.1,h-.39),(3.89,h-.39),
            ((3.66,h-.34),(3.58,h-.19)),((3.524350288425,h-.055649711575),(3.39,h)),(0,h)]))
        add(g,e+'6  Rolled lip','can',spin([(r-.98,h-.64),(r-.34,h-.64),(r-.34,h-.55),
           ((r-.45,h-.29),(r-.71,h-.18)),(r-.98,h-.18)]))
        add(g,e+'7  Annular end insulator','paper',washer(h-.18,h-.01,r-.59,4.70))
        add(g,e+'8  Jacket end return','wrap',washer(.012,.15,r-.71,r-1.45))
    # Front locator tooling
    holes=[(I['front_post_x'],I[z]) for z in ('front_post_z','foot_post_z')]
    g='J  FPC + FR4 stiffener + contact pads'
    def drilled(o):return cut(o,*[Y(x,a-.3,-6.74,v,1.11)for x,v in holes])
    add(g,'F05  Registration dot','legend',Y(-1.88,a-.02,a,46.26,.95))
    for k in range(12):
        add(g,'F%02d  Matrix pad'%(k+10),'gold',Y(-1.80+(k%3)*.52,a-.016,a,59.72+(k//3)*.49,.132))
        add(g,'F%02d  B positive via array'%(k+22),'gold',Y(1.2+(k%3)*.52,a-.016,a,22.6+(k//3)*.49,.132))
    g='K  Main board and DC socket'
    y=I['rear_inner'];out=y+I['rear_thickness'];v=I['rear_width']/2
    loc=[(I['rear_post_x'],I[z]) for z in ('rear_post_z','foot_post_z')]
    vias=[(3.68,57.80-.73*k)for k in range(9)]
    # Photos 02, 04 and 11. One planar PCB with a through notch open at the socket end.
    # The two side strips are coplanar with the board. No return below the socket.
    jx=I['jack_case_width']/2
    notch=jx+I['jack_edge_gap'];root_z=I['jack_slot_root_z']
    assert jx<notch<v and 57.7<root_z<zj
    blank=U(B(-v,v,y,out,10.21,58.1,.19,'y'),B(-v,v,y,out,57.7,66.44,.16,'y'))
    slot=B(-notch,notch,y-.25,out+.25,root_z,67.44,I['jack_slot_root_r'],'y')
    add(g,'R01  DJ27-R0D PCB','pcb',cut(blank,slot,B(-1.24,-.52,y-.12,out+.1,I['flex_joint_start_z']-4*I['flex_joint_pitch']-1.33,I['flex_joint_start_z']+1.31,.115,'y'),
      *[Y(x,y-.1,out+.1,zz,.94)for x,zz in loc],*[Y(x,y-.1,out+.1,zz,.148)for x,zz in vias]))
    for k,(x,zz) in enumerate(vias):
        add(g,'V%02d  Plated barrel'%(k+1),'gold',cut(U(Y(x,y-.01,out+.01,zz,.148),Y(x,out,out+.032,zz,.20),Y(x,y-.021,y,zz,.32)),Y(x,y-.1,out+.1,zz,.092)))
    for k,(x,zz)in enumerate(loc):
        add(g,'R0%d  Fiducial'%(k+4),'legend',Y((I['fid_far_x'] if k else I['fid_near_x']),out,out+.015,(I['fid_far_z'] if k else 52.7),.66))
    # Stamped shell with two rectangular windows, interrupted seam and tangs.
    tongue=U(B(-.79,-.49,9.20,9.98,63.25,65.86,.145,'y'),
              B(.49,.79,9.20,9.98,63.25,65.86,.145,'y'),
              B(-.79,.79,9.20,9.98,65.50,66.02,.25,'y'))
    crimps=[B(x-.24,x+.24,9.20,9.9,z-.62,z+.62,.135,'y') for x in (-jx,jx) for z in (61.96,65.42)]
    spring=slab('yz',-.49,.49,[(9.52,63.26),(9.75,63.26),(9.75,63.8),
         ((9.695,64.37),(9.66,64.88)),(9.66,65.32),(9.54,65.32),(9.54,64.85)])
    shield=cut(B(-jx,jx,5.85,9.75,zj,H-.85,.15,'z'),
            Z(0,yj,zj-.12,H,1.75),B(-.86,.86,9.31,9.9,60.98,61.79,.29,'y'),tongue,
            B(-.55,.55,9.36,9.90,63.44,65.77),*crimps)
    add(g,'R08  Shield with spring tongue and side rebates','can',U(shield,cut(spring,Z(0,yj,zj-.12,H,1.75))))
    for k,sgn in enumerate([-1,1]):
        x=sgn*1.86
        add(g,'R%02d  Jack solder foot'%(9+k),'tin',U(B(x-.29,x+.29,y-.35,out+.11,root_z,zj,.045,'z'),
           B(x-.39,x+.39,out,out+.11,root_z-1.29,root_z+.44,.36,'y')))
    spots=routing(I,C,z,top,a,b,w,y,out,B,Z,Y,U,cut,add,holes,loc,drilled)
    # Pixel centres from the passives visible in two clusters in photos 02 and 11.
    for j,(u,vv)in enumerate([(433,966),(461,967),(486,965),(515,964),(537,961),(661,923),(685,923),(710,922),(735,922),(758,927),(781,944)]):
        x=(vv-(975.5-.016*(u-175)))/13.8
        zz=67.58-(u-60)*.07365
        add(g,'M%02d  Visible component envelope'%(j+1),'ceramic' if j in [1,4,7,9] else 'tin',B(max(-.48,x-.48) if j<=4 else x-.48,x+.48 if j>4 else max(x+.48,.04),out,out+.43,zz-.417,zz+.417,.043))
    # Back shell retaining features observed in photos 5, 10, 13.
    # Measure from the inner perimeter of user images 05 and 10. Distance from datum
    # of the crossbars, averaged across the two separate photo registrations.
    def wall(path):
        seg=[]
        last=path[0]
        for u in path[1:]+[path[0]]:
            if type(u[0])is tuple:seg.append([last,*u]);last=u[1]
            else:seg.append([last,u]);last=u
        return ['profile',land-I['jack_stop_height'],land+.11,[[(x,H-zz)for x,zz in a]for a in seg]]
    # The shallow guides, the two raised U-shaped ears and the bowed stop
    # are different features in photos 05, 10 and 13. Heights are estimates.
    guide=land-I['jack_rail_height'];ear=land-I['jack_lug_height']
    cross=land-I['jack_cross_height'];web=land-I['jack_web_height']
    assert y+I['rear_thickness']<ear<guide<land
    y1,y2=8.34,9.18
    ribs=[B(-3.55,3.55,y1,y2,8.00,8.50),B(-3.55,-3.05,y1,y2,8.23,13.78),B(3.05,3.55,y1,y2,8.23,13.78),
          B(-3.41,3.41,cross,land+.11,58.02,58.50),
          wall([(-3.41,58.30),(-3.41,55.31),((-0.0,56.09),(3.41,55.31)),(3.41,58.30),(2.96,58.30),(2.96,55.93),
                    ((0.,56.54),(-2.96,55.93)),(-2.96,58.30)]),
          B(-.23,.23,web,land+.11,56.26,58.20)]
    for sign in [-1,1]:
        def lug(x,u,z1,z2,level):
            left,right=sorted([x*sign,u*sign])
            return B(left,right,level,land+.11,z1,z2)
        # One continuous open U per side. Radius at the two outboard corners.
        r_lug=I['jack_lug_outer_r'];rr=r_lug*(1-2**-.5)
        tip=[(2.91,60.50),(4.60-r_lug,60.50),((4.60-rr,60.50+rr),(4.60,60.50+r_lug)),
             (4.60,63.74-r_lug),((4.60-rr,63.74-rr),(4.60-r_lug,63.74)),
             (2.91,63.74),(2.91,63.26),(4.12,63.26),(4.12,60.98),(2.91,60.98)]
        def mirror(pt):return (sign*pt[0],pt[1])
        points=[tuple(map(mirror,pt)) if isinstance(pt[0],tuple)else mirror(pt) for pt in tip]
        u_lug=slab('xz',ear,land+.11,points);u_lug[0]='ear'
        ribs.extend([lug(2.91,3.41,58.23,60.86,guide),lug(2.91,3.41,63.32,67.40,guide),u_lug])
    groups[g].sort(key=lambda a:a[0])
    front=next(n for n in groups if n[0]=='J');groups[front].sort(key=lambda a:a[0])
    return dict(spots=spots,colors=colors,groups=groups,cavity=cavity,ribs=ribs)



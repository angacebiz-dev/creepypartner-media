import sys,json,random,math,time
from lib import *
tl={r[0]:(r[1],r[2]) for r in json.load(open(D+'tl.json'))};ks=list(tl)
st={k:(0 if i==0 else tl[k][0]-.15) for i,k in enumerate(ks)};en={k:(st[ks[i+1]] if i+1<len(ks) else 80.1) for i,k in enumerate(ks)}
N={k:int(math.ceil((en[k]-st[k])*12))+2 for k in ks}
def door(x,y,m,mk,num,mn,side=0,glow=None):
    """door in wall; side -1 left wall,1 right wall,0 end wall"""
    r={-1:math.pi/2,1:-math.pi/2,0:0}[side]
    g=bpy.data.objects.new('d',None);bpy.context.collection.objects.link(g)
    A=[box((0,0,1.05),(.95,.06,2.1),m,bev=.01)]
    for z,h in((.55,.7),(1.5,.85)):A.append(box((0,-.035,z),(.66,.02,h),mk,bev=.012))
    A.append(box((-.53,-.01,1.07),(.1,.12,2.2),mk));A.append(box((.53,-.01,1.07),(.1,.12,2.2),mk));A.append(box((0,-.01,2.17),(1.16,.12,.1),mk));A.append(sph((.39,-.09,1.0),.035,mk))
    A.append(text(num,(0,-.052,1.985),.1,mn,rot=(math.pi/2,0,0),ext=.004))
    for o in A:o.parent=g
    g.location=(x,y,0);g.rotation_euler=(0,0,r);return g
def A():
    s=reset();rnd=random.Random(4);wall=mat('w',.10,bump=6);dark=mat('d',.03);lit=mat('l',.9,emit=2.2);dim=mat('dm',.4,emit=.35);red=mat('r',col=RED,emit=9);sky=.012
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(sky,sky,sky,1)
    box((0,40,-.05),(140,140,.1),mat('st',.09,.35))
    def bld(x,y,w,d,h,p,fl=None):
        box((x,y,h/2),(w,d,h),wall);n=int(w/1.5);fz=int(h/3)
        for i in range(n):
            for j in range(1,fz):
                q=(j==10 and i==n-3 and fl);z=j*3+.2;xx=x-w/2+(i+.5)*w/n
                box((xx,y-d/2-.02,z),(.72,.08,1.45),red if q else(lit if rnd.random()<p*.45 else(dim if rnd.random()<p*.6 else dark)))
        box((x,y-d/2,h),(w+.6,.8,.7),wall)
    bld(0,30,21,14,42,.42,True);bld(-22,34,16,14,27,.25);bld(21,36,15,14,33,.25);bld(-38,26,12,14,18,.3);bld(38,30,12,14,22,.3)
    box((0,21.5,4.2),(8,3.6,.35),mat('mq',.3));box((0,19.7,4.2),(8,.1,.7),lit);text('HOTEL PRESIDENT',(0,19.6,4.2),.62,dark,rot=(math.pi/2,0,0),ext=.02)
    for x in(-11,11):cyl((x,17,2.6),.07,5.2,dark);sph((x,17,5.4),.28,lit);l=bpy.data.lights.new('p','POINT');l.energy=350;o=bpy.data.objects.new('p',l);o.location=(x,16.6,5.4);bpy.context.collection.objects.link(o)
    area((-30,-25,45),(0,30,15),9000,20,20);area((40,0,30),(0,30,20),2500,12,12)
    cam([(1,(-3,-10,1.8),(0,30,9)),(N['A'],(-1,-6,2.2),(2.2,30,25))],lens=24);go('A',N['A'])
def desk(m):box((0,0,-.03),(3,2,.06),m,bev=.01)
def B(strike=False,sc='B'):
    s=reset();desk(mat('w',.16,.45,bump=9));pg=mat('p',.78);ink=mat('i',.02);blk=mat('k',.03,.3)
    box((-.31,0,.012),(.6,.84,.024),pg);box((.31,0,.012),(.6,.84,.024),pg);box((0,0,.004),(1.28,.9,.008),blk)
    ln=mat('ln',.45)
    for i in range(11):
        for x in(-.31,.31):box((x,.3-.062*i,.0243),(.54,.0013,.0004),ln)
    text('GUEST REGISTER',(-.31,.36,.0246),.036,ink);text('JANUARY 1935',(.31,.36,.0246),.036,ink)
    H='HomemadeApple-Regular.ttf';rnd=random.Random(2)
    for i,nm in enumerate(['','','','']):pass
    gr=mat('gr',.3)
    for i in range(5):
        text(['J. Hale','Mrs. A. Pratt','W. Dunn','C. R. Moss','E. Vance'][i],(-.55,.285-.062*i,.0246),.044,gr,font=H,al='LEFT')
    text('Roland T. Owen',(-.565,-.03,.0246),.066,ink,font=H,al='LEFT');text('Los Angeles',(.1,-.03,.0246),.066,ink,font=H,al='LEFT')
    if strike:
        r=box((-.29,-.027,.0262),(.56,.0065,.002),mat('r',col=RED,emit=1.2));f0=int(4.6*12);key(r,'scale',[(1,.0001),(f0,.0001),(f0+7,.33)],0);key(r,'location',[(1,-.57),(f0,-.57),(f0+7,-.405)],0)
    else:
        cyl((.16,-.17,.075),.012,.42,blk,rot=(.35,1.25,.6));cyl((-.03,-.3,.03),.0035,.05,mat('n',.7,.2),rot=(.35,1.25,.6),r2=.012)
        g=mat('rt',col=RED,emit=.25);box((.98,-.2,.012),(.2,.34,.02),g,rot=(0,0,.4),bev=.01);text('1046',(.985,-.21,.024),.075,pg,rot=(0,0,.4+math.pi/2));cyl((.86,.06,.012),.05,.012,mat('br',.5,.25));box((.8,.2,.012),(.025,.22,.01),mat('b2',.5,.25),rot=(0,0,.4))
    spot((-1.3,1.2,1.7),(0,0,0),55,55,.7,.1);area((2,-1,1.5),(0,0,0),3,1,1)
    if strike:cam([(1,(-.1,-.75,.62),(-.2,-.0,0)),(N[sc],(-.3,-.5,.42),(-.31,-.02,0))],lens=38,dof=(.72,5))
    else:cam([(1,(.5,-1.15,.95),(.25,0,0)),(N[sc],(-.26,-.6,.5),(-.27,-.02,0))],lens=38,dof=(.85,4))
    go(sc,N[sc])
def C():
    s=reset();desk(mat('w',.2,.4,bump=8));blk=mat('k',.05,.35);wh=mat('wh',.75,.5);md=mat('md',.35,.4)
    sph((-.62,0,.05),.16,blk,(1.2,.6,.28));box((-.34,0,.05),(.34,.05,.035),blk,bev=.015)
    for i in range(9):
        for j in range(5):cyl((-.76+.035*i,-.05+.026*j,.115),.004,.07,wh,v=5)
    box((.08,.02,.012),(.44,.03,.02),md,rot=(0,0,.25),bev=.006)
    for i in range(24):
        a=.25;x=-.2+i*.0175;box((.08+x*math.cos(a)+.045*math.sin(a),.02+x*math.sin(a)-.045*math.cos(a),.012),(.006,.075,.01),md,rot=(0,0,a))
    t=cyl((.68,0,.05),.055,.36,wh,rot=(0,math.pi/2,-.35));t.scale=(1,.75,1);cyl((.9,-.08,.045),.03,.06,mat('rc',col=RED,rough=.4),rot=(0,math.pi/2,-.35));text('TOOTH\nPASTE',(.66,.005,.108),.05,blk,rot=(0,0,-.35))
    spot((-1.5,1.4,1.5),(0,0,0),50,60,.6,.06);area((2,-2,1.2),(0,0,0),2.5,1,1)
    cam([(1,(-.95,-.8,.42),(-.6,0,.03)),(N['C'],(.75,-.85,.45),(.55,0,.03))],lens=36,dof=(.95,2.4));go('C',N['C'])
def hall(L=17,openend=False):
    w=mat('w',.24,bump=14);t=mat('t',.07);d=mat('d',.12,.45);dk=mat('dk',.08,.5);nm=mat('n',.75,.3);rd=mat('nr',col=RED,emit=2.5);car=mat('car',.09,1,bump=60)
    box((0,L/2-2,-.05),(2.2,L+4,.1),car);box((0,L/2-2,2.75),(2.2,L+4,.1),mat('ce',.2));box((-1.12,L/2-2,1.35),(.1,L+4,2.8),w);box((1.12,L/2-2,1.35),(.1,L+4,2.8),w)
    for x in(-1.06,1.06):box((x,L/2-2,.09),(.03,L+4,.18),t);box((x,L/2-2,.95),(.03,L+4,.05),t)
    k=1030
    for i in range(6):
        for sd in(-1,1):door(sd*1.05,1.2+i*2.6,d,dk,str(k+i*2+(sd>0)),nm,side=sd)
    for i in range(3):
        y=2.5+i*5.2;sph((0,y,2.62),.13,mat('lp',.9,emit=5),(1,1,.5));l=bpy.data.lights.new('p','POINT');l.energy=(16,9,5)[i];l.shadow_soft_size=.12;o=bpy.data.objects.new('p',l);o.location=(0,y,2.42);bpy.context.collection.objects.link(o)
    return w,d,dk,nm,rd
def Dd():
    s=reset();L=17;w,d,dk,nm,rd=hall(L);box((0,L+.05,1.35),(2.2,.1,2.8),w);door(0,L-.03,d,dk,'',rd)
    text('1046',(0,L-.12,1.52),.27,rd,rot=(math.pi/2,0,0),ext=.01);spot((0,L-3,2.5),(0,L,1.2),45,50,.8)
    cam([(1,(.25,-.8,1.5),(0,L,1.35)),(N['D'],(0,L-3.4,1.45),(0,L,1.42))],lens=26);go('D',N['D'])
def room():
    w=mat('w',.2,bump=9);box((0,0,-.05),(5,5,.1),mat('f',.13,.6,bump=20));box((-2.5,0,1.4),(.1,5,2.9),w);box((0,2.5,1.4),(5,.1,2.9),w);box((2.5,0,1.4),(.1,5,2.9),w)
    b=mat('bed',.5,bump=5);box((-.7,1.45,.28),(2.1,1.5,.26),mat('fr',.06),bev=.02);box((-.7,1.45,.47),(2.05,1.45,.2),b,bev=.07);box((-1.45,1.45,.63),(.42,.95,.16),mat('pl',.75),bev=.06);box((-1.78,1.45,.7),(.06,1.6,.95),mat('hb',.07),bev=.02)
    box((1.0,2.1,.32),(.5,.5,.64),mat('ns',.09),bev=.015);cyl((1.0,2.15,.76),.05,.24,mat('lb',.1));cyl((1.0,2.15,.98),.17,.24,mat('ls',.3),r2=.1)
def E():
    s=reset();room();man((-.1,.98,.03),mat('su',.035,.9),'sit',face=0,skin=mat('sk',.16))
    a=area((.9,-4.6,1.5),(-.1,1.3,.8),0,.8,2);key(a.data,'energy',[(1,2),(8,2),(26,210)])
    box((-2.2,-2.5,1.4),(4.6,.1,2.9),mat('bk',.1));box((2.1,-2.5,1.4),(1.0,.1,2.9),mat('bk2',.1));box((1.1,-2.5,2.5),(1.1,.1,.75),mat('bk3',.1))
    mk=man((1.45,-3.1,0),mat('md',.05),'stand',face=math.pi);area((2,-1.5,2.6),(-.1,1,.5),2.2,1,1)
    cam([(1,(1.75,-1.9,1.35),(-.15,1.25,.75)),(N['E'],(1.0,-1.0,1.2),(-.15,1.2,.82))],lens=30);go('E',N['E'])
def F():
    s=reset();desk(mat('w',.12,.45,bump=9));H='HomemadeApple-Regular.ttf';ink=mat('i',.03);pg=mat('p',.8)
    box((0,0,.004),(.62,.44,.003),pg,rot=(0,0,.08));text('Don:',(-.25,.115,.0058),.075,ink,font=H,al='LEFT',rot=(0,0,.08));text('I will be back in\nfifteen minutes.',(-.225,-.005,.0058),.058,ink,font=H,al='LEFT',rot=(0,0,.08),lead=1.05);text('Wait.',(.06,-.135,.0058),.075,ink,font=H,al='LEFT',rot=(0,0,.08))
    r=box((.15,-.17,.0065),(.2,.006,.002),mat('r',col=RED,emit=1.2),rot=(0,0,.1));f0=int(4.9*12);key(r,'scale',[(1,.0001),(f0,.0001),(f0+6,.2)],0)
    cyl((.36,-.02,.013),.011,.36,mat('pn',.2,.4),rot=(math.pi/2,0,.35),v=6);cyl((-.6,.3,.2),.06,.4,mat('lb',.1,.3));cyl((-.6,.3,.02),.15,.04,mat('lb2',.1,.3))
    spot((-.6,.35,.85),(0,0,0),22,80,.8,.08);cam([(1,(.3,-.75,.62),(.0,.02,0)),(N['F'],(.05,-.52,.46),(.02,-.02,0))],lens=38,dof=(.7,4));go('F',N['F'])
def G():
    s=reset();w=mat('w',.2,bump=9);box((0,.75,1),(5,.1,3),w);box((0,0,-.05),(5,4,.1),mat('f',.12,.6,bump=20));blk=mat('k',.025,.22);box((0,.35,.35),(.8,.55,.7),mat('ns',.13,.4,bump=7),bev=.02)
    cyl((-.08,.3,.715),.085,.03,blk,v=40);cyl((-.08,.3,.74),.06,.03,blk,r2=.02,v=40);cyl((-.08,.3,.86),.014,.25,blk);sph((-.08,.3,.99),.024,blk);cyl((-.08,.255,1.005),.018,.07,blk,rot=(math.pi/2,0,0));cyl((-.08,.205,1.005),.03,.05,blk,rot=(math.pi/2,0,0),r2=.052,v=32);cyl((-.08,.179,1.005),.043,.004,mat('ms',.25,.4),rot=(math.pi/2,0,0),v=32)
    cyl((-.02,.3,.95),.006,.11,mat('hk',.55,.25),rot=(0,math.pi/2,0));cyl((.035,.28,.95),.005,.05,mat('hk2',.55,.25),rot=(math.pi/2,0,0))
    p=bpy.data.objects.new('sw',None);bpy.context.collection.objects.link(p);p.location=(.34,.0,.72);P=[]
    n=30
    P.append(cyl((0,0,-.18),.006,.36,blk,v=8));P.append(cyl((0,0,-.39),.018,.07,blk,r2=.012));P.append(cyl((0,0,-.45),.02,.07,blk));P.append(cyl((0,0,-.505),.042,.05,blk,r2=.02,v=32));P.append(cyl((0,0,-.532),.043,.008,mat('ep',.25,.4),v=32))
    for o in P:o.parent=p
    c=bpy.data.curves.new('cd','CURVE');c.dimensions='3D';c.bevel_depth=.006;sp=c.splines.new('NURBS');pts=[(-.02,.27,.71),(.06,.2,.71),(.14,.26,.71),(.22,.17,.71),(.3,.1,.712),(.345,.04,.715),(.342,.0,.70)];sp.points.add(6)
    for q,pp in zip(sp.points,pts):q.co=(*pp,1)
    sp.use_endpoint_u=True;o=bpy.data.objects.new('cd',c);bpy.context.collection.objects.link(o);c.materials.append(blk)
    for f in range(1,N['G']+1):p.rotation_euler=(.05*math.sin(f/12*2.6),.26*math.exp(-f/90)*math.sin(f/12*2.9),0);p.keyframe_insert('rotation_euler',frame=f)
    
    spot((-1.4,-1.5,1.9),(.15,.3,.6),110,45,.6,.05);area((2,-1,.6),(.2,.2,.5),2.5,.6,.6)
    cam([(1,(.8,-1.75,1.0),(.12,.2,.66)),(N['G'],(.72,-1.3,.72),(.2,.1,.52))],lens=34);go('G',N['G'])
def Hh():
    s=reset();w=mat('w',.24,bump=14);d=mat('d',.12,.45);dk=mat('dk',.08,.5);rd=mat('nr',col=RED,emit=2.5)
    box((-1.85,0,1.4),(2.6,.12,2.9),w);box((1.85,0,1.4),(2.6,.12,2.9),w);box((0,0,2.55),(1.12,.12,.75),w);box((0,-1.5,-.05),(6,3,.1),mat('car',.09,1,bump=60));box((0,2,-.05),(6,4,.1),mat('f',.1,.7))
    for x in(-.56,.56):box((x,-.04,1.07),(.1,.14,2.2),dk)
    box((0,-.04,2.17),(1.2,.14,.1),dk);g=bpy.data.objects.new('hinge',None);bpy.context.collection.objects.link(g);g.location=(-.5,0,0);Q=[box((.5,0,1.05),(.98,.06,2.1),d,bev=.01),box((.5,-.035,.55),(.66,.02,.7),dk,bev=.012),box((.5,-.035,1.3),(.66,.02,.5),dk,bev=.012),sph((.9,-.09,1.0),.04,dk),text('1046',(.5,-.04,1.78),.24,rd,rot=(math.pi/2,0,0),ext=.01)]
    for o in Q:o.parent=g
    key(g,'rotation_euler',[(1,0),(14,0),(N['H']-22,1.45)],2)
    box((0,3.2,1.4),(6,.1,2.9),mat('bw',.12));box((1.2,2.4,.28),(1.6,1.2,.5),mat('bd',.25,bump=5),bev=.06)
    rr=random.Random(5)
    for x,y,rt in((.05,1.25,.3),(-.35,1.6,1.1),(.35,1.75,-.6)):
        c=bpy.data.curves.new('rope','CURVE');c.dimensions='3D';c.bevel_depth=.013;sp=c.splines.new('NURBS');sp.points.add(9)
        for i,pp in enumerate(sp.points):pp.co=(-.3+.075*i+rr.uniform(-.05,.05),rr.uniform(-.13,.13),.02+rr.uniform(0,.02),1)
        sp.use_endpoint_u=True;o=bpy.data.objects.new('rope',c);o.location=(x,y,0);o.rotation_euler=(0,0,rt);bpy.context.collection.objects.link(o);c.materials.append(mat('rp',.6))
    area((0,-2.8,2.5),(0,1.2,0),62,.8,.8)
    cam([(1,(.35,-2.9,1.5),(0,0,1.35)),(N['H'],(.12,-1.05,1.45),(.0,1.5,.35))],lens=30);go('H',N['H'])
def I():
    s=reset();w=mat('w',.2,bump=9);box((0,.9,1.4),(4,.1,3),w);box((-1.3,.4,1.4),(.1,1.1,3),w);box((1.3,.4,1.4),(.1,1.1,3),w);box((0,.4,-.05),(4,3,.1),mat('f',.1));me=mat('m',.55,.25);cyl((0,.4,1.75),.018,2.6,me,rot=(0,math.pi/2,0))
    for k,x in enumerate((-.75,-.3,.05,.42,.85)):
        c=bpy.data.curves.new('h','CURVE');c.dimensions='3D';c.bevel_depth=.008
        sp=c.splines.new('POLY');pts=[(0,0,-.1),(.21,0,-.24),(-.21,0,-.24),(0,0,-.1),(0,0,-.03),(.03,0,.0),(.02,0,.03),(-.015,0,.03),(-.03,0,.01)];sp.points.add(len(pts)-1)
        for q,pp in zip(sp.points,pts):q.co=(*pp,1)
        o=bpy.data.objects.new('h',c);o.location=(x,.4,1.745);bpy.context.collection.objects.link(o);c.materials.append(mat('rh',col=RED,emit=.5) if k==2 else me)
        for f in range(1,N['I']+1,2):o.rotation_euler=(.22*math.exp(-f/60)*math.sin(f/12*3.2+k),0,1.25+.15*k);o.keyframe_insert('rotation_euler',frame=f)
    spot((-.5,-2.2,2.5),(0,.6,1.3),95,48,.5,.03);cam([(1,(-.7,-1.25,1.5),(-.2,.4,1.5)),(N['I'],(.35,-.95,1.45),(.1,.4,1.52))],lens=30);go('I',N['I'])
def J():
    s=reset();box((0,0,-.05),(30,30,.1),mat('f',.1,.5,bump=5));t=text('NOBODY',(0,0,.52),1.15,mat('r',col=RED,rough=.5,emit=.35),rot=(math.pi/2,0,0),ext=.12)
    f0=int(5.1*12);t.hide_render=True;t.keyframe_insert('hide_render',frame=1);t.hide_render=False;t.keyframe_insert('hide_render',frame=f0)
    c=man((0,1.2,0),mat('su',.03),'sit',0);c.hide_render=True
    for o in c.children:o.location=o.location
    box((0,.0,.23),(.44,.4,.05),mat('ch',.25)) if False else None
    sp=spot((0,-1.5,5.5),(0,0,0),0,34,.5,.1);key(sp.data,'energy',[(1,120),(f0-2,120),(f0,420)]);area((0,-6,3),(0,0,.5),6,2,2)
    ch=mat('chr',.3,.5);G=[box((0,.1,.46),(.46,.44,.05),ch,bev=.01),box((0,.31,.8),(.46,.04,.4),ch,bev=.01)]+[box((x,y,.22),(.045,.045,.45),ch) for x in(-.2,.2) for y in(-.09,.3)]
    for o in c.children:o.hide_render=True
    for o in G:o.keyframe_insert('hide_render',frame=1);o.hide_render=True;o.keyframe_insert('hide_render',frame=f0)
    cam([(1,(1.7,-3.4,1.5),(0,0,.5)),(f0-1,(.7,-2.6,1.2),(0,0,.5)),(f0,(0,-5.2,1.0),(0,0,.65)),(N['J'],(0,-4.7,.95),(0,0,.65))],lens=32)
    go('J',N['J'])
def Kk():B(True,'K')
def Ll():
    s=reset();L=17;w,d,dk,nm,rd=hall(L);box((0,L+.05,1.35),(2.2,.1,2.8),w);door(0,L-.03,d,dk,'',rd);text('1046',(0,L-.12,1.52),.27,rd,rot=(math.pi/2,0,0),ext=.01);spot((0,L-3,2.5),(0,L,1.2),45,50,.8)
    man((0,L-1.6,0),mat('su',.025,.9),'stand',face=math.pi)
    cam([(1,(0,L-4.6,1.4),(0,L,1.35)),(N['L'],(0,L-13.5,1.35),(0,L,1.3))],lens=30);go('L',N['L'])
F_={'A':A,'B':B,'C':C,'D':Dd,'E':E,'F':F,'G':G,'H':Hh,'I':I,'J':J,'K':Kk,'L':Ll}
if __name__=='__main__':
    for k in sys.argv[1]:
        t=time.time();F_[k]();print('##',k,N[k],'frames',round(time.time()-t,1),'s',flush=True)

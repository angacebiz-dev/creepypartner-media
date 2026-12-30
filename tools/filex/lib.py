import bpy,math,random,sys,os
from mathutils import Vector
D='/home/claude/fx/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    s.render.engine='CYCLES';c=s.cycles;c.samples=9;c.denoising_quality='FAST';c.denoising_prefilter='NONE';c.denoising_input_passes='RGB';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.use_adaptive_sampling=False
    s.render.resolution_x=768;s.render.resolution_y=432;s.render.fps=12;s.view_settings.view_transform='Standard';s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    return s
M={}
def mat(n,v=.5,rough=.8,emit=0,col=None,bump=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c=col or (v,v,v)
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
    if bump:
        nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump;bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;nt.links.new(t.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
RED=(.62,.035,.02)
def box(loc,size,m,rot=(0,0,0),bev=0,name='b'):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=size;o.data.materials.append(m);o.name=name
    if bev:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
        for p in o.data.polygons:p.use_smooth=True
    return o
def cyl(loc,r,h,m,rot=(0,0,0),v=24,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=loc,rotation=rot,vertices=v)
    o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth_by_angle();return o
def sph(loc,r,m,sc=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=20,ring_count=12,rotation=rot);o=bpy.context.object;o.scale=sc;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def text(t,loc,size,m,rot=(0,0,0),font='ArchivoBlack-Regular.ttf',ext=.0,al='CENTER',lead=1.0):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=size;c.extrude=ext;c.align_x=al;c.align_y='CENTER';c.space_line=lead;c.font=bpy.data.fonts.load(D+font,check_existing=True)
    o=bpy.data.objects.new('t',c);o.location=loc;o.rotation_euler=rot;bpy.context.collection.objects.link(o);c.materials.append(m);return o
def spot(loc,to,e,ang=40,blend=.5,size=.15):
    l=bpy.data.lights.new('s','SPOT');l.energy=e;l.spot_size=math.radians(ang);l.spot_blend=blend;l.shadow_soft_size=size;o=bpy.data.objects.new('s',l);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def area(loc,to,e,sx=1,sy=1):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.shape='RECTANGLE';l.size=sx;l.size_y=sy;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def cam(keys,lens=35,dof=None):
    """keys: [(frame,loc,target)]"""
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);s=bpy.context.scene;s.camera=o
    if dof: c.dof.use_dof=True;c.dof.focus_distance=dof[0];c.dof.aperture_fstop=dof[1]
    q=None
    for f,l,t in keys:
        o.location=l;o.rotation_mode='QUATERNION';n=(Vector(t)-Vector(l)).to_track_quat('-Z','Y')
        if q and q.dot(n)<0:n.negate()
        o.rotation_quaternion=q=n;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
    return o
def key(o,path,vals,idx=-1):
    for f,v in vals:
        if idx>=0:getattr(o,path)[idx]=v
        else:setattr(o,path,v)
        o.keyframe_insert(path,index=idx,frame=f)
def man(loc,m,pose='stand',face=0,skin=None,hat=False):
    """plain faceless figure built from joints; face=rotation about z"""
    skin=skin or m;p=bpy.data.objects.new('man',None);bpy.context.collection.objects.link(p);P=[]
    def limb(a,b,r1,r2,mm=m):
        a,b=Vector(a),Vector(b);d=b-a;o=cyl((a+b)/2,r1,d.length,mm,v=14,r2=r2);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();P.append(o);P.append(sph(a,r1,mm));P.append(sph(b,r2,mm))
    if pose=='stand':
        hz=.95;hip=(0,0,hz);kn=[(x,.0,.5) for x in(-.1,.1)];ft=[(x,0,.06) for x in(-.11,.11)];hd=[(-.27,-.02,.86),(.27,-.02,.86)];el=[(-.27,.03,1.14),(.27,.03,1.14)];lean=0
    else:
        hz=.55;hip=(0,0,hz);kn=[(x,-.45,.52) for x in(-.13,.13)];ft=[(x,-.47,.06) for x in(-.13,.13)];hd=[(-.09,-.42,.62),(.09,-.42,.62)];el=[(-.27,-.12,.72),(.27,-.12,.72)];lean=-.1
    sh=hz+.5
    P.append(sph((0,lean*.5,hz+.27),.2,m,(1.0,.62,1.75)));P.append(sph((0,0,hz+.02),.17,m,(1.05,.8,.75)));P.append(sph((0,lean,sh-.03),.2,m,(1.12,.6,.55)))
    for i,x in enumerate((-.1,.1)):
        limb((x,0,hz),kn[i],.095,.07);limb(kn[i],ft[i],.068,.045);P.append(sph((ft[i][0],ft[i][1]-.07,.045),.06,m,(.8,1.9,.7)))
        s=(-.23 if x<0 else .23,lean,sh-.02);limb(s,el[i],.062,.05);limb(el[i],hd[i],.048,.034);P.append(sph(hd[i],.045,skin,(.8,1,1.3)))
    limb((0,lean,sh),(0,lean*1.3,sh+.14),.055,.05,skin);hx=lean*1.7;P.append(sph((0,hx-.01,sh+.25),.115,skin,(.88,1,1.18)));P.append(sph((0,hx+.02,sh+.29),.12,m,(.92,1.0,.98)))
    for o in P:o.parent=p
    p.location=loc;p.rotation_euler=(0,0,face);return p
def go(sc,n):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=n;os.makedirs(D+'r/'+sc,exist_ok=True)
    a=sys.argv
    if 'still' in a:
        for f in (int(n*.25)+1,int(n*.85)+1): s.frame_set(f);s.render.filepath=f'{D}st/{sc}_{f:03d}.jpg';bpy.ops.render.render(write_still=True)
    elif 'time' in a:
        import time
        for f in (3,4,5): t=time.time();s.frame_set(f);s.render.filepath='/tmp/x.jpg';bpy.ops.render.render(write_still=True);print('##',sc,f,round(time.time()-t,1),flush=True)
    else: s.frame_step=1 if sc in 'DGHI' else 2;s.render.use_overwrite=False;s.render.filepath=D+'r/'+sc+'/';bpy.ops.render.render(animation=True)

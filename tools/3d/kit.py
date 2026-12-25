import bpy, math, sys, random
from mathutils import Vector
pi=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M.clear()
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
M={}
def mat(col,rough=.38,metal=0,emit=0,coat=.25,alpha=1,trans=0):
    k=(col,rough,metal,emit,coat,alpha,trans)
    if k in M: return M[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.2
    b.inputs['Transmission Weight'].default_value=trans
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    M[k]=m; return m
GOLD=lambda:mat('#FFC02E',.24,.45,emit=.10,coat=.7)
def fin(o,m,bevel=0,seg=4,smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.6
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
        n=o.modifiers.new('n','WEIGHTED_NORMAL') if bevel else None
    return o
def mesh(v,f,m,loc=(0,0,0),bevel=0,smooth=False,seg=3):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); o.location=loc
    return fin(o,m,bevel,seg,smooth)
def box(s,loc,m,bevel=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,bevel)
def cyl(r,h,loc,m,bevel=.02,n=48,r2=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot); return fin(bpy.context.object,m,bevel)
def sph(r,loc,m,scale=(1,1,1),sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=loc); o=bpy.context.object; o.scale=scale; return fin(o,m)
def lathe(prof,loc,m,n=64,ribs=0,depth=0):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*pi*i/n; k=1+(depth*(abs(math.cos(a*ribs/2))-.5) if ribs else 0)
            v.append((r*k*math.cos(a),r*k*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    return mesh(v,f,m,loc,0,True)
def ext(shapes,depth,loc,m,bevel=.02,rot=(pi/2,0,0),res=4):
    """2D shakl(lar)ni cho'zish; ichki shakl teshik bo'ladi"""
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(depth/2-bevel,0.001); c.bevel_depth=bevel; c.bevel_resolution=res
    for p in shapes:
        s=c.splines.new('POLY'); s.points.add(len(p)-1)
        for i,(x,y) in enumerate(p): s.points[i].co=(x,y,0,1)
        s.use_cyclic_u=True
    o=bpy.data.objects.new('e',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
def arch(w,h,spring=.55,n=10,x=0,y=0):
    """uchli ravoq konturi (pastdan boshlab)"""
    s=h*spring; P=[(-w/2,0),(-w/2,s)]
    for i in range(1,n+1):
        t=i/n; u=1-t; X=-w/2*u**3-w/2*3*u*u*t-w*.24*3*u*t*t; Y=s*u**3+(s+(h-s)*.52)*3*u*u*t+(s+(h-s)*.84)*3*u*t*t+h*t**3; P.append((X,Y))
    P+= [(-a,b) for a,b in P[:-1][::-1]]
    return [(a+x,b+y) for a,b in P]
def rrect(w,h,r,n=6,x=0,y=0):
    P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); P.append((cx+r*math.cos(a)+x,cy+r*math.sin(a)+y))
    return P
def star(r,k=.5,n=5,rot=90): return [((r if i%2==0 else r*k)*math.cos(math.radians(rot+i*180/n)),(r if i%2==0 else r*k)*math.sin(math.radians(rot+i*180/n))) for i in range(2*n)]
def island(top,side,rock,s=3.4,r=.8):
    F=(0,0,0)
    ext([rrect(s,s,r)],.34,(0,0,-.17),mat(top,.55,coat=0),.07,F)
    ext([rrect(s*.985,s*.985,r)],.36,(0,0,-.46),mat(side,.6,coat=0),.05,F)
    ext([rrect(s*.86,s*.86,r*.9)],.42,(0,0,-.80),mat(rock,.7,coat=0),.1,F)
    ext([rrect(s*.62,s*.62,r*.7)],.44,(0,0,-1.16),mat(rock,.7,coat=0),.12,F)
    ext([rrect(s*.32,s*.32,r*.38)],.44,(0,0,-1.52),mat(rock,.7,coat=0),.12,F)
def tree(x,y,s=1,c='#2FA866'):
    cyl(.05*s,.3*s,(x,y,.13*s),mat('#8A5A34',.7,coat=0)); 
    for z,r in((.36,.24),(.58,.19),(.77,.12)): lathe([(0,0),(r*s,0),(r*s*1.02,.03*s),(r*s*.5,.17*s),(.0,.28*s)],(x,y,z*s-.06*s),mat(c,.55,coat=0),24)
def bush(x,y,s=1,c='#37B871'): sph(.17*s,(x,y,.08*s),mat(c,.6,coat=0),(1,1,.8)); sph(.12*s,(x+.16*s,y-.05*s,.05*s),mat(c,.6,coat=0))
def render(out,scale=5.6,look=(0,0,.35),res=900,spp=72,el=30,az=-45,key=950,world=('#CFE4FF',.75),persp=False):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.max_bounces=6; S.cycles.use_adaptive_sampling=True; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=res
    S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
    S.render.threads_mode='FIXED'; S.render.threads=2
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin(world[0]); w.node_tree.nodes['Background'].inputs[1].default_value=world[1]
    L=Vector(look); e,a=math.radians(el),math.radians(az); d=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=scale; co=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(co); co.location=L+d*14; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.camera=co
    right=Vector((-math.sin(a),math.cos(a),0))
    def area(pos,size,en,col):
        l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=en; l.color=lin(col)[:3]; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=pos; o.rotation_euler=(L-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    area(L+d*3.2-right*5+Vector((0,0,5.2)),2.4,key,'#FFF3DE')
    area(L+d*4+right*6+Vector((0,0,1)),4,key*.22,'#BFD9FF')
    area(L-d*4.5+right*3+Vector((0,0,4)),3,key*.55,'#FFFFFF')
    S.render.filepath=out; bpy.ops.render.render(write_still=True)

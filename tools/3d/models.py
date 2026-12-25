"""3D rasmlar: orollar va buyumlar (Blender, Python moduli sifatida). Hammasi shu loyiha uchun chizilgan.

    pip install bpy pillow
    python models.py cup shield        # tez, sinov uchun (out/t_*.png)
    python models.py final cup shield  # yakuniy (out/F_*.png va webapp/src/assets/3d/*.webp)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
import registon as a1
OUT = os.path.join(HERE, "out"); WEB = os.path.join(HERE, "../../webapp/src/assets/3d")
def solid(o,t):
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t; s.offset=0
    for p in o.data.polygons: p.use_smooth=True
    return o
def palm(x,y,s=1,lean=.25):
    n=7; px=x
    for i in range(n): t=i/n; cyl(.075*s*(1-.35*t),.2*s,(x+lean*s*t*t,y,(.09+.16*i)*s),mat('#A8713C',.6,coat=0),.015,20,.06*s*(1-.35*t))
    cx,cz=x+lean*s,(.09+.16*n)*s
    for k in range(8):
        a=k*pi/4+.2; v=[];f=[]
        for j in range(7):
            u=j/6; r=.62*s*u; z=cz+(.26*u-.62*u*u)*s; w=.13*s*math.sin(pi*min(1,.15+u*.85))+.004
            c=(cx+r*math.cos(a),y+r*math.sin(a)); q=(-math.sin(a)*w,math.cos(a)*w)
            v+=[(c[0]-q[0],c[1]-q[1],z-.05*s*(1 if j else 0)),(c[0],c[1],z),(c[0]+q[0],c[1]+q[1],z-.05*s*(1 if j else 0))]
            if j:
                b=3*j; f+=[(b-3,b-2,b+1,b),(b-2,b-1,b+2,b+1)]
        solid(mesh(v,f,mat('#26B26B' if k%2 else '#1F9C5E',.5,coat=.1)),.02*s)
    for k in range(3): sph(.055*s,(cx+.07*s*math.cos(k*2.1),y+.07*s*math.sin(k*2.1),cz-.06*s),mat('#C8762E',.4),sub=3)
def ziggurat():
    island('#FFD98F','#F0B65C','#C07B3A')
    C=['#F7B955','#F2A640','#F7B955','#F2A640']
    for i,s in enumerate((2.05,1.55,1.08,.64)): box((s,s,.42),(.1,.25,.21+.4*i),mat(C[i],.5),.035); box((s+.05,s+.05,.07),(.1,.25,.40+.4*i),mat('#FFE3A6',.5),.02)
    for i in range(13): box((.42,.13,.13),(.1,-1.02+.082*i-.02,.06+.122*i),mat('#FFF0CC',.5),.012)
    box((.42,.42,.36),(.1,.25,1.78),mat('#1E63D6',.3,coat=.6),.03); ext([arch(.2,.28,.5)],.05,(.1,.03,1.6),mat('#0D2E73',.4),.004); 
    v=[(-.29,-.29,0),(.29,-.29,0),(.29,.29,0),(-.29,.29,0),(0,0,.36)]; mesh(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],GOLD(),(.1,.25,1.96),.02)
    ext([rrect(.95,.62,.2)],.05,(-.95,-1.18,.02),mat('#FFF0CC',.5),.015,(0,0,0)); ext([rrect(.8,.47,.16)],.05,(-.95,-1.18,.035),mat('#22A7F0',.08,coat=1),.01,(0,0,0))
    palm(-1.42,-1.0,.95,.2); palm(1.28,-1.22,1.05,-.22); palm(-1.3,.95,.8,.15); bush(-.42,-1.4,.7,'#37B871'); box((.16,.16,.7),(.85,-1.35,.35),mat('#F2A640',.5),.02); mesh([(-.09,-.09,0),(.09,-.09,0),(.09,.09,0),(-.09,.09,0),(0,0,.16)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],GOLD(),(.85,-1.35,.7))
def mat_args(col,rough,metal): return (col,rough,metal,.08,.8)
def tower(x,y,r,h,c,c2,cap=True):
    cyl(r*1.12,h,(x,y,h/2),mat(c,.55),.03,48,r*.92); cyl(r*1.08,.12,(x,y,h),mat(c2,.5),.025)
    for k in range(9): a=k*2*pi/9; box((r*.42,.09,.17),(x+r*.98*math.cos(a),y+r*.98*math.sin(a),h+.13),mat(c,.55),.02,(0,0,a+pi/2))
def flag(x,y,z,c='#E8344E'):
    cyl(.022,.62,(x,y,z+.31),mat('#8A5A34',.5),0,12); v=[];f=[]
    for j in range(9):
        u=j/8; yy=y+.05*math.sin(u*6); v+=[(x+.02+.46*u,yy,z+.60),(x+.02+.46*u,yy,z+.60-.28*(1-.0*u))]
        if j: b=2*j; f.append((b-2,b-1,b+1,b))
    solid(mesh(v,f,mat(c,.4)),.02)
def wall(a,b,h,c,c2):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); r=math.atan2(dy,dx); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    box((L,.26,h),(mx,my,h/2),mat(c,.55),.02,(0,0,r)); box((L,.32,.08),(mx,my,h-.02),mat(c2,.5),.015,(0,0,r)); n=int(L/.24)
    for k in range(n): t=(k+.5)/n; box((.13,.1,.16),(a[0]+dx*t,a[1]+dy*t,h+.09),mat(c,.55),.018,(0,0,r))
def fortress():
    c,c2='#F3A565','#FFD0A0'; island('#7BD389','#4FB56B','#A9683B')
    e=1.18
    wall((-e,-.85),(-.42,-.85),.78,c,c2); wall((.42,-.85),(e,-.85),.78,c,c2); wall((e,-.85),(e,1.1),.78,c,c2); wall((-e,-.85),(-e,1.1),.78,c,c2); wall((-e,1.1),(e,1.1),.78,c,c2)
    ext([rrect(.5,1.05,.02,2,0,.52),arch(.36,.72,.55)],.34,(0,-.88,0),mat(c2,.5),.02); ext([arch(.36,.72,.55)],.05,(0,-.86,0),mat('#7A3B22',.5),.004)
    for s in(-1,1): tower(s*.46,-.92,.25,1.22,c,c2); tower(s*e,-.85,.27,1.0,c,c2); tower(s*e,1.1,.27,1.0,c,c2)
    box((.95,.8,1.35),(0,.45,.67),mat('#FFC48A',.5),.03); box((1.03,.88,.1),(0,.45,1.36),mat(c2,.5),.02)
    for k in range(5): box((.12,.1,.16),(-.42+.21*k,.05,1.48),mat('#FFC48A',.5),.018)
    for x in(-.24,.24): ext([arch(.15,.32,.5)],.04,(x,.045,.82),mat('#7A3B22',.4),.004)
    cyl(.3,.55,(0,.5,1.66),mat('#FFC48A',.5),.02); lathe([(.37,0),(.33,.1),(.2,.34),(.08,.55),(.004,.72)],(0,.5,1.92),mat('#E8344E',.35,coat=.5),48)
    flag(0,.5,2.5); flag(-.46,-.92,1.3,'#E8344E'); flag(.46,-.92,1.3,'#E8344E')
    ext([rrect(.42,.75,.05)],.03,(0,-1.36,.02),mat('#FFE3B8',.6,coat=0),.01,(0,0,0)); tree(-1.4,-1.35,.85); tree(1.42,-1.32,.95); bush(-.75,-1.4,.9); bush(.85,-1.42,.7)
def ship():
    island('#2AA5FF','#1583E0','#0E5FB3')
    for (x,y,s) in((-1.1,-1.2,1),(1.05,1.15,1),(1.15,-1.05,.8),(-1.2,.9,.8),(.1,-1.42,.7)): ext([rrect(.5*s,.07*s,.034*s)],.03,(x,y,.02),mat('#BFE6FF',.3),.008,(0,0,.0))
    sec=[]; N=13; K=9
    for i in range(N):
        t=i/(N-1); x=-1.15+2.3*t; w=.46*math.sin(pi*min(1,.28+t*.62))**.7 if t<.98 else .03; w=.40*(1-((t-.38)/.64)**2 if t>.38 else 1-.35*((.38-t)/.38)**2); w=max(w,.025); top=.55+.42*(abs(t-.45)/.55)**2.2; kz=-.05+.32*max(0,(t-.72)/.28)**2
        for k in range(K): a=pi*k/(K-1); sec.append((x,-w*math.cos(a)*(1 if True else 0),top-(top-kz)*math.sin(a)**.75))
    f=[(i*K+k,(i+1)*K+k,(i+1)*K+k+1,i*K+k+1) for i in range(N-1) for k in range(K-1)]; f+=[tuple(range(K)),tuple((N-1)*K+k for k in range(K))[::-1]]
    solid(mesh(sec,f,mat('#B4632C',.45,coat=.3),(0,0,0)),.05)
    dk=[];
    for i in range(N): t=i/(N-1); x=-1.12+2.2*t; w=max(.40*(1-((t-.38)/.64)**2 if t>.38 else 1-.35*((.38-t)/.38)**2)-.03,.02); dk+=[(x,-w,.47),(x,w,.47)]
    mesh(dk,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N-1)],mat('#E9A862',.6))
    for z,c in((.40,'#FFC93A'),):
        for s in(-1,1):
            v=[];f=[]
            for i in range(N-1): t=i/(N-1); x=-1.15+2.3*t; w=max(.40*(1-((t-.38)/.64)**2 if t>.38 else 1-.35*((.38-t)/.38)**2),.025); v+=[(x,s*(w+.012),z),(x,s*(w+.012),z+.07)]
            solid(mesh(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N-2)],mat(c,.3,.3)),.03)
    box((.52,.62,.32),(-.88,0,.72),mat('#C9743A',.45),.03); box((.58,.68,.07),(-.88,0,.90),mat('#FFC93A',.3,.3),.02)
    for x,h,ss in((-.35,2.15,1.0),(.42,1.85,.82)):
        cyl(.045,h,(x,0,.45+h/2),mat('#8A4B22',.5),0,20,.03)
        for (z,wy,hh) in((.45+h*.40,.74*ss,.74*ss),(.45+h*.80,.52*ss,.48*ss)):
            v=[];f=[];n=9
            for a in range(n):
                for b in range(n):
                    u,q=a/(n-1),b/(n-1); wd=wy*(1-.14*q); v.append((x+.07+.26*ss*math.sin(pi*u)**.8*math.sin(pi*(.12+q*.80)),(u-.5)*2*wd,z+(q-.5)*hh))
                    if a and b: i=a*n+b; f.append((i-n-1,i-1,i,i-n))
            solid(mesh(v,f,mat('#FFF7E8',.55,coat=0)),.025); 
            bpy.ops.mesh.primitive_cylinder_add(radius=.03,depth=wy*1.95,location=(x+.05,0,z+hh/2+.02),rotation=(pi/2,0,0)); fin(bpy.context.object,mat('#8A4B22',.5))
        flag(x,0,.45+h-.25,'#E8344E')
    cyl(.035,.85,(1.32,0,1.0),mat('#8A4B22',.5),0,16,.02,(0,math.radians(58),0))
def rocket():
    island('#8FD6B5','#5BB98F','#6A6F8F'); ext([rrect(1.9,1.9,.35)],.1,(0,-.05,.05),mat('#D9DEEA',.5),.03,(0,0,0)); cyl(.62,.12,(0,-.05,.14),mat('#5B6382',.4),.03)
    for k in range(9): a=k*2*pi/9; sph(.24+.05*(k%3),(.5*math.cos(a),-.05+.5*math.sin(a),.24),mat('#FFFFFF',.8,coat=0),sub=3)
    lathe([(.26,0),(.36,.2),(.40,.55),(.40,1.0),(.34,1.4),(.0,1.4)],(0,-.05,.55),mat('#FFFFFF',.25,coat=.7),64); lathe([(.342,0),(.28,.2),(.17,.40),(.05,.55),(.004,.58)],(0,-.05,1.94),mat('#F0433A',.25,coat=.8),64)
    cyl(.41,.1,(0,-.05,.98),mat('#F0433A',.3,coat=.6),.02,64); cyl(.22,.18,(0,-.05,.5),mat('#4A5270',.3,.6),.02,40,.28); lathe([(.005,0),(.1,.12),(.17,.3),(.17,.42)],(0,-.05,.12),mat('#FFB020',.4,emit=3),32)
    cyl(.15,.1,(0,-.44,1.5),mat('#4A5270',.3,.6),.02,40,None,(pi/2,0,0)); cyl(.11,.12,(0,-.45,1.5),mat('#35B6FF',.08,emit=.4,coat=1),.02,40,None,(pi/2,0,0))
    for k in range(4): a=k*pi/2+pi/4; ext([[(.3,.05),(.72,-.22),(.72,.12),(.36,.62)]],.09,(0,-.05,.55),mat('#F0433A',.3,coat=.6),.025,(pi/2,0,a))
    for x,y,h,c in((-1.25,.95,1.5,'#4F7BFF'),(-.75,1.3,1.0,'#8FA8FF'),(1.25,1.05,1.75,'#4F7BFF'),(1.32,.35,.95,'#8FA8FF')):
        box((.46,.46,h),(x,y,h/2),mat(c,.35,coat=.4),.03)
        for zz in range(int(h/.24)):
            for xx in(-.11,.11): box((.1,.03,.11),(x+xx,y-.235,.2+zz*.23),mat('#FFE9A8',.3,emit=.6),.005); box((.03,.1,.11),(x+.235,y+xx,.2+zz*.23),mat('#FFE9A8',.3,emit=.6),.005)
    tree(-1.35,-1.25,.85); tree(1.38,-1.22,.8); bush(-.9,-1.4,.8)
# ---- buyumlar
def chest(op=False):
    w='#C2662B'; d='#8F4418'; g=GOLD()
    box((2.0,1.3,.95),(0,0,.475),mat(w,.45,coat=.4),.09)
    for z in(.32,.62): box((2.02,1.32,.03),(0,0,z),mat(d,.5),.008)
    for x in(-.78,.78): box((.26,1.4,1.0),(x,0,.49),g,.05)
    box((2.1,1.4,.13),(0,0,.06),g,.04)
    n=20; half=[(.65*math.cos(pi*i/n),.62*math.sin(pi*i/n)) for i in range(n+1)]; big=[(.71*math.cos(pi*i/n),.69*math.sin(pi*i/n)) for i in range(n+1)]
    par=bpy.data.objects.new('lid',None); bpy.context.collection.objects.link(par); par.location=(0,.65,.97)
    L=[]
    def half_ext(p,dep,x,m,b): o=ext([p],dep,(x,-.65,0),m,b,(pi/2,0,pi/2)); o.parent=par; L.append(o)
    half_ext(half,2.0,0,mat(w,.45,coat=.4),.05); half_ext(big,.26,-.78,g,.04); half_ext(big,.26,.78,g,.04)
    o=box((2.1,1.42,.13),(0,-.65,.05),g,.04); o.parent=par
    lk=box((.42,.14,.46),(0,-1.36,-.02),g,.05); lk.parent=par; k=box((.1,.05,.2),(0,-1.44,-.04),mat('#7A3B0E',.5),.02); k.parent=par
    if op:
        par.rotation_euler=(-math.radians(72),0,0); 
        box((1.7,1.02,.05),(0,0,.86),mat('#FFD34D',.4,emit=2.5),.01); random.seed(4)
        for i in range(34): x,y=random.uniform(-.72,.72),random.uniform(-.44,.44); cyl(.17,.045,(x,y,.98+.28*(1-abs(x)/.9)*random.random()+.05),g,.012,32,None,(random.uniform(-.7,.7),random.uniform(-.7,.7),0))
        for (x,y,c,s) in((-.42,-.2,'#19C2FF',.34),(.38,-.12,'#FF4D7D',.32),(.0,.12,'#2FE08C',.36)): gem1(x,y,1.32,s,c)
def gem1(x,y,z,s,c):
    n=8; v=[(0,0,-1.0)]+[(math.cos(2*pi*i/n),math.sin(2*pi*i/n),0) for i in range(n)]+[(.62*math.cos(2*pi*(i+.5)/n),.62*math.sin(2*pi*(i+.5)/n),.42) for i in range(n)]; f=[]
    for i in range(n): j=(i+1)%n; f+=[(0,1+j,1+i),(1+i,1+j,1+n+i),(1+j,1+n+j,1+n+i)]
    f.append(tuple(1+n+i for i in range(n))); o=mesh([(a*s,b*s,q*s) for a,b,q in v],f,mat(c,.08,emit=.03,coat=1),(x,y,z),.02*s*2,False,2); o.rotation_euler=(.25,.18,.3); return o
def gem(c='#0AA0FF'): gem1(0,0,.6,1.15,c)
def flame():
    def tear(R,H,c,e,off,tw):
        prof=[(.02,0),(.55,.08),(.86,.3),(1,.6),(.96,.95),(.78,1.35),(.52,1.75),(.27,2.1),(.02,2.45)]; n=64; v=[];f=[]
        P=[]; 
        for i in range(41):
            t=i/40*(len(prof)-1); a=int(min(t,len(prof)-2)); u=t-a; P.append((prof[a][0]*(1-u)+prof[a+1][0]*u,prof[a][1]*(1-u)+prof[a+1][1]*u))
        for r,z in P:
            q=z/2.45
            for i in range(n):
                a=2*pi*i/n; rr=r*R*(1+.16*math.sin(3*a+q*4.5*tw)*min(1,q*1.6)); v.append((rr*math.cos(a)+off[0]+.2*R*math.sin(q*3.4)*q,rr*math.sin(a)*.8+off[1],z*H/2.45+off[2]))
        for j in range(40):
            for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        o=mesh(v,f,mat(c,.3,emit=e,coat=.6),(0,0,0),0,True); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
    tear(.60,1.75,'#FF5A1F',.3,(-.62,.12,.02),1); tear(.52,1.35,'#FF5A1F',.3,(.68,.1,.03),-1); tear(1.0,2.55,'#FF5A1F',.3,(0,0,0),1); tear(.62,1.55,'#FFB01F',.7,(-.05,-.48,.06),-1); tear(.33,.85,'#FFF0A8',1.0,(-.04,-.86,.1),1)
CUPS={0:mat_args('#D9803F',.3,.45),1:mat_args('#DCE6F5',.2,.5),2:None,3:mat_args('#FF3F74',.18,.15)}
def cup(tier=2):
    a=CUPS[tier]; g=mat(*a) if a else GOLD(); lathe([(.005,.55),(.35,.58),(.7,.85),(.92,1.3),(1.0,1.9),(1.06,1.96),(1.0,2.02),(.9,1.98),(.86,1.5),(.005,1.3)],(0,0,0),g,96); lathe([(.5,.12),(.42,.2),(.16,.32),(.12,.5),(.2,.6)],(0,0,0),g,64); cyl(.62,.3,(0,0,0),mat('#3A2B66',.3,coat=.6),.05); cyl(.72,.16,(0,0,-.2),mat('#2B1F4F',.3,coat=.6),.04)
    for s in(-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.38,minor_radius=.09,location=(s*1.02,0,1.42),rotation=(pi/2,0,0),major_segments=48,minor_segments=20); fin(bpy.context.object,g)
    ext([star(.42,.5)],.16,(0,-1.0,1.42),mat('#FFFFFF',.25,coat=.6),.05,(pi/2-.12,0,0))
def glass():
    g=GOLD()
    for z in(0,2.6): cyl(.95,.2,(0,0,z),g,.07,64); cyl(.78,.14,(0,0,z+(.15 if z==0 else -.15)),mat('#1E63D6',.3,coat=.6),.04,64)
    for k in range(4): a=k*pi/2+pi/4; cyl(.065,2.4,(.78*math.cos(a),.78*math.sin(a),1.3),g,0,20); sph(.11,(.78*math.cos(a),.78*math.sin(a),1.3),g,sub=3)
    P=[(.60,.22),(.62,.5),(.52,.85),(.28,1.13),(.08,1.3),(.28,1.47),(.52,1.75),(.62,2.1),(.60,2.38)]; lathe(P,(0,0,0),mat('#DDF3FF',.03,trans=.95,coat=1),64)
    lathe([(.54,.24),(.56,.42),(.3,.68),(.02,.86)],(0,0,0),mat('#FF9F1C',.7,emit=.15,coat=0),48); lathe([(.03,1.36),(.25,1.52),(.45,1.76),(.5,1.86),(.02,1.80)],(0,0,0),mat('#FF9F1C',.7,emit=.15,coat=0),48); cyl(.022,.7,(0,0,1.05),mat('#FF9F1C',.7,emit=.15),0,12)
def book():
    c=mat('#E8344E',.4,coat=.4); box((1.7,.12,2.2),(0,-.34,1.1),c,.05); box((1.7,.12,2.2),(0,.34,1.1),c,.05); box((.14,.8,2.2),(-.85,0,1.1),mat('#C2203A',.4,coat=.4),.06); box((1.55,.6,2.05),(.02,0,1.1),mat('#FFF3DA',.7,coat=0),.02)
    ext([rrect(1.36,1.86,.1),rrect(1.24,1.74,.08)],.04,(.04,-.405,1.1),GOLD(),.012); ext([star(.42,.76,8,0)],.07,(.04,-.42,1.1),GOLD(),.02); ext([star(.2,.76,8,0)],.07,(.04,-.46,1.1),mat('#FFFFFF',.3),.02); box((.16,.05,.6),(.45,0,-.12),mat('#19B5FF',.4),.01)
def swords():
    def sh(k): return [(0,1.25*k),(.95*k,.95*k),(.95*k,.1*k),(.72*k,-.62*k),(0,-1.2*k),(-.72*k,-.62*k),(-.95*k,.1*k),(-.95*k,.95*k)]
    for s in(-1,1):
        a=s*.72; R=lambda pts:[(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) for x,y in pts]
        ext([R([(-.12,-1.0),(.12,-1.0),(.12,1.55),(0,1.85),(-.12,1.55)])],.1,(0,.28+.12*s,1.2),mat('#E6EDF7',.18,.6,coat=.5),.03); ext([R(rrect(.72,.16,.07,4,0,-1.05))],.2,(0,.28+.12*s,1.2),GOLD(),.05); ext([R(rrect(.15,.5,.06,4,0,-1.38))],.15,(0,.28+.12*s,1.2),mat('#7A3B22',.5),.04); ext([R(rrect(.26,.26,.12,6,0,-1.68))],.2,(0,.28+.12*s,1.2),GOLD(),.06)
    ext([sh(1)],.26,(0,-.05,1.25),GOLD(),.09); ext([sh(.82)],.2,(0,-.17,1.25),mat('#2F6BFF',.28,coat=.8),.06); ext([star(.44,.5)],.14,(0,-.32,1.28),mat('#FFFFFF',.3,coat=.5),.045)
def bolt(): ext([[(.25,1.4),(-.75,-.1),(-.12,-.1),(-.35,-1.4),(.78,.3),(.12,.3),(.62,1.4)]],.5,(0,0,1.4),mat('#FFC21A',.28,emit=.12,coat=.8),.14)
def lock(): 
    box((1.5,.7,1.2),(0,0,.6),mat('#8C96AE',.35,.3,coat=.4),.16); bpy.ops.mesh.primitive_torus_add(major_radius=.46,minor_radius=.13,location=(0,0,1.35),rotation=(pi/2,0,0),major_segments=48,minor_segments=20); fin(bpy.context.object,mat('#C4CCDC',.25,.6)); cyl(.16,.1,(0,-.36,.68),mat('#3B4358',.4),.02,32,None,(pi/2,0,0)); box((.12,.1,.34),(0,-.36,.5),mat('#3B4358',.4),.02)
def shield():
    pts=lambda k:[(0,1.25*k),(.5*k,1.02*k),(1.0*k,.95*k),(1.0*k,.1*k),(.76*k,-.62*k),(0,-1.25*k),(-.76*k,-.62*k),(-1.0*k,.1*k),(-1.0*k,.95*k),(-.5*k,1.02*k)]
    ext([pts(1)],.34,(0,0,1.25),GOLD(),.1); ext([pts(.8)],.2,(0,-.16,1.25),mat('#17B26A',.28,coat=.8),.06)
    ext([[(-.42,.02),(-.24,.2),(-.08,.04),(.3,.42),(.48,.24),(-.08,-.32)]],.16,(0,-.32,1.22),mat('#FFFFFF',.3,coat=.5),.045)
def gift():
    c=mat('#FF5C8A',.35,coat=.6); g=GOLD()
    box((1.7,1.7,1.15),(0,0,.58),c,.08); box((1.86,1.86,.4),(0,0,1.28),mat('#FF7FA3',.35,coat=.6),.08)
    box((.34,1.74,1.2),(0,0,.58),g,.03); box((1.74,.34,1.2),(0,0,.58),g,.03); box((.36,1.9,.43),(0,0,1.28),g,.03); box((1.9,.36,.43),(0,0,1.28),g,.03)
    for s in(-1,1):
        bpy.ops.mesh.primitive_torus_add(major_radius=.3,minor_radius=.11,location=(s*.3,0,1.72),rotation=(pi/2,0,0),major_segments=48,minor_segments=20); o=bpy.context.object; o.rotation_euler=(pi/2,s*.45,0); o.scale=(1.15,.8,1.4); fin(o,g)
    sph(.17,(0,0,1.6),g,sub=4)
def cards():
    for k,(a,c) in enumerate(((.34,'#8B78FF'),(0.02,'#38B6FF'),(-.3,'#FFFFFF'))):
        R=lambda pts:[(x*math.cos(a)-(y+1)*math.sin(a),x*math.sin(a)+(y+1)*math.cos(a)-1) for x,y in pts]
        ext([R(rrect(1.3,1.8,.18))],.1,(0,.25-.2*k,1.1),mat(c,.35,coat=.5),.035)
        if k==2: ext([R([(x,y+.08) for x,y in star(.42,.5)])],.08,(0,.25-.2*k-.08,1.1),GOLD(),.03); ext([R(rrect(.72,.12,.05,6,0,-.58))],.06,(0,.25-.2*k-.07,1.1),mat('#C9D6EA',.4),.012)
def target():
    for r,c,y in((1.15,'#E8344E',0),(.86,'#FFFFFF',-.06),(.58,'#E8344E',-.12),(.28,'#FFFFFF',-.18)): cyl(r,.24,(0,y,1.2),mat(c,.35,coat=.6),.05,72,None,(pi/2,0,0))
    a=Vector((.05,-.3,1.22)); d=Vector((.62,-.55,.55)).normalized(); L=1.55; m=a+d*L/2; q=d.to_track_quat('Z','Y').to_euler()
    cyl(.06,L,tuple(m),mat('#FFC02E',.3,.3,coat=.6),.01,20,None,tuple(q))
    for k in range(3):
        o=box((.03,.34,.42),tuple(a+d*(L-.12)),mat('#2F6BFF',.35,coat=.5),.01); o.rotation_euler=q; o.rotation_euler.rotate_axis('Z',k*pi/3)
def cloud():
    m=mat('#FFFFFF',.9,coat=0)
    for x,z,r in((-1.05,0,.48),(-.5,.28,.66),(.22,.42,.78),(.88,.1,.56),(1.3,-.08,.36),(-.1,-.08,.6),(.5,-.1,.55),(-.6,-.12,.5)): sph(r,(x,0,z),m,(1,.8,.92),5)
I=dict(registon=a1.registon,ziggurat=ziggurat,fortress=fortress,ship=ship,rocket=rocket)
Q=dict(chest=(chest,3.5,(0,0,.75)),chest_open=(lambda:chest(True),4.1,(0,.15,1.15)),gem=(gem,3.0,(0,0,.45)),flame=(flame,3.35,(0,0,1.25)),
       cup=(cup,3.3,(0,0,.92)),cup_0=(lambda:cup(0),3.3,(0,0,.92)),cup_1=(lambda:cup(1),3.3,(0,0,.92)),cup_3=(lambda:cup(3),3.3,(0,0,.92)),
       glass=(glass,3.5,(0,0,1.3)),book=(book,3.25,(0,0,1.0)),swords=(swords,4.4,(0,0,1.15)),bolt=(bolt,3.9,(0,0,1.4)),lock=(lock,2.8,(0,0,.85)),
       shield=(shield,3.3,(0,0,1.2)),gift=(gift,3.6,(0,0,1.0)),cards=(cards,3.6,(0,0,1.15)),target=(target,3.6,(.1,0,1.2)))
def web(n, src):
    """PNG -> WebP: buyumning chetidagi bo'sh joy kesiladi."""
    from PIL import Image
    im=Image.open(src).convert('RGBA')
    if n not in I: im=im.crop(im.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox())
    im.thumbnail((760,760) if n in I else (420,420),Image.LANCZOS); im.save(os.path.join(WEB,n+'.webp'),quality=86,method=6)
if __name__=='__main__':
    q=sys.argv[1]=='final'; os.makedirs(OUT,exist_ok=True)
    for n in [a for a in sys.argv[1:] if a!='final']:
        reset(); p=os.path.join(OUT,('F_' if q else 't_')+n+'.png')
        if n in I: I[n](); render(p,5.75,(0,0,.62),960 if q else 420,64 if q else 24,29,-52,680,('#CFE4FF',.62))
        elif n=='cloud': cloud(); render(p,3.7,(0.1,0,.2),420,48,8,-90,330,('#DCEBFF',.8))
        else: f,s,l=Q[n]; f(); render(p,s,l,480 if q else 420,64 if q else 24,16,-70,520,('#DCE8FF',.62))
        if q: web(n,p)
        print('OK',n)

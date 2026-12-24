import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
body=bpy.data.objects["SenhorRoxo"]
col=body.users_collection[0]
for o in [o for o in bpy.data.objects if o.name.startswith("SRP_") or o.name.startswith("SRPL_")]: bpy.data.objects.remove(o, do_unlink=True)
MAT={m.name.replace("SenhorRoxo_",""):m for m in body.data.materials}
def mat(n,hexc):
    m=bpy.data.materials.get("SenhorRoxo_"+n)
    if m is None:
        m=bpy.data.materials.new("SenhorRoxo_"+n); c=[int(hexc[i:i+2],16)/255 for i in (0,2,4)]
        m.diffuse_color=(*[v**2.2 for v in c],1)
    return m
mat("Olho","FFFFFF"); mat("Pupila","1A1A1A"); mat("Lente","7FB8D6"); mat("Latao","C9962E")
_m=bpy.data.meshes['SR_orig']; bvh=BVHTree.FromPolygons([v.co.copy() for v in _m.vertices],[tuple(pp.vertices) for pp in _m.polygons])
def surf(x,z,y0=-3.0):
    h=bvh.ray_cast(Vector((x,y0,z)),Vector((0,1,0)))
    return h[0]
def newobj(name,bm,matname):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat(matname,"C9962E")); 
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    for p in me.polygons: p.use_smooth=False
    return o
def frustum(bm,a,b,ra,rb,seg=12,caps=True):
    a=Vector(a); b=Vector(b); d=(b-a); L=d.length
    r=bmesh.ops.create_cone(bm,cap_ends=caps,cap_tris=False,segments=seg,radius1=ra,radius2=rb,depth=L)
    q=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm,matrix=Matrix.Translation((a+b)/2)@q,verts=r["verts"])
def ellipsoid(bm,c,rx,ry,rz,seg=12,rings=8):
    r=bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=rings,radius=1.0)
    M=Matrix.Translation(c)@Matrix.Diagonal((rx,ry,rz,1))
    bmesh.ops.transform(bm,matrix=M,verts=r["verts"])
def torus(bm,c,R,r,seg=20,tseg=8):
    verts=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for j in range(tseg):
            b=2*math.pi*j/tseg
            rr=R+r*math.cos(b)
            verts.append(bm.verts.new((c[0]+rr*math.cos(a), c[1]+r*math.sin(b), c[2]+rr*math.sin(a))))
    for i in range(seg):
        for j in range(tseg):
            v=lambda ii,jj: verts[(ii%seg)*tseg+(jj%tseg)]
            bm.faces.new((v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)))
# ------------------ LUNETA (atravessa o punho esquerdo, aponta para baixo/frente)
G=Vector((-1.62,-0.05,1.85)); d=Vector((0.42,-0.42,-0.80)).normalized()
def P(t): return G+d*t
bm=bmesh.new()
frustum(bm,P(0.05),P(0.42),0.19,0.19,seg=14)       # trecho A (dentro do punho)
frustum(bm,P(0.40),P(0.48),0.26,0.26,seg=14)        # anel
frustum(bm,P(0.48),P(0.80),0.235,0.235,seg=14)      # trecho B
frustum(bm,P(0.78),P(0.85),0.28,0.28,seg=14)        # anel
frustum(bm,P(0.85),P(1.12),0.26,0.33,seg=14)        # boca (campana)
newobj("SRP_Luneta",bm,"Latao")
bm=bmesh.new(); frustum(bm,P(1.115),P(1.14),0.25,0.25,seg=14); newobj("SRP_LunetaLente",bm,"Lente")
# ------------------ BOTOES (3, no colete)
bm=bmesh.new()
for zb in (3.33,2.87,2.34):
    h=surf(0.0,zb)
    yb=h.y if h else -0.9
    frustum(bm,(0,yb-0.075,zb),(0,yb+0.02,zb),0.175,0.19,seg=14) if False else None
    r=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=14,radius1=0.19,radius2=0.15,depth=0.10)
    q=Vector((0,0,1)).rotation_difference(Vector((0,1,0))).to_matrix().to_4x4()   # topo do cone vira +y; precisamos topo virado para -y
    q=Vector((0,0,1)).rotation_difference(Vector((0,-1,0))).to_matrix().to_4x4()
    bmesh.ops.transform(bm,matrix=Matrix.Translation((0,yb-0.03,zb))@q,verts=r["verts"])
    print("botao z",zb,"y",round(yb,3))
newobj("SRP_Botoes",bm,"Latao")
# ------------------ OLHOS e PUPILAS
bmo=bmesh.new(); bmp=bmesh.new()
for sx in (-1,1):
    cx=0.29*sx; h=surf(cx,5.235); yb=h.y if h else -0.65
    print("olho sx",sx,"y",round(yb,3))
    ellipsoid(bmo,(cx,yb+0.005,5.225),0.080,0.045,0.042,seg=8,rings=5)
    ellipsoid(bmp,(cx+0.004*sx,yb-0.030,5.225),0.034,0.022,0.034,seg=6,rings=4)
newobj("SRP_Olhos",bmo,"Olho"); newobj("SRP_Pupilas",bmp,"Pupila")
# ------------------ AROS DOS OCULOS (toros de latao)
bm=bmesh.new()
for sx in (-1,1):
    cx=0.288*sx; h=surf(cx,5.235); yb=(h.y if h else -0.65)-0.10
    torus(bm,(cx,yb,5.235),0.133,0.027,seg=18,tseg=6)
newobj("SRP_Aros",bm,"Latao")
# ------------------ SOBRANCELHAS (brancas, em arco, feitas de elipsoides)
bm=bmesh.new()
ctrl=[(0.58,5.43),(0.52,5.50),(0.40,5.57),(0.28,5.58),(0.17,5.54),(0.11,5.49)]
import numpy as _np
def curva(ts):
    xs=_np.interp(ts,_np.linspace(0,1,len(ctrl)),[c[0] for c in ctrl]); zs=_np.interp(ts,_np.linspace(0,1,len(ctrl)),[c[1] for c in ctrl]); return xs,zs
for sx in (-1,1):
    ts=_np.linspace(0,1,7); xs,zs=curva(ts)
    for k,(ax_,zz) in enumerate(zip(xs,zs)):
        h=surf(ax_*sx,zz); yb=(h.y if h else -0.7)-0.02
        w=0.040+0.025*_np.sin(_np.pi*(0.15+0.7*k/6))
        ellipsoid(bm,(ax_*sx,yb,zz),0.13,w,w*1.05,seg=8,rings=4)
newobj("SRP_Sobrancelhas",bm,"Branco")
# ------------------ CAMISA (V creme sob a barba)
mat("Camisa","F1E6CF")
bm=bmesh.new()
rows=[]; ztop,zbot=4.04,3.55; NR=6; NC=5
for k in range(NR+1):
    zz=ztop-(ztop-zbot)*k/NR; w=0.36*(zz-zbot)/(ztop-zbot)+0.015
    row=[]
    for c in range(NC):
        xx=-w+2*w*c/(NC-1)
        h=surf(xx,zz); yb=(h.y if h else -1.0)-0.012
        row.append(bm.verts.new((xx,yb,zz)))
    rows.append(row)
for k in range(NR):
    for c in range(NC-1):
        try: bm.faces.new((rows[k][c],rows[k][c+1],rows[k+1][c+1],rows[k+1][c]))
        except ValueError: pass
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
#newobj("SRP_Camisa",bm,"Camisa")
print("pecas:",[o.name for o in bpy.data.objects if o.name.startswith("SRP_")])

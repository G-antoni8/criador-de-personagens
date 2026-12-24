import bpy, bmesh, numpy as np
from mathutils.kdtree import KDTree
ob = TARGET_OB; me = ob.data
IDX = {m.name.replace("SenhorRoxo_",""):i for i,m in enumerate(me.materials)}
nF=len(me.polygons)
C=np.empty(nF*3); me.polygons.foreach_get("center",C); C=C.reshape(-1,3)
N=np.empty(nF*3); me.polygons.foreach_get("normal",N); N=N.reshape(-1,3)
x,y,z=C[:,0],C[:,1],C[:,2]; ax=np.abs(x)
idx=np.full(nF,IDX["Casaco"])
# ---------- componentes na faixa das pernas
band=(z>0.6)&(z<1.97)
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
comp=-np.ones(nF,int); c=0
for s in np.nonzero(band)[0]:
    if comp[s]>=0: continue
    st=[s]; comp[s]=c
    while st:
        f=bm.faces[st.pop()]
        for e in f.edges:
            for g in e.link_faces:
                if band[g.index] and comp[g.index]<0: comp[g.index]=c; st.append(g.index)
    c+=1
bm.free()
sizes=np.bincount(comp[comp>=0]); print("componentes na faixa:",c, sizes[:10])
perna=np.zeros(nF,bool)
for k in range(c):
    m=comp==k
    xs=ax[m]
    # perna = componente estreito (|x|<1.0) e que alcanca baixo (z~0.6)
    if xs.max()<1.0 and z[m].min()<0.7: perna|=m
print("pernas faces", perna.sum())
idx[perna]=IDX["Calca"]
idx[z<0.6]=IDX["Bota"]
# maos
mao=(ax>1.35)&(z<2.25)&(z>0.9)
idx[mao]=IDX["Pele"]
# luneta
E=np.array([-1.10,-0.55,0.90]); F=np.array([-1.50,-0.36,1.56])
d=F-E; L=np.linalg.norm(d); d/=L
t=(C-E)@d; Q=E+np.outer(np.clip(t,-0.2,L),d)
rad=C-Q; dist=np.linalg.norm(rad,axis=1); rn=rad/np.maximum(dist[:,None],1e-6)
tubo=(dist<0.30)&(t>-0.2)&(t<L-0.02)&(x<-0.98)&(((N*rn).sum(1)>0.25)|(t<0.05))
idx[tubo]=IDX["Latao"]
# ---------- cabeca (regras analiticas; as bordas coincidem com os planos de corte)
zone=(y<-0.10)
vline=(z>3.95+0.555*ax)
beard_mid=zone&vline&(ax<1.05)&(z<4.75)&(z>=3.9)
top=np.where(ax>0.78,4.75,np.minimum(4.885-0.0875*ax,4.975-0.314*ax))
beard_up=zone&(z>=4.75)&(z<top)
under=zone&(N[:,2]<-0.05)&(ax<0.6)&(z>3.9)&(z<4.75)
nariz=(ax<0.2)&(z>4.9)&(N[:,2]>-0.3)
queixo=(y<-0.25)&(N[:,2]<-0.12)&(ax<0.6)&(z>3.7)&(z<4.3)
barba=(beard_mid|beard_up|under|queixo)&~nariz
idx[z>=4.75]=IDX["Pele"]
ridge=(z+0.386*y<5.736)
cab_t=(y>=0.30)&ridge&(z>=4.75)
idx[barba|cab_t]=IDX["Branco"]
orelha=(ax>0.78)&(ax<1.15)&(y>-0.10)&(y<0.30)&(z>=4.85)&(z<5.42)
idx[orelha]=IDX["Pele"]
me.polygons.foreach_set("material_index",idx); me.update()
idx[idx==IDX["Latao"]]=IDX["Casaco"]
me.polygons.foreach_set("material_index",idx); me.update()
print("final",np.bincount(idx,minlength=len(IDX)))

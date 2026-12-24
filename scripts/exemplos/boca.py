# Refaz SO a boca: labios em volta, dentes no meio (sem sobrepor), laterais fechadas.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["Artesa_Low"]; me = o.data
nome = lambda i: me.materials[i].name.split(".")[0][7:]
slot = lambda s: next(i for i in range(len(me.materials)) if nome(i) == s)
bm = bmesh.new(); bm.from_mesh(me)
velho = [f for f in bm.faces if nome(f.material_index) in ("Boca", "Dentes")]
bmesh.ops.delete(bm, geom=list({v for f in velho for v in f.verts}), context="VERTS")
bm.verts.index_update()
pele = [f for f in bm.faces if nome(f.material_index) in ("Pele", "Sardas")]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in pele])


def surf(x, z):
    h = bvh.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
    return h[0].y if h[0] else bvh.find_nearest(Vector((x, -0.8, z)))[0].y


W, Z = 0.155, 4.362
ch = lambda x: max(0.0, 1 - (x / W) ** 2)
topo_fora = lambda x: Z + 0.010 * ch(x) ** 0.6 - 0.003 * math.exp(-(x / 0.025) ** 2)
topo_dentro = lambda x: Z - 0.012 * ch(x)
baixo_dentro = lambda x: Z - 0.050 * ch(x)
baixo_fora = lambda x: Z - 0.086 * ch(x) ** 0.85


def tira(mat, x0, x1, baixo, topo, off, N=16, linhas=3):
    cols = []
    for i in range(N + 1):
        x = x0 + (x1 - x0) * i / N
        a, b = baixo(x), topo(x)
        b = max(b, a + 0.002)
        col = []
        for j in range(linhas + 1):
            z = a + (b - a) * j / linhas
            volume = 0.006 * math.sin(math.pi * j / linhas) * ch(x) if mat == "Boca" else 0.0
            col.append(bm.verts.new((x, surf(x, z) - off - volume, z)))
        cols.append(col)
    k = slot(mat)

    def face(q):
        f = bm.faces.new(q); f.material_index = k; f.smooth = False
        return f

    for i in range(N):
        for j in range(linhas):
            f = face((cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
    borda = [c[0] for c in cols] + cols[-1][1:] + [c[-1] for c in cols[::-1]][1:] + cols[0][::-1][1:-1]
    fundo = [bm.verts.new((v.co.x, surf(v.co.x, v.co.z) + 0.012, v.co.z)) for v in borda]
    for i in range(len(borda)):
        j = (i + 1) % len(borda)
        face((borda[j], borda[i], fundo[i], fundo[j]))


D_ = 0.74 * W  # largura dos dentes
tira("Boca", -W, W, topo_dentro, topo_fora, 0.015)          # labio de cima
tira("Boca", -W, W, baixo_fora, baixo_dentro, 0.015)        # labio de baixo
tira("Dentes", -D_, D_, baixo_dentro, topo_dentro, 0.009, 12, 2)
for s in (-1, 1):                                           # cantinhos
    tira("Boca", min(s * D_, s * W), max(s * D_, s * W), baixo_dentro, topo_dentro, 0.009, 4, 2)
bm.to_mesh(me); bm.free(); me.update()

D = r"CAMINHO\modelos\artesa"
sc = bpy.context.scene
cam = bpy.data.objects.new("MedCam", bpy.data.cameras.new("MedCam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 800
for nm, d, s_ in (("frente", (0, -1, 0), 0.55), ("tres", (-0.6, -0.8, 0), 0.55), ("lado", (-1, -0.05, 0), 0.55),
                  ("baixo", (-0.2, -0.8, -0.55), 0.55), ("cima", (0.2, -0.8, 0.55), 0.55), ("rosto", (0, -1, 0), 1.3)):
    d = Vector(d).normalized(); cam.data.ortho_scale = s_
    c = Vector((0, -0.78, 4.33 if nm != "rosto" else 4.52)); cam.location = c + d * 12
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = D + "\\renders\\boca_" + nm + ".png"; bpy.ops.render.render(write_still=True)
sc.camera = None; bpy.data.objects.remove(cam); bpy.data.orphans_purge(do_recursive=True)

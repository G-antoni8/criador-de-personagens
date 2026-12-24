# Refaz SO os olhos (arredondados, com palpebras). Nao toca no resto do modelo.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["Artesa_Low"]; me = o.data
ALTURA = globals().get("ALTURA", 0.045)  # quanto a bolinha sai do rosto
nome = lambda i: me.materials[i].name.split(".")[0][7:]
slot = lambda s: next(i for i in range(len(me.materials)) if nome(i) == s)
OLHO = {"OlhoBranco", "OlhoIris", "OlhoPupila", "OlhoBrilho", "Palpebra", "OlhoCilio"}
bm = bmesh.new(); bm.from_mesh(me)
velho = [f for f in bm.faces if nome(f.material_index) in OLHO and 4.4 < f.calc_center_median().z < 4.85]
bmesh.ops.delete(bm, geom=list({v for f in velho for v in f.verts}), context="VERTS")
bm.verts.index_update()
pele = [f for f in bm.faces if nome(f.material_index) in ("Pele", "Sardas")]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in pele])


def surf(x, z):
    h = bvh.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
    return h[0].y if h[0] else bvh.find_nearest(Vector((x, -0.8, z)))[0].y


def lin(a, b, N):
    return [a + (b - a) * i / N for i in range(N + 1)]


A = 0.125
for s in (-1, 1):
    cx, cz = s * 0.21, 4.63
    # base lisa: superficie curva ajustada a pele em volta do olho (sem os calombos das facetas)
    P = [(x - cx, z - cz, surf(x, z)) for x in lin(cx - 0.13, cx + 0.13, 8) for z in lin(cz - 0.08, cz + 0.11, 6)]
    M = np.array([[1, x, z, x * x, z * z] for x, z, _ in P]); coef = np.linalg.lstsq(M, np.array([p[2] for p in P]), rcond=None)[0]

    def frente(x, z, off):
        dx, dz = x - cx, z - cz
        base = float(np.dot(coef, [1, dx, dz, dx * dx, dz * dz]))
        bola = ALTURA * math.sqrt(max(0.0, 1 - (dx / 0.14) ** 2 - (dz / 0.105) ** 2))
        return min(base, surf(x, z)) - bola - off

    def tira(mat, xs, baixo, topo, off, linhas=7):
        cols = []
        for x in xs:
            a, b = baixo(x), topo(x)
            b = max(b, a + 0.001)
            cols.append([bm.verts.new((x, frente(x, z, off), z)) for z in lin(a, b, linhas)])
        k = slot(mat)

        def face(q, liso):
            f = bm.faces.new(q); f.material_index = k; f.smooth = liso
            return f

        for i in range(len(cols) - 1):
            for j in range(linhas):
                f = face((cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]), True)
                f.normal_update()
                if f.normal.y > 0:
                    f.normal_flip()
        # laterais ate dentro da pele
        borda = [c[0] for c in cols] + cols[-1][1:] + [c[-1] for c in cols[::-1]][1:] + cols[0][::-1][1:-1]
        fundo = [bm.verts.new((v.co.x, surf(v.co.x, v.co.z) + 0.012, v.co.z)) for v in borda]
        n = len(borda)
        for i in range(n):
            j = (i + 1) % n
            face((borda[j], borda[i], fundo[i], fundo[j]), False)

    U = lambda x: max(-1.0, min(1.0, s * (x - cx) / A))
    cheio = lambda x: max(0, 1 - U(x) ** 2)
    up = lambda x: cz + 0.074 * cheio(x) ** 0.75 + 0.014 * U(x)
    lo = lambda x: cz - 0.058 * cheio(x) + 0.014 * U(x)
    tira("OlhoBranco", lin(cx - A, cx + A, 16), lo, up, 0.004)
    for mat, r, off in (("OlhoIris", 0.064, 0.007), ("OlhoPupila", 0.033, 0.010)):
        icx, icz = cx - s * 0.004, cz + 0.004
        h = lambda x: math.sqrt(max(0, r * r - (x - icx) ** 2))
        tira(mat, lin(icx - r, icx + r, 12), lambda x: max(lo(x), icz - h(x)), lambda x: min(up(x), icz + h(x)), off)
    bx = cx + 0.022
    hb = lambda x: math.sqrt(max(0, 0.016 ** 2 - (x - bx) ** 2))
    tira("OlhoBrilho", lin(bx - 0.016, bx + 0.016, 5), lambda x: cz + 0.022 - hb(x), lambda x: cz + 0.022 + hb(x), 0.013, 3)
    xl = lin(cx - A * 1.0, cx + A * 1.0, 16)
    tira("Palpebra", xl, lambda x: up(x) - 0.012 * cheio(x), lambda x: up(x) + 0.008 + 0.028 * cheio(x) ** 0.5, 0.012, 3)
    tira("OlhoCilio", xl, lambda x: up(x) - 0.021 * cheio(x) - 0.004,
         lambda x: up(x) - 0.004 * cheio(x) + 0.003 + 0.004 * max(0, U(x)), 0.015, 1)
    tira("Palpebra", lin(cx - A * 0.9, cx + A * 0.9, 14), lambda x: lo(x) - 0.012 * cheio(x) - 0.003,
         lambda x: lo(x) + 0.002, 0.008, 1)
bm.to_mesh(me); bm.free(); me.update()
print("tris", sum(len(p.vertices) - 2 for p in me.polygons))

D = r"CAMINHO\modelos\artesa"
sc = bpy.context.scene
cam = bpy.data.objects.new("MedCam", bpy.data.cameras.new("MedCam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 800
for nm, d, c, s_ in (("frente", (0, -1, 0), (0, 0, 4.63), 0.9), ("tres", (-0.6, -0.8, 0), (-0.15, -0.5, 4.63), 0.8),
                     ("ladoD", (-1, 0, 0), (0, -0.55, 4.63), 0.8), ("ladoE", (1, -0.2, 0), (0, -0.55, 4.63), 0.8),
                     ("cima", (-0.3, -0.8, 0.5), (-0.15, -0.6, 4.63), 0.8), ("baixo", (-0.3, -0.8, -0.5), (-0.15, -0.6, 4.63), 0.8)):
    d = Vector(d).normalized(); cam.data.ortho_scale = s_; cam.location = Vector(c) + d * 12
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = D + "\\renders\\bola_" + nm + ".png"; bpy.ops.render.render(write_still=True)
sc.camera = None; bpy.data.objects.remove(cam); bpy.data.orphans_purge(do_recursive=True)

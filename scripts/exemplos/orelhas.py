# Cria SO as orelhas (facetadas), sem tocar no resto. Rodar de novo apaga as anteriores.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects["Artesa_Low"]; me = o.data
slot = lambda s: next(i for i, m in enumerate(me.materials) if m.name.split(".")[0] == "Artesa_" + s)
YC, ZC = -0.34, 4.53   # centro da orelha
bm = bmesh.new(); bm.from_mesh(me)
grupo = bm.verts.layers.int.get("orelha") or bm.verts.layers.int.new("orelha")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[grupo] == 1], context="VERTS")
bm.verts.index_update()
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])

# formato de orelha (dy, dz): topo largo e redondo, lobulo estreito; dy negativo = frente do rosto
FORMA = [(-0.052, 0.060), (-0.036, 0.108), (0.000, 0.134), (0.040, 0.132), (0.070, 0.105), (0.080, 0.062),
         (0.070, 0.012), (0.048, -0.034), (0.034, -0.078), (0.014, -0.116), (-0.014, -0.128), (-0.036, -0.108),
         (-0.038, -0.064), (-0.046, -0.010)]
G = math.radians(17)   # inclinacao: o topo vai para tras
FORMA = [(0.008 + (dy - 0.008) * 1.42, dz * 0.93) for dy, dz in FORMA]
FORA = [(dy * math.cos(G) + dz * math.sin(G), -dy * math.sin(G) + dz * math.cos(G)) for dy, dz in FORMA]
def dentro(y, z, escala):
    cy, cz = YC, ZC
    pts = [(cy + dy * escala, cz + dz * escala) for dy, dz in FORA]
    r = False
    for (y1, z1), (y2, z2) in zip(pts, pts[1:] + pts[:1]):
        if (z1 > z) != (z2 > z) and y < y1 + (z - z1) / (z2 - z1) * (y2 - y1):
            r = not r
    return r


for s in (-1, 1):
    movidos = 0
    for v in bm.verts:
        if v.co.x * s > 0.36 and dentro(v.co.y, v.co.z, 1.22):
            teto = 0.497 + 0.50 * (v.co.z - ZC) + 0.16 * (v.co.y - YC) - 0.035
            if v.co.x * s > teto:
                v.co.x = s * teto; movidos += 1
    print("lado", s, "pontos afastados", movidos)

    def anel(escala, saida, dy0=0.0, dz0=0.0):
        out = []
        for dy, dz in FORA:
            y, z = YC + dy0 + dy * escala, ZC + dz0 + dz * escala
            # acompanha o rosto, que afina para o queixo; a borda de tras abre um pouco
            x = 0.497 + 0.50 * (z - ZC) + saida + 0.16 * (y - YC)
            v = bm.verts.new((s * x, y, z)); v[grupo] = 1
            out.append(v)
        return out

    aneis = [anel(0.85, -0.13), anel(1.0, 0.014), anel(0.82, 0.042), anel(0.60, 0.020, -0.006, -0.004), anel(0.34, 0.004, -0.014, -0.012)]
    pele, sombra = slot("Pele"), slot("Palpebra")
    novas = []
    for k, (A, B) in enumerate(zip(aneis, aneis[1:])):
        for i in range(len(FORA)):
            j = (i + 1) % len(FORA)
            f = bm.faces.new((A[i], A[j], B[j], B[i])); f.material_index = sombra if k == 3 else pele
            novas.append(f)
    f = bm.faces.new(aneis[-1]); f.material_index = sombra; novas.append(f)
    f = bm.faces.new(aneis[0][::-1]); f.material_index = pele; novas.append(f)
    def ponto(dy, dz, saida):
        y, z = YC + dy, ZC + dz
        v = bm.verts.new((s * (0.497 + 0.50 * dz + saida + 0.16 * dy), y, z)); v[grupo] = 1
        return v

    base3 = [ponto(-0.058, 0.004, 0.012), ponto(-0.052, -0.052, 0.012), ponto(-0.020, -0.032, 0.020)]
    bico = ponto(-0.040, -0.028, 0.046)
    for i in range(3):
        f = bm.faces.new((base3[i], base3[(i + 1) % 3], bico)); f.material_index = pele; novas.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=novas)
    for f in novas:
        f.smooth = False
    bmesh.ops.triangulate(bm, faces=novas)
bm.to_mesh(me); bm.free(); me.update()

D = r"CAMINHO\modelos\artesa"
sc = bpy.context.scene
cam = bpy.data.objects.new("MedCam", bpy.data.cameras.new("MedCam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 800
for nm, d, s_ in (("frente", (0, -1, 0), 1.9), ("ladoD", (-1, 0, 0), 1.9), ("ladoE", (1, 0, 0), 1.9),
                  ("tresD", (-0.65, -0.75, 0.05), 1.9), ("tresE", (0.65, -0.75, 0.05), 1.9), ("costas", (0, 1, 0.1), 1.9)):
    d = Vector(d).normalized(); cam.data.ortho_scale = s_
    c = Vector((0, -0.1, 4.75)); cam.location = c + d * 12
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = D + "\\renders\\orelha_" + nm + ".png"; bpy.ops.render.render(write_still=True)
sc.camera = None; bpy.data.objects.remove(cam); bpy.data.orphans_purge(do_recursive=True)

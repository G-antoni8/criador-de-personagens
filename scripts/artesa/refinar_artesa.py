# Refino da Artesa (roda dentro do Blender): suaviza, corta bordas retas entre as cores,
# recria rosto e detalhes com geometria limpa e exporta. Parte do objeto "Artesa" (alta resolucao).
import bpy, bmesh, math, mathutils
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R = r"CAMINHO/modelos/artesa"
S = r"CAMINHO/.claude/skills/blender-creature/scripts"
INF = 99
HEX = dict(Pele="B9744A", Calca="27304A", Macacao="6E3A72", Camisa="EFE2C4", Couro="6B3F26", Cinto="6B3F26",
           Bolsas="6B3F26", Latao="B0803C", Carretel="2F6A9A", Faixa="1F8A8C", Mochila="E0A21E", Rolo="D4B483",
           Luvas="63381F", Botas="70401F", BotaTira="1F8A8C", Asa="E8D3A8", Tenis="B8782E", Cabelo="2E1E1E",
           Lente="2F6090", OlhoBranco="F4EFE6", OlhoIris="5A2E16", OlhoPupila="140A06", OlhoBrilho="FFFFFF",
           OlhoCilio="24140F", Sobrancelha="24140F", Sardas="8A4F30", Boca="8E3B34", Dentes="F7F2EA")


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c] + [1]


def slot(mesh, n):
    m = bpy.data.materials.get("Artesa_" + n) or bpy.data.materials.new("Artesa_" + n)
    m.diffuse_color = lin(HEX[n]); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(HEX[n]); b.inputs["Roughness"].default_value = .8
    k = mesh.materials.find(m.name)
    if k < 0:
        mesh.materials.append(m); k = len(mesh.materials) - 1
    return k


src = bpy.data.objects["Artesa"]
old = bpy.data.objects.get("Artesa_Low")
if old:
    bpy.data.objects.remove(old, do_unlink=True)
lo = src.copy(); lo.data = src.data.copy(); lo.name = lo.data.name = "Artesa_Low"
src.users_collection[0].objects.link(lo)
lo.hide_set(False); lo.hide_render = False; src.hide_set(True); src.hide_render = True
me = lo.data; me.materials.clear()
for p in me.polygons:
    p.material_index = 0

# 1) suavizar os calombos e depois reduzir
bm = bmesh.new(); bm.from_mesh(me)
for _ in range(4):
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(me); bm.free()
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
d = lo.modifiers.new("dec", "DECIMATE"); d.ratio = 15000 / 40000
bpy.ops.object.modifier_apply(modifier=d.name)

# 2) regioes de cor: caixas sobre coordenadas lineares (as ultimas vencem)
W = dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1), h=(0, .16, 1), s=(.12, 0, 1), t=(0, .3, 1))
RULES = []


def rule(part, only=None, **box):
    RULES.append((part, only, box))


def val(k, co):
    if k == "ax":
        return abs(co.x)
    return Vector(W[k]).dot(co)


rule("Calca", z=(0.85, 2.05), ax=(0, 0.8))
rule("Macacao", z=(1.78, 2.62), ax=(0, 0.82), y=(-1, 0.45))
rule("Camisa", z=(2.62, 4.15), ax=(0, 0.74), y=(-1, 0.35))
rule("Camisa", z=(2.98, 4.15), ax=(0.74, 1.35), y=(-1, 0.35))
rule("Macacao", z=(2.62, 3.72), ax=(0, 0.48), y=(-1, -0.2))
rule("Macacao", z=(3.72, 4.08), ax=(0.27, 0.45), y=(-1, -0.15))
rule("Cinto", z=(2.55, 2.8), ax=(0, 0.72), y=(-1, 0.3))
rule("Bolsas", z=(2.15, 2.8), ax=(0.46, 0.92), y=(-1, 0.0))
rule("Carretel", x=(-0.66, -0.42), z=(2.18, 2.5), y=(-1, -0.35))
rule("Latao", x=(0.24, 0.45), z=(2.05, 2.45), y=(-1, -0.4))
rule("Mochila", y=(0.25, 1.0), z=(2.75, 3.75), ax=(0, 0.85))
rule("Rolo", y=(0.2, 1.0), z=(3.75, 4.22), ax=(0, 0.85))
rule("Couro", ax=(0, 0.11), y=(0.45, 1.0), z=(2.9, 3.8))
rule("Couro", ax=(0.55, 0.88), y=(0.2, 1.0), z=(2.75, 3.2))
rule("Luvas", z=(1.55, 2.5), ax=(0.86, 1.65), y=(-0.8, 0.3))
rule("Botas", z=(0, 0.95), ax=(0, 1.1))
rule("Asa", z=(0.5, 1.05), y=(0.32, 0.95), ax=(0.2, 1.1))
rule("BotaTira", z=(0.44, 0.56), ax=(0, 1.1), only={"Botas"})
rule("Tenis", x=(-1.65, -0.82), z=(0.95, 2.02))
rule("BotaTira", x=(-1.65, -0.82), t=(1.36, 1.54), only={"Tenis"})
rule("Faixa", s=(2.56, 2.78), ax=(0, 0.78), y=(0.0, 1.0))
rule("Cabelo", z=(4.18, 6.1), y=(-1, 1), ax=(0, 0.95))
rule("Pele", z=(4.14, 4.96), ax=(0, 0.46), y=(-1, -0.2))
rule("Faixa", h=(4.96, 5.24), ax=(0, 0.95), y=(-1, 1.0), only={"Cabelo", "Pele"})

# cortar a malha em cada limite, para a borda entre cores ficar reta
bm = bmesh.new(); bm.from_mesh(me)


def near(f, box, m):
    c = f.calc_center_median()
    return all(lo_ - m <= val(k, c) <= hi + m for k, (lo_, hi) in box.items())


for part, only, box in RULES:
    for k, (a, b) in box.items():
        for v in (a, b):
            if abs(v) >= 0.999 and k == "y":
                continue
            if v in (0, 6.1, -INF, INF):
                continue
            planes = [(W["x"], v), (W["x"], -v)] if k == "ax" else [(W[k], v)]
            for w, off in planes:
                no = Vector(w); co = no * (off / no.length_squared)
                faces = [f for f in bm.faces if near(f, box, 0.1)]
                if not faces:
                    continue
                geom = set(faces)
                for f in faces:
                    geom.update(f.edges); geom.update(f.verts)
                bmesh.ops.bisect_plane(bm, geom=list(geom), plane_co=co, plane_no=no.normalized(), dist=0.0005)
bm.to_mesh(me); bm.free()

lab = ["Pele"] * len(me.polygons)
for part, only, box in RULES:
    for p in me.polygons:
        if only and lab[p.index] not in only:
            continue
        if all(a <= val(k, p.center) <= b for k, (a, b) in box.items()):
            lab[p.index] = part
idx = {}
for n in lab:
    if n not in idx:
        idx[n] = slot(me, n)
for p in me.polygons:
    p.material_index = idx[lab[p.index]]

# 3) rosto e detalhes com geometria limpa
bvh = BVHTree.FromObject(lo, bpy.context.evaluated_depsgraph_get())
bm = bmesh.new(); bm.from_mesh(me)


def surf(x, z):
    h = bvh.ray_cast(Vector((x, -10, z)), Vector((0, 1, 0)))
    return h[0].y if h[0] else -0.6


def decal(n, pts, off, plane=None):
    k = slot(me, n)
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    ring = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        ring += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]
    front = min(surf(x, z) for x, z in ring + [(cx, cz)])
    V = [bm.verts.new((x, (plane if plane is not None else min(surf(x, z), front + 0.035)) - off, z)) for x, z in ring]
    B = [bm.verts.new((x, surf(x, z) + 0.03, z)) for x, z in ring]
    C = bm.verts.new((cx, (plane if plane is not None else min(surf(cx, cz), front + 0.035)) - off, cz))
    for i in range(len(V)):
        j = (i + 1) % len(V)
        for f in (bm.faces.new((V[i], V[j], C)), bm.faces.new((B[i], B[j], V[j], V[i]))):
            f.material_index = k


def oval(cx, cz, rx, rz, n=14):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def lathe(n, center, profile, seg=20):
    """solido de revolucao em torno do eixo Y local; profile = [(raio, y)], y menor = mais para a frente"""
    k = slot(me, n); c = Vector(center)
    rings = []
    for r, y in profile:
        rings.append([bm.verts.new(c + Vector((r * math.cos(2 * math.pi * i / seg), y, r * math.sin(2 * math.pi * i / seg))))
                      for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i])).material_index = k


def gear(n, center, r, depth, teeth=8, axis="y"):
    k = slot(me, n); c = Vector(center)
    M = Matrix.Identity(3) if axis == "y" else Matrix.Rotation(math.radians(90), 3, "Z")
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * (i + .5) / (teeth * 4)
        rr = r if i % 4 < 2 else r * .74
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    F = [bm.verts.new(c + M @ Vector((x, -depth / 2, z))) for x, z in pts]
    B = [bm.verts.new(c + M @ Vector((x, depth / 2, z))) for x, z in pts]
    for f in (bm.faces.new(F), bm.faces.new(B[::-1])):
        f.material_index = k
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((F[j], F[i], B[i], B[j])).material_index = k


Z = 4.63
for s in (-1, 1):
    ex = s * 0.21
    ey = min(surf(x, z) for x, z in oval(ex, Z, 0.118, 0.090) + [(ex, Z)])  # olho num plano so
    decal("OlhoBranco", oval(ex, Z, 0.118, 0.090), 0.008, ey)
    decal("OlhoIris", oval(ex - s * 0.008, Z - 0.004, 0.068, 0.076), 0.018, ey)
    decal("OlhoPupila", oval(ex - s * 0.008, Z - 0.006, 0.036, 0.043), 0.028, ey)
    decal("OlhoBrilho", oval(ex + 0.022, Z + 0.028, 0.018, 0.020, 8), 0.038, ey)
    decal("OlhoCilio", [(ex - 0.130, Z + 0.045), (ex - 0.07, Z + 0.088), (ex, Z + 0.100), (ex + 0.07, Z + 0.088),
                        (ex + 0.130, Z + 0.045), (ex + 0.07, Z + 0.112), (ex, Z + 0.124), (ex - 0.07, Z + 0.112)], 0.03, ey)
    decal("Sobrancelha", [(s * 0.09, 4.805), (s * 0.16, 4.845), (s * 0.25, 4.855), (s * 0.35, 4.82), (s * 0.34, 4.86),
                          (s * 0.25, 4.905), (s * 0.15, 4.895), (s * 0.085, 4.85)], 0.04)
    for dx, dz in ((0.20, 4.50), (0.26, 4.47), (0.17, 4.455), (0.30, 4.515)):
        decal("Sardas", oval(s * dx, dz, 0.013, 0.013, 6), 0.012)
decal("Boca", [(-0.155, 4.368), (-0.08, 4.352), (0.0, 4.348), (0.08, 4.352), (0.155, 4.368), (0.11, 4.312),
               (0.05, 4.282), (0.0, 4.275), (-0.05, 4.282), (-0.11, 4.312)], 0.022)
decal("Dentes", [(-0.115, 4.353), (0.0, 4.347), (0.115, 4.353), (0.08, 4.322), (0.0, 4.317), (-0.08, 4.322)], 0.036)

# oculos de aviador: aros redondos, lentes e ponte
gy = []
for s, cx, cz in ((-1, -0.295, 5.42), (1, 0.285, 5.425)):
    y = min(surf(cx + dx, cz + dz) for dx in (-0.12, 0, 0.12) for dz in (-0.12, 0, 0.12)) - 0.04
    gy.append(y)
    lathe("Latao", (cx, y, cz), [(0.150, 0.20), (0.225, 0.20), (0.235, -0.02), (0.215, -0.06), (0.165, -0.06), (0.150, -0.02)])
    lathe("Lente", (cx, y, cz), [(0.158, -0.015), (0.10, -0.045), (0.001, -0.06)])
    lathe("Couro", (cx + s * 0.235, y + 0.11, cz), [(0.001, -0.07), (0.07, -0.07), (0.07, 0.09)], 10)
yb = sum(gy) / 2
gear("Latao", (-0.005, yb + 0.03, 5.43), 0.075, 0.06, 6)
# emblema de engrenagem e fivelas
gear("Latao", (0.0, surf(0.0, 3.22) - 0.035, 3.22), 0.15, 0.07, 8)
lathe("Couro", (0.0, surf(0.0, 3.22) - 0.072, 3.22), [(0.045, 0.02), (0.045, -0.01), (0.001, -0.02)], 12)
for s in (-1, 1):
    lathe("Latao", (s * 0.37, surf(s * 0.37, 3.64) - 0.03, 3.64), [(0.06, 0.05), (0.062, -0.01), (0.04, -0.035), (0.001, -0.04)], 10)
by = surf(0.0, 2.67) - 0.035
for x0, x1, z0, z1 in ((-0.17, 0.17, 2.755, 2.81), (-0.17, 0.17, 2.545, 2.60), (-0.17, -0.11, 2.60, 2.755), (0.11, 0.17, 2.60, 2.755),
                       (-0.02, 0.02, 2.60, 2.755)):
    k = slot(me, "Latao")
    v = [bm.verts.new((x, y, z)) for y in (by - 0.03, by + 0.08) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in q]).material_index = k
# fivela da alca da mochila
yk = max((bvh.ray_cast(Vector((0, 10, 3.3)), Vector((0, -1, 0)))[0].y, 0.5)) + 0.02
for x0, x1, z0, z1 in ((-0.15, 0.15, 3.38, 3.43), (-0.15, 0.15, 3.18, 3.23), (-0.15, -0.10, 3.23, 3.38), (0.10, 0.15, 3.23, 3.38), (-0.025, 0.025, 3.23, 3.38)):
    k = slot(me, "Latao")
    v = [bm.verts.new((x, y, z)) for y in (yk - 0.08, yk + 0.03) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in q]).material_index = k
# engrenagens nas botas (lado de fora)
for s in (-1, 1):
    h = bvh.ray_cast(Vector((s * 3, -0.02, 0.44)), Vector((-s, 0, 0)))
    if h[0]:
        gear("Latao", (h[0].x + s * 0.03, -0.02, 0.44), 0.19, 0.09, 8, "x")
        gear("Couro", (h[0].x + s * 0.085, -0.02, 0.44), 0.075, 0.05, 6, "x")
bm.normal_update(); bm.to_mesh(me); bm.free()

# 4) normais: suave, com quina so onde o angulo e forte
for p in me.polygons:
    p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(38))

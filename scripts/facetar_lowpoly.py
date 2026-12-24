"""Toque final do estilo low poly facetado (ver estilos/low-poly.md).

Junta triangulos vizinhos em placas planas maiores, SEM misturar cores, e deixa as faces chapadas.
Rodar dentro do Blender, no modelo ja pintado (salvar uma copia do .blend antes):

    exec(open(r".../scripts/facetar_lowpoly.py", encoding="utf-8").read(),
         {"OBJETOS": ["Nome_Low"], "ROSTO": (zmin, zmax, ymax, xabs)})

ROSTO = caixa da pele do rosto (fica intacta e suave; frente = -Y). ANG = angulo das placas (24).
"""
import bpy, bmesh, math

ANG = globals().get("ANG", 24)
ROSTO = globals().get("ROSTO")  # None = sem rosto para proteger
MIN_ILHA = globals().get("MIN_ILHA", 500)  # pecas menores (olhos, fivelas, chaves) ficam intactas


def no_rosto(p):
    return bool(ROSTO) and ROSTO[0] < p.z < ROSTO[1] and p.y < ROSTO[2] and abs(p.x) < ROSTO[3]


for obj_nome in OBJETOS:
    me = bpy.data.objects[obj_nome].data
    cor = [m.name for m in me.materials]
    bm = bmesh.new(); bm.from_mesh(me)
    vistos, alvo = set(), set()
    for v in bm.verts:
        if v in vistos:
            continue
        fila, ilha = [v], []
        vistos.add(v)
        while fila:
            q = fila.pop(); ilha.append(q)
            for e in q.link_edges:
                y = e.other_vert(q)
                if y not in vistos:
                    vistos.add(y); fila.append(y)
        if len(ilha) > MIN_ILHA:
            alvo.update(ilha)
    alvo = {v for v in alvo if not no_rosto(v.co)
            and all("Cabelo" not in cor[f.material_index] for f in v.link_faces)}
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ANG), verts=list(alvo),
                             edges=[e for e in bm.edges if e.verts[0] in alvo and e.verts[1] in alvo],
                             delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me); bm.free()
    # faces chapadas; so a pele do rosto fica suave
    for p in me.polygons:
        p.use_smooth = "Pele" in cor[p.material_index] and no_rosto(p.center)
    if me.attributes.get("sharp_edge"):
        me.attributes.remove(me.attributes["sharp_edge"])
    me.update()
    print(obj_nome, "triangulos:", len(me.polygons))

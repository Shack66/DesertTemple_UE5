# @UnrealClaude Script
# @Description: Solo lectura. Imprime los vertices superiores de la escalera y del piso L2 en coordenadas de mundo (para ubicar la cima de la escalera y el hueco del piso), y lista las librerias de Geometry Script y sus funciones de booleanos/malla. No modifica nada.
import unreal

def vertices_mundo(actor):
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    sm = comp.static_mesh
    t = actor.get_actor_transform()
    out = []
    try:
        md = sm.get_static_mesh_description(0)
        n = md.get_vertex_count()
        for i in range(n):
            p = md.get_vertex_position(unreal.VertexID(i))
            w = t.transform_location(p)
            out.append((w.x, w.y, w.z))
    except Exception as e:
        print("ERROR leyendo vertices:", e)
        print("Metodos con 'vert' en MeshDescription:", [m for m in dir(sm.get_static_mesh_description(0)) if "vert" in m.lower()][:40])
    return out

def buscar(label):
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None

print("=== ESCALERA ===")
st = buscar("BLK_L1_Stairs_New_StaticMesh")
v = vertices_mundo(st) if st else []
print("vertices:", len(v))
if v:
    zmax = max(p[2] for p in v)
    zmin = min(p[2] for p in v)
    print("z min/max:", round(zmin), round(zmax))
    top = [p for p in v if p[2] > zmax - 5]
    print("vertices en la cima (z=%d):" % round(zmax), sorted(set((round(p[0]), round(p[1])) for p in top))[:30])
    bot = [p for p in v if p[2] < zmin + 5]
    print("vertices en la base (z=%d):" % round(zmin), sorted(set((round(p[0]), round(p[1])) for p in bot))[:30])

print("=== PISO L2 ===")
fl = buscar("BLK_L2_Floor")
v = vertices_mundo(fl) if fl else []
print("vertices:", len(v))
if v:
    zmax = max(p[2] for p in v)
    top = sorted(set((round(p[0]), round(p[1])) for p in v if p[2] > zmax - 1))
    print("vertices cara superior (z=%d):" % round(zmax), len(top))
    for q in top[:60]:
        print("  ", q)

print("=== LIBRERIAS GEOMETRY SCRIPT ===")
libs = sorted(n for n in dir(unreal) if n.startswith("GeometryScript") and ("Library" in n or n.startswith("GeometryScript_")))
print(libs[:80])
for n in dir(unreal):
    if n.startswith("GeometryScript") and ("Boolean" in n or "StaticMesh" in n or "AssetUtil" in n or "MeshPrimitive" in n or "Transform" in n):
        cls = getattr(unreal, n)
        funcs = [f for f in dir(cls) if not f.startswith("_")][:25]
        print(n, "->", funcs)
print("=== FIN2 ===")

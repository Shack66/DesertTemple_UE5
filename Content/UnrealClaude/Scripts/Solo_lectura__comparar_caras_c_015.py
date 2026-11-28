# @UnrealClaude Script
# @Description: Solo lectura. Lista transform, escala, materiales y los valores unicos X/Y/Z (en mundo) de los vertices de BLK_L2_Wall_01 y BLK_L2_Wall_Outer, y las coordenadas que coinciden entre ambos (candidatas a z-fighting). No modifica nada.
import unreal
acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
def info(n):
    a = acts[n]
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    sm = c.static_mesh
    t = a.get_actor_transform()
    md = sm.get_static_mesh_description(0)
    pts = [t.transform_location(md.get_vertex_position(unreal.VertexID(i))) for i in range(md.get_vertex_count())]
    print(n, "loc", a.get_actor_location(), "scale", a.get_actor_scale3d(), "rot", a.get_actor_rotation(), "mesh", sm.get_name(), "verts", len(pts), "mats", [m.get_name() if m else None for m in c.get_materials()])
    return pts
p1 = info("BLK_L2_Wall_01")
po = info("BLK_L2_Wall_Outer")
def u(pts, ax): return sorted(set(round(getattr(p, ax), 1) for p in pts))
for ax in "xyz":
    a, b = u(p1, ax), u(po, ax)
    print("Wall_01", ax, a)
    print("Outer  ", ax, b if len(b) < 60 else b[:60])
    print("COINCIDEN", ax, sorted(set(a) & set(b)))
print("=== FIN13 ===")

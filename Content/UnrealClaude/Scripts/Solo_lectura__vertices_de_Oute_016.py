# @UnrealClaude Script
# @Description: Solo lectura. Imprime los vertices (x,y,z mundo) de BLK_L2_Wall_Outer y BLK_L2_Wall_01 que estan en x=375 o x=525, para ver que parte del muro exterior coincide con Wall_01.
import unreal
acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
for n in ("BLK_L2_Wall_Outer", "BLK_L2_Wall_01"):
    a = acts[n]
    sm = a.get_component_by_class(unreal.StaticMeshComponent).static_mesh
    t = a.get_actor_transform()
    md = sm.get_static_mesh_description(0)
    pts = [t.transform_location(md.get_vertex_position(unreal.VertexID(i))) for i in range(md.get_vertex_count())]
    sel = sorted(set((round(p.x), round(p.y), round(p.z)) for p in pts if round(p.x) in (375, 525)))
    print(n, "tri", md.get_triangle_count())
    for s in sel:
        print("  ", s)
print("=== FIN14 ===")

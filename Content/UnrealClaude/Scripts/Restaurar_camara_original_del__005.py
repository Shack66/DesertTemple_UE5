# @UnrealClaude Script
# @Description: Restaura la camara original del viewport del editor y, en solo lectura, imprime los vertices de la cara superior del piso L2 con Y>=600 y los del borde del hueco para ver donde termina el hueco hacia +Y. No modifica actores ni el nivel.
import unreal

unreal.EditorLevelLibrary.set_level_viewport_camera_info(
    unreal.Vector(-2228.22, -496.58, 1185.67),
    unreal.Rotator(roll=0.0, pitch=-23.35, yaw=73.55))
print("CAMARA_RESTAURADA")

fl = None
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "BLK_L2_Floor":
        fl = a
comp = fl.get_component_by_class(unreal.StaticMeshComponent)
md = comp.static_mesh.get_static_mesh_description(0)
t = fl.get_actor_transform()
pts = []
for i in range(md.get_vertex_count()):
    w = t.transform_location(md.get_vertex_position(unreal.VertexID(i)))
    pts.append((round(w.x), round(w.y), round(w.z)))
top = sorted(set((x, y) for x, y, z in pts if z >= 1353))
print("TOTAL_CARA_SUPERIOR", len(top))
print("X_UNICOS", sorted(set(x for x, y in top)))
print("Y_UNICOS", sorted(set(y for x, y in top)))
print("VERTICES_Y>=600:", [p for p in top if p[1] >= 600])
print("VERTICES_ZONA_HUECO (x entre -1300 y -800):", [p for p in top if -1300 <= p[0] <= -800 and (p[1] <= -150 or p[1] >= 700)])
print("=== FIN3 ===")

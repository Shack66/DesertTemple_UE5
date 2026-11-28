# @UnrealClaude Script
# @Description: Solo lectura. Imprime limites (origen y extension) de la escalera, los pisos y los muros L2, y lista las clases de Geometry Script / booleanos disponibles en Python. No modifica nada.
import unreal

print("=== MEDIDAS (unidades Unreal, cm) ===")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
claves = ("Stairs", "Floor", "L2_Wall", "L2_Door", "L1_Wall_Outer", "PlayerStart")
for a in actors:
    label = a.get_actor_label()
    if any(k in label for k in claves):
        origin, extent = a.get_actor_bounds(False)
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        sc = a.get_actor_scale3d()
        mesh = ""
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        if comp and comp.static_mesh:
            mesh = comp.static_mesh.get_path_name()
        print("%s | loc=(%.0f,%.0f,%.0f) rot_yaw=%.0f scale=(%.2f,%.2f,%.2f) | bounds_origin=(%.0f,%.0f,%.0f) half_extent=(%.0f,%.0f,%.0f) | mesh=%s" % (
            label, loc.x, loc.y, loc.z, rot.yaw, sc.x, sc.y, sc.z,
            origin.x, origin.y, origin.z, extent.x, extent.y, extent.z, mesh))

print("=== GEOMETRY SCRIPT EN PYTHON ===")
hallados = sorted(n for n in dir(unreal) if "GeometryScript" in n or "MeshBoolean" in n)
print("Total encontrados:", len(hallados))
for n in hallados[:60]:
    print(" ", n)
print("=== FIN ===")

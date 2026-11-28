"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Imprime la camara del viewport, los actores seleccionados y los actores BLK_ mas cercanos a la camara con su malla y materiales. No modifica nada.
 */
"""
import unreal, traceback, math

print("=== INICIO5 ===")
try:
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    loc, rot = ues.get_level_viewport_camera_info()
    print("CAMARA loc", (round(loc.x,1), round(loc.y,1), round(loc.z,1)), "rot pitch/yaw", (round(rot.pitch,1), round(rot.yaw,1)))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sel = eas.get_selected_level_actors()
    print("SELECCIONADOS:", len(sel))
    for a in sel:
        t = a.get_actor_location()
        print("  SEL", a.get_actor_label(), a.get_class().get_name(), (round(t.x,1), round(t.y,1), round(t.z,1)))
    items = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith("BLK_"):
            continue
        o, e = a.get_actor_bounds(False)
        # distancia de la camara a la caja del actor
        dx = max(abs(loc.x - o.x) - e.x, 0); dy = max(abs(loc.y - o.y) - e.y, 0); dz = max(abs(loc.z - o.z) - e.z, 0)
        items.append((math.sqrt(dx*dx+dy*dy+dz*dz), a))
    items.sort(key=lambda x: x[0])
    for d, a in items[:12]:
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        sm = comp.static_mesh.get_path_name() if comp and comp.static_mesh else None
        mats = [m.get_path_name() if m else None for m in (comp.get_materials() if comp else [])]
        l = a.get_actor_location()
        print("CERCA %.0f" % d, a.get_actor_label(), (round(l.x,1), round(l.y,1), round(l.z,1)), "scale", a.get_actor_scale3d().x, "| malla", sm, "| mats", mats)
except Exception:
    print(traceback.format_exc())
print("=== FIN5 ===")

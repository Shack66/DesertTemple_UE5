# @UnrealClaude Script
# @Description: Fuerza el reinicio del estado de fisica de escalera, muros L2 y piso (alterna collision_enabled en sus componentes) y lanza rayos verticales/horizontales apuntando al centro de los limites de cada actor para comprobar que ahora golpean. No guarda el nivel.
import unreal
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actores = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
V = unreal.Vector
nombres = ["BLK_L1_Stairs_New_StaticMesh", "BLK_L2_Wall_Outer", "BLK_L2_Wall_01", "BLK_L2_Wall_02", "BLK_L2_Wall_06", "BLK_L2_Floor"]

def trace(a, b):
    r = unreal.SystemLibrary.line_trace_single(world, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    hr = r[1] if isinstance(r, tuple) else r
    if hr is None:
        return None
    t = hr.to_tuple()
    return t[5] if t[0] else None

for n in nombres:
    a = actores.get(n)
    if not a:
        print("NO ENCONTRADO", n); continue
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    try:
        ce = comp.get_collision_enabled()
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        comp.set_collision_profile_name("BlockAll")
    except Exception as e:
        print("toggle error", n, e)
    o, ext = a.get_actor_bounds(False)
    top = trace(V(o.x, o.y, o.z + ext.z + 500), V(o.x, o.y, o.z - ext.z - 500))
    side = trace(V(o.x - ext.x - 500, o.y, o.z), V(o.x + ext.x + 500, o.y, o.z))
    side2 = trace(V(o.x, o.y - ext.y - 500, o.z), V(o.x, o.y + ext.y + 500, o.z))
    f = lambda p: "sin golpe" if p is None else "(%.0f,%.0f,%.0f)" % (p.x, p.y, p.z)
    print("%s centro=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f) | vertical:%s | eje X:%s | eje Y:%s" % (n, o.x, o.y, o.z, ext.x, ext.y, ext.z, f(top), f(side), f(side2)))
print("=== FIN12 ===")

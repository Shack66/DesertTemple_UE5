# @UnrealClaude Script
# @Description: Solo lectura. Lanza rayos verticales (Z=1800 a Z=0) sobre el final de la escalera y el piso L2 y lee el resultado con break_hit_result para obtener la altura y el actor golpeado. No modifica nada.
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

puntos = [
    ("control piso (x=-1500,y=0)", -1500, 0),
    ("escalera mitad (x=-1050,y=100)", -1050, 100),
    ("escalera cima (x=-1050,y=240)", -1050, 240),
    ("descansillo nuevo (x=-1050,y=300)", -1050, 300),
    ("descansillo nuevo (x=-1050,y=600)", -1050, 600),
    ("lado izq del hueco (x=-1300,y=200)", -1300, 200),
    ("lado der del hueco (x=-800,y=200)", -800, 200),
]
for nombre, x, y in puntos:
    try:
        hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, 1800), unreal.Vector(x, y, 0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
            unreal.DrawDebugTrace.NONE, True)
        if isinstance(hit, tuple):
            ok, hr = hit[0], hit[1]
        else:
            ok, hr = True, hit
        if not ok:
            print("RAYO %s -> NO golpea nada (vacio)" % nombre)
            continue
        b = unreal.GameplayStatics.break_hit_result(hr)
        # orden: blocking, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, ...
        impact = b[5]
        actor = b[9]
        print("RAYO %s -> golpea z=%.1f en %s" % (nombre, impact.z, actor.get_actor_label() if actor else None))
    except Exception as e:
        print("RAYO %s ERROR: %s | hit=%s" % (nombre, e, str(hit)[:300]))
print("=== FIN8 ===")

# @UnrealClaude Script
# @Description: Solo lectura. Lanza rayos verticales (de Z=1800 a Z=0) en varios puntos sobre el final de la escalera y el piso L2 y escribe la altura donde golpean y el actor golpeado (version corregida). No modifica nada.
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

def nombre_actor(hr):
    for fn in (
        lambda: hr.get_editor_property("hit_object_handle").fetch_actor().get_actor_label(),
        lambda: hr.component.get_owner().get_actor_label(),
        lambda: hr.get_editor_property("component").get_owner().get_actor_label(),
        lambda: hr.actor.get_actor_label(),
    ):
        try:
            return fn()
        except Exception:
            pass
    return "?"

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
        if ok and hr:
            ip = hr.get_editor_property("impact_point")
            print("RAYO %s -> golpea z=%.1f en %s" % (nombre, ip.z, nombre_actor(hr)))
        else:
            print("RAYO %s -> NO golpea nada (vacio)" % nombre)
    except Exception as e:
        print("RAYO %s ERROR: %s" % (nombre, e))
print("=== FIN7 ===")

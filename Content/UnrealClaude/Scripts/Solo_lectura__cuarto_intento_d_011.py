# @UnrealClaude Script
# @Description: Solo lectura. Lanza rayos verticales (Z=1800 a Z=0) y lee el HitResult con to_tuple() y atributos directos para obtener la altura del impacto. No modifica nada.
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
        hr = hit[1] if isinstance(hit, tuple) else hit
        t = hr.to_tuple()
        z = None
        for campo in ("impact_point", "location"):
            try:
                z = getattr(hr, campo).z
                break
            except Exception:
                pass
        print("RAYO %s -> z=%s | tupla=%s" % (nombre, ("%.1f" % z) if z is not None else "?", str(t)[:260]))
    except Exception as e:
        print("RAYO %s ERROR: %s" % (nombre, e))
print("=== FIN9 ===")

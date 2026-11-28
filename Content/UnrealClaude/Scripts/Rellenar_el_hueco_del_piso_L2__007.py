# @UnrealClaude Script
# @Description: Duplica la malla de BLK_L2_Floor, le une (booleano UNION) una caja que rellena el hueco entre Y=250 y Y=750 (X -1275..-825) para que el hueco termine donde acaba la escalera, crea un asset nuevo BLK_L2_Floor_Boolean_v2 con colision compleja y se lo asigna al actor. La malla original NO se modifica. Solo se crea el asset si el resultado es una malla cerrada.
import unreal

NUEVO_PATH = "/Game/Level/Maps/_GENERATED/Shack66/BLK_L2_Floor_Boolean_v2"
GRID = "/Engine/EngineMaterials/WorldGridMaterial"
# Datos medidos del actor (sin rotacion, escala uniforme 1.5)
LOC = (675.0, -1275.0, 1352.0)
ESC = 1.5

def new_dm():
    try:
        return unreal.DynamicMesh()
    except Exception:
        return unreal.new_object(unreal.DynamicMesh, outer=unreal.get_transient_package())

def stats(dm):
    s = {}
    Q = unreal.GeometryScript_MeshQueries
    for name in ("get_is_closed_mesh", "get_triangle_count", "get_num_triangle_i_ds", "get_vertex_count", "get_num_vertex_i_ds"):
        if hasattr(Q, name):
            try:
                s[name] = getattr(Q, name)(dm)
            except Exception as e:
                s[name] = "err: %s" % e
    return s

fl = None
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "BLK_L2_Floor":
        fl = a
comp = fl.get_component_by_class(unreal.StaticMeshComponent)
old_sm = comp.static_mesh
print("MALLA_ORIGINAL_PARA_REVERTIR", old_sm.get_path_name())

def hacer_union(x0, x1, y0, y1):
    target = new_dm()
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    target, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(old_sm, target, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
    antes = stats(target)
    tool = new_dm()
    cx = ((x0 + x1) / 2.0 - LOC[0]) / ESC
    cy = ((y0 + y1) / 2.0 - LOC[1]) / ESC
    dx = (x1 - x0) / ESC
    dy = (y1 - y0) / ESC
    dz = 4.0 / ESC
    tool = unreal.GeometryScript_Primitives.append_box(
        tool, unreal.GeometryScriptPrimitiveOptions(),
        unreal.Transform(location=unreal.Vector(cx, cy, 0.0)),
        dx, dy, dz, 0, 0, 0, unreal.GeometryScriptPrimitiveOriginMode.CENTER)
    opt = unreal.GeometryScriptMeshBooleanOptions()
    opt.set_editor_property("fill_holes", True)
    opt.set_editor_property("simplify_output", True)
    res = unreal.GeometryScript_MeshBooleans.apply_mesh_boolean(
        target, unreal.Transform(), tool, unreal.Transform(),
        unreal.GeometryScriptBooleanOperation.UNION, opt)
    return res, antes, stats(res)

def es_cerrada(s):
    v = s.get("get_is_closed_mesh")
    if isinstance(v, tuple):
        v = v[0]
    return v is True

resultado = None
intentos = [("exacto", -1275.0, -825.0, 250.0, 750.0),
            ("con solape 1 cm", -1276.0, -824.0, 250.0, 751.0)]
for nombre, x0, x1, y0, y1 in intentos:
    try:
        res, antes, despues = hacer_union(x0, x1, y0, y1)
        print("INTENTO", nombre, "| antes:", antes, "| despues:", despues)
        if es_cerrada(despues):
            resultado = res
            print("INTENTO", nombre, "-> OK (malla cerrada)")
            break
        else:
            print("INTENTO", nombre, "-> malla NO cerrada, se descarta")
    except Exception as e:
        print("INTENTO", nombre, "ERROR:", e)

if resultado is None:
    print("ABORTADO: no se obtuvo una malla cerrada. No se creo ningun asset ni se cambio el nivel.")
else:
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_recompute_normals", True)
    opts.set_editor_property("enable_recompute_tangents", True)
    opts.set_editor_property("enable_collision", True)
    new_sm, outcome = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(resultado, NUEVO_PATH, opts)
    print("ASSET_NUEVO outcome:", outcome, "| ", new_sm.get_path_name() if new_sm else None)
    if new_sm:
        try:
            new_sm.set_material(0, unreal.load_asset(GRID))
        except Exception as e:
            print("material error:", e)
        try:
            bs = new_sm.get_editor_property("body_setup")
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            print("COLISION nueva:", bs.get_editor_property("collision_trace_flag"))
        except Exception as e:
            print("colision error:", e)
        try:
            unreal.EditorAssetLibrary.save_loaded_asset(new_sm)
        except Exception as e:
            print("guardar asset error:", e)
        comp.set_static_mesh(new_sm)
        print("ASIGNADO a BLK_L2_Floor")
        # Verificacion numerica de la zona del hueco
        md = new_sm.get_static_mesh_description(0)
        t = fl.get_actor_transform()
        pts = []
        for i in range(md.get_vertex_count()):
            w = t.transform_location(md.get_vertex_position(unreal.VertexID(i)))
            pts.append((round(w.x), round(w.y), round(w.z)))
        top = sorted(set((x, y) for x, y, z in pts if z >= 1353))
        zona = [p for p in top if -1280 <= p[0] <= -820]
        print("VERIF vertices cara superior en x[-1280,-820]:", zona[:40])
        print("VERIF max Y dentro del hueco (debe ser <=250 en los bordes del hueco):", max([p[1] for p in zona if p[0] in (-1275, -825)] or [None]))
print("=== FIN5 ===")

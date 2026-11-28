# @UnrealClaude Script
# @Description: (1) Pone CTF_USE_COMPLEX_AS_SIMPLE en las mallas de la escalera y de los muros BLK_L2_Wall_Outer/01/02/06 (no tenian formas simples, por eso no colisionaban) y guarda esos assets. (2) Recalcula las normales del piso nuevo BLK_L2_Floor_Boolean_v2 con bordes duros (split por angulo) para quitar las manchas oscuras del hueco y desactiva recompute_normals en sus build settings. (3) Imprime mediciones con rayos de colision simple antes y despues, y los niveles Z del piso. No guarda el nivel.
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actores = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}

def rayo(nombre, a, b):
    try:
        hit = unreal.SystemLibrary.line_trace_single(
            world, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
            unreal.DrawDebugTrace.NONE, True)
        hr = hit[1] if isinstance(hit, tuple) else hit
        t = hr.to_tuple()
        if t[0]:
            ip = t[5]
            print("  RAYO(simple) %s -> GOLPEA en (%.0f, %.0f, %.0f)" % (nombre, ip.x, ip.y, ip.z))
        else:
            print("  RAYO(simple) %s -> sin golpe" % nombre)
    except Exception as e:
        print("  RAYO %s ERROR %s" % (nombre, e))

def pruebas(titulo):
    print(titulo)
    V = unreal.Vector
    rayo("escalera (-1050,100) vertical", V(-1050, 100, 3000), V(-1050, 100, 0))
    rayo("Wall_01 horizontal y=-1500", V(300, -1500, 1800), V(600, -1500, 1800))
    rayo("Wall_02 horizontal y=-1500", V(1350, -1500, 1800), V(1650, -1500, 1800))
    rayo("Wall_06 horizontal y=412", V(1400, 412, 1800), V(2900, 412, 1800))
    rayo("Outer horizontal y=-1275", V(-3000, -1275, 1800), V(0, -1275, 1800))
    rayo("piso nuevo (-1050,600) vertical", V(-1050, 600, 3000), V(-1050, 600, 0))

pruebas("=== ANTES (colision simple) ===")

print("=== 1. COLISION ===")
etiquetas = ["BLK_L1_Stairs_New_StaticMesh", "BLK_L2_Wall_Outer", "BLK_L2_Wall_01", "BLK_L2_Wall_02", "BLK_L2_Wall_06"]
for et in etiquetas:
    a = actores.get(et)
    if not a:
        print("NO ENCONTRADO", et)
        continue
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    sm = comp.static_mesh
    try:
        bs = sm.get_editor_property("body_setup")
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        for fn in ("invalidate_physics_data",):
            try:
                getattr(bs, fn)()
            except Exception:
                pass
        try:
            sm.post_edit_change()
        except Exception:
            pass
        unreal.EditorAssetLibrary.save_loaded_asset(sm)
        print("OK", et, "->", sm.get_path_name(), "| trace =", str(bs.get_editor_property("collision_trace_flag")).split(".")[-1])
    except Exception as e:
        print("ERROR", et, e)

print("=== 2. NORMALES DEL PISO NUEVO ===")
PISO = "/Game/Level/Maps/_GENERATED/Shack66/BLK_L2_Floor_Boolean_v2"
try:
    sm = unreal.load_asset(PISO)
    try:
        dm = unreal.DynamicMesh()
    except Exception:
        dm = unreal.new_object(unreal.DynamicMesh, outer=unreal.get_transient_package())
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
    split = unreal.GeometryScriptSplitNormalsOptions()
    split.set_editor_property("split_by_opening_angle", True)
    split.set_editor_property("opening_angle_deg", 20.0)
    calc = unreal.GeometryScriptCalculateNormalsOptions()
    dm = unreal.GeometryScript_Normals.compute_split_normals(dm, split, calc)
    opts = unreal.GeometryScriptCopyMeshToAssetOptions()
    opts.set_editor_property("enable_recompute_normals", False)
    opts.set_editor_property("replace_materials", False)
    wlod = unreal.GeometryScriptMeshWriteLOD(False, 0)
    dm_out, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, opts, wlod)
    print("copy_mesh_to_static_mesh outcome:", outcome)
    try:
        sms = sm.get_editor_property("source_models")
        bsets = sms[0].get_editor_property("build_settings")
        bsets.set_editor_property("recompute_normals", False)
        sms[0].set_editor_property("build_settings", bsets)
        sm.set_editor_property("source_models", sms)
        print("build_settings.recompute_normals -> False")
    except Exception as e:
        print("build_settings error:", e)
    # restablecer colision compleja por si la reescritura la reinicio
    try:
        bs = sm.get_editor_property("body_setup")
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception as e:
        print("colision piso error:", e)
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    print("NORMALES piso: hecho y guardado")
except Exception as e:
    print("NORMALES ERROR:", e)

print("=== 3. NIVELES Z DEL PISO (mundo) ===")
try:
    fl = actores["BLK_L2_Floor"]
    smf = fl.get_component_by_class(unreal.StaticMeshComponent).static_mesh
    md = smf.get_static_mesh_description(0)
    t = fl.get_actor_transform()
    zs = sorted(set(round(t.transform_location(md.get_vertex_position(unreal.VertexID(i))).z, 2) for i in range(md.get_vertex_count())))
    print("Z unicos:", zs)
except Exception as e:
    print("Z ERROR:", e)

pruebas("=== DESPUES (colision simple, puede requerir reabrir el nivel para reflejarse) ===")
print("=== FIN11 ===")

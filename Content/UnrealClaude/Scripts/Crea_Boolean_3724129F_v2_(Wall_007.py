"""
/** @UnrealClaude Script
 * @Description: Corrige z-fighting Wall_01/Outer. Copia la malla de BLK_L2_Wall_01, mueve los vertices en y_mundo=-1200 a y_mundo=-1275 (75 uu hacia afuera del grosor de Outer), guarda Boolean_3724129F_v2, pone colision compleja como simple y se la asigna al actor. El asset original no se toca.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries

LABEL = "BLK_L2_Wall_01"
NEW_PATH = "/Game/Level/Maps/_GENERATED/Shack66"
NEW_NAME = "Boolean_3724129F_v2"

def first(r):
    return r[0] if isinstance(r, tuple) else r

print("=== INICIO7 ===")
try:
    actor = None
    outer = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == LABEL:
            actor = a
        if a.get_actor_label() == "BLK_L2_Wall_Outer":
            outer = a
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    src = comp.static_mesh
    print("malla origen:", src.get_path_name())
    if unreal.EditorAssetLibrary.does_asset_exist(NEW_PATH + "/" + NEW_NAME):
        raise RuntimeError("ya existe " + NEW_NAME + ", aborto")

    t = actor.get_actor_transform()
    s = t.scale3d.y
    oy = t.translation.y
    # y_local objetivo
    y_old_local = (-1200.0 - oy) / s
    y_new_local = (-1275.0 - oy) / s
    print("y_local viejo %.3f -> nuevo %.3f (escala %.2f)" % (y_old_local, y_new_local, s))

    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    try:
        res = GS_Assets.copy_mesh_from_static_mesh(src, opts, lod)
    except Exception:
        res = GS_Assets.copy_mesh_from_static_mesh(src, unreal.DynamicMesh(), opts, lod)
    mesh = first(res)

    edit = getattr(unreal, "GeometryScript_MeshBasicEdits", None) or getattr(unreal, "GeometryScript_MeshBasicEditFunctions")
    nv = first(GS_Q.get_num_vertex_i_ds(mesh))
    todo = []
    for v in range(nv):
        r = GS_Q.get_vertex_position(mesh, v)
        p = r[0] if isinstance(r, tuple) else r
        ok = r[1] if isinstance(r, tuple) and len(r) > 1 else True
        if ok and abs(p.y - y_old_local) < 0.01:
            todo.append((v, p))
    print("vertices totales:", nv, "a mover:", len(todo))
    if not (3 <= len(todo) <= 40):
        raise RuntimeError("numero de vertices a mover inesperado, aborto sin cambios")
    for v, p in todo:
        edit.set_vertex_position(mesh, v, unreal.Vector(p.x, y_new_local, p.z))

    print("cerrada tras editar:", first(GS_Q.get_is_closed_mesh(mesh)), "bordes abiertos:", first(GS_Q.get_num_open_border_edges(mesh)))
    print("vol/area:", tuple(GS_Q.get_mesh_volume_area(mesh)))

    nopts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, NEW_PATH + "/" + NEW_NAME, nopts)
    new_sm = res[0] if isinstance(res, tuple) else res
    print("asset creado:", new_sm.get_path_name() if new_sm else None, "outcome:", res[1] if isinstance(res, tuple) and len(res) > 1 else "")
    if not new_sm:
        raise RuntimeError("no se creo el asset")

    bs = new_sm.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    new_sm.set_editor_property("body_setup", bs)
    try:
        # copiar materiales del origen
        for i, m in enumerate(src.static_materials):
            new_sm.set_material(i, m.material_interface)
    except Exception as e:
        print("aviso materiales:", e)
    unreal.EditorAssetLibrary.save_loaded_asset(new_sm)

    comp.set_static_mesh(new_sm)
    print("asignado a", LABEL, "->", comp.static_mesh.get_path_name())
    print("colision:", new_sm.get_editor_property("body_setup").get_editor_property("collision_trace_flag"))
except Exception:
    print(traceback.format_exc())
print("=== FIN7 ===")

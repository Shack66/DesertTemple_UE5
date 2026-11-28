"""
/** @UnrealClaude Script
 * @Description: Corrige el borde +x del piso del piso 2 que sobresale de Outer. Copia BLK_L2_Floor_Boolean_v2, mueve los vertices con x_mundo>3525 a x_mundo=3450, guarda BLK_L2_Floor_Boolean_v3 (colision y materiales del origen) y lo asigna a BLK_L2_Floor. El asset v2 no se toca.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries
edit = unreal.GeometryScript_MeshEdits

LABEL = "BLK_L2_Floor"
SRC = "/Game/Level/Maps/_GENERATED/Shack66/BLK_L2_Floor_Boolean_v2"
NEW_PATH = "/Game/Level/Maps/_GENERATED/Shack66"
NEW_NAME = "BLK_L2_Floor_Boolean_v3"
X_LIMIT = 3525.0
X_NEW = 3450.0

def first(r):
    return r[0] if isinstance(r, tuple) else r

def copy_mesh(sm):
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    try:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, opts, lod)
    except Exception:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), opts, lod)
    return first(res)

def world_bounds(sm, xf):
    m = copy_mesh(sm)
    GS_Xf.transform_mesh(m, xf)
    n = first(GS_Q.get_num_vertex_i_ds(m))
    pts = []
    for v in range(n):
        r = GS_Q.get_vertex_position(m, v)
        p = r[0] if isinstance(r, tuple) else r
        pts.append((p.x, p.y, p.z))
    return tuple(round(min(p[i] for p in pts), 1) for i in range(3)), tuple(round(max(p[i] for p in pts), 1) for i in range(3))

print("=== INICIO11 ===")
try:
    actor = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == LABEL:
            actor = a
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    src = comp.static_mesh
    print("malla actual:", src.get_path_name())
    if not src.get_path_name().startswith(SRC):
        raise RuntimeError("la malla actual no es la esperada, aborto sin cambios")
    if unreal.EditorAssetLibrary.does_asset_exist(NEW_PATH + "/" + NEW_NAME):
        raise RuntimeError("ya existe " + NEW_NAME + ", aborto")

    xf = actor.get_actor_transform()
    rot = xf.rotation.rotator()
    sc = xf.scale3d
    tr = xf.translation
    print("transform mundo: loc", (tr.x, tr.y, tr.z), "rot", (rot.roll, rot.pitch, rot.yaw), "scale", (sc.x, sc.y, sc.z))
    if abs(rot.roll) > 0.01 or abs(rot.pitch) > 0.01 or abs(rot.yaw) > 0.01:
        raise RuntimeError("el actor tiene rotacion en mundo, aborto sin cambios")

    print("bounds mundo ANTES:", world_bounds(src, xf))

    mesh = copy_mesh(src)
    nv = first(GS_Q.get_num_vertex_i_ds(mesh))
    todo = []
    for v in range(nv):
        r = GS_Q.get_vertex_position(mesh, v)
        p = r[0] if isinstance(r, tuple) else r
        ok = r[1] if isinstance(r, tuple) and len(r) > 1 else True
        wx = p.x * sc.x + tr.x
        if ok and wx > X_LIMIT + 0.01:
            todo.append((v, p, wx))
    print("vertices totales:", nv, "fuera de Outer (x_mundo>3525):", len(todo), "x_mundo:", sorted(set(round(t[2], 2) for t in todo)))
    if not (2 <= len(todo) <= 16):
        raise RuntimeError("numero de vertices a mover inesperado, aborto sin cambios")
    new_local_x = (X_NEW - tr.x) / sc.x
    for v, p, wx in todo:
        edit.set_vertex_position(mesh, v, unreal.Vector(new_local_x, p.y, p.z))
    print("cerrada:", first(GS_Q.get_is_closed_mesh(mesh)), "bordes abiertos:", first(GS_Q.get_num_open_border_edges(mesh)))

    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        mesh, NEW_PATH + "/" + NEW_NAME, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    new_sm = res[0] if isinstance(res, tuple) else res
    print("asset:", new_sm.get_path_name() if new_sm else None, "outcome:", res[1] if isinstance(res, tuple) and len(res) > 1 else "")
    if not new_sm:
        raise RuntimeError("no se creo el asset")
    src_flag = src.get_editor_property("body_setup").get_editor_property("collision_trace_flag")
    bs = new_sm.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", src_flag)
    new_sm.set_editor_property("body_setup", bs)
    try:
        for i, m in enumerate(src.static_materials):
            new_sm.set_material(i, m.material_interface)
    except Exception as e:
        print("aviso materiales:", e)
    unreal.EditorAssetLibrary.save_loaded_asset(new_sm)
    comp.set_static_mesh(new_sm)
    print("asignado:", comp.static_mesh.get_path_name(), "| colision:", new_sm.get_editor_property("body_setup").get_editor_property("collision_trace_flag"), "(origen:", src_flag, ")")
    print("bounds mundo DESPUES:", world_bounds(new_sm, actor.get_actor_transform()))
except Exception:
    print(traceback.format_exc())
print("=== FIN11 ===")

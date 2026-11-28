"""
/** @UnrealClaude Script
 * @Description: Corrige z-fighting Wall_02/Outer igual que Wall_01. Copia la malla de BLK_L2_Wall_02, mueve los vertices en y_mundo=-1200 a y_mundo=-1275, guarda Boolean_5A9289E7_v2, colision compleja como simple, la asigna y verifica bounds, volumen firmado y caras coplanares con Outer. El asset original no se toca.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries
edit = unreal.GeometryScript_MeshEdits

LABEL = "BLK_L2_Wall_02"
NEW_PATH = "/Game/Level/Maps/_GENERATED/Shack66"
NEW_NAME = "Boolean_5A9289E7_v2"
ORIG = NEW_PATH + "/Boolean_5A9289E7"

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

def tris(mesh):
    n = first(GS_Q.get_num_triangle_i_ds(mesh))
    cache = {}
    def vp(v):
        if v not in cache:
            p = first(GS_Q.get_vertex_position(mesh, v))
            cache[v] = (p.x, p.y, p.z)
        return cache[v]
    out = []
    for t in range(n):
        r = GS_Q.get_triangle_indices(mesh, t)
        ind = r[0] if isinstance(r, tuple) else r
        a, b, c = (ind.x, ind.y, ind.z) if hasattr(ind, "x") else (ind.a, ind.b, ind.c)
        out.append((vp(a), vp(b), vp(c)))
    return out

def world_tris(sm, xf):
    m = copy_mesh(sm)
    GS_Xf.transform_mesh(m, xf)
    return tris(m)

def signed_vol(ts):
    s = 0.0
    for p0, p1, p2 in ts:
        s += (p0[0]*(p1[1]*p2[2]-p1[2]*p2[1]) - p0[1]*(p1[0]*p2[2]-p1[2]*p2[0]) + p0[2]*(p1[0]*p2[1]-p1[1]*p2[0])) / 6.0
    return s

def bounds(ts):
    pts = [p for t in ts for p in t]
    return tuple(round(min(p[i] for p in pts)) for i in range(3)), tuple(round(max(p[i] for p in pts)) for i in range(3))

def info(t):
    u = [t[1][i]-t[0][i] for i in range(3)]; v = [t[2][i]-t[0][i] for i in range(3)]
    c = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    l = math.sqrt(sum(x*x for x in c))
    if l < 1e-9:
        return None
    n = (c[0]/l, c[1]/l, c[2]/l)
    return n, sum(n[i]*t[0][i] for i in range(3)), tuple(min(p[i] for p in t) for i in range(3)), tuple(max(p[i] for p in t) for i in range(3))

def coplanar(ts, oi):
    cnt = 0
    planes = {}
    for t in ts:
        i2 = info(t)
        if not i2:
            continue
        n2, d2, mn2, mx2 = i2
        for n1, d1, mn1, mx1 in oi:
            dp = sum(n1[k]*n2[k] for k in range(3))
            if abs(dp) < 0.9995:
                continue
            dd = d1 - d2 if dp > 0 else d1 + d2
            if abs(dd) > 0.5:
                continue
            ax = max(range(3), key=lambda k: abs(n2[k]))
            ov = [min(mx1[k], mx2[k]) - max(mn1[k], mn2[k]) for k in range(3) if k != ax]
            if min(ov) > 0.5:
                cnt += 1
                key = (round(n2[0]), round(n2[1]), round(n2[2]), round(d2), "misma" if dp > 0 else "opuesta")
                planes[key] = planes.get(key, 0) + 1
    return cnt, planes

print("=== INICIO9 ===")
try:
    actor = outer = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == LABEL:
            actor = a
        if a.get_actor_label() == "BLK_L2_Wall_Outer":
            outer = a
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    src = comp.static_mesh
    print("malla origen:", src.get_path_name())
    if not src.get_path_name().startswith(ORIG):
        raise RuntimeError("la malla actual no es la esperada, aborto sin cambios")
    if unreal.EditorAssetLibrary.does_asset_exist(NEW_PATH + "/" + NEW_NAME):
        raise RuntimeError("ya existe " + NEW_NAME + ", aborto")

    t = actor.get_actor_transform()
    s = t.scale3d.y
    oy = t.translation.y
    y_old = (-1200.0 - oy) / s
    y_new = (-1275.0 - oy) / s
    print("y_local %.3f -> %.3f (escala %.2f)" % (y_old, y_new, s))

    mesh = copy_mesh(src)
    nv = first(GS_Q.get_num_vertex_i_ds(mesh))
    todo = []
    for v in range(nv):
        r = GS_Q.get_vertex_position(mesh, v)
        p = r[0] if isinstance(r, tuple) else r
        ok = r[1] if isinstance(r, tuple) and len(r) > 1 else True
        if ok and abs(p.y - y_old) < 0.01:
            todo.append((v, p))
    print("vertices totales:", nv, "a mover:", len(todo))
    if not (3 <= len(todo) <= 40):
        raise RuntimeError("numero de vertices a mover inesperado, aborto sin cambios")
    for v, p in todo:
        edit.set_vertex_position(mesh, v, unreal.Vector(p.x, y_new, p.z))
    print("cerrada:", first(GS_Q.get_is_closed_mesh(mesh)), "bordes abiertos:", first(GS_Q.get_num_open_border_edges(mesh)))

    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        mesh, NEW_PATH + "/" + NEW_NAME, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    new_sm = res[0] if isinstance(res, tuple) else res
    print("asset:", new_sm.get_path_name() if new_sm else None, "outcome:", res[1] if isinstance(res, tuple) and len(res) > 1 else "")
    if not new_sm:
        raise RuntimeError("no se creo el asset")
    bs = new_sm.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    new_sm.set_editor_property("body_setup", bs)
    try:
        for i, m in enumerate(src.static_materials):
            new_sm.set_material(i, m.material_interface)
    except Exception as e:
        print("aviso materiales:", e)
    unreal.EditorAssetLibrary.save_loaded_asset(new_sm)
    comp.set_static_mesh(new_sm)
    print("asignado:", comp.static_mesh.get_path_name(), "| colision:", new_sm.get_editor_property("body_setup").get_editor_property("collision_trace_flag"))

    # verificacion
    xf = actor.get_actor_transform()
    t_old = world_tris(src, xf)
    t_new = world_tris(new_sm, xf)
    print("ORIGINAL bounds", bounds(t_old), "vol firmado", round(signed_vol(t_old)))
    print("V2       bounds", bounds(t_new), "vol firmado", round(signed_vol(t_new)))
    oi = [i for i in (info(x) for x in world_tris(outer.get_component_by_class(unreal.StaticMeshComponent).static_mesh, outer.get_actor_transform())) if i]
    print("ORIGINAL coplanares con Outer:", coplanar(t_old, oi))
    print("V2       coplanares con Outer:", coplanar(t_new, oi))
except Exception:
    print(traceback.format_exc())
print("=== FIN9 ===")

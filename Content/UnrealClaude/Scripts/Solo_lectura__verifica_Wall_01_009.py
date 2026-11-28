"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Verifica BLK_L2_Wall_01 tras asignar Boolean_3724129F_v2: bounds en mundo, volumen firmado calculado a mano (original vs v2) y caras coplanares solapadas con Outer. No modifica nada.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries

def first(r):
    return r[0] if isinstance(r, tuple) else r

actors = {}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label() in ("BLK_L2_Wall_Outer", "BLK_L2_Wall_01"):
        actors[a.get_actor_label()] = a

def mesh_from(sm, xf):
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    try:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, opts, lod)
    except Exception:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), opts, lod)
    m = first(res)
    GS_Xf.transform_mesh(m, xf)
    return m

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
    d = sum(n[i]*t[0][i] for i in range(3))
    return n, d, tuple(min(p[i] for p in t) for i in range(3)), tuple(max(p[i] for p in t) for i in range(3))

print("=== INICIO8 ===")
try:
    w = actors["BLK_L2_Wall_01"]
    xf = w.get_actor_transform()
    cur = w.get_component_by_class(unreal.StaticMeshComponent).static_mesh
    print("malla actual:", cur.get_path_name())
    orig = unreal.load_asset("/Game/Level/Maps/_GENERATED/Shack66/Boolean_3724129F")
    t_new = tris(mesh_from(cur, xf))
    t_old = tris(mesh_from(orig, xf))
    print("ORIGINAL bounds", bounds(t_old), "vol firmado", round(signed_vol(t_old)))
    print("V2       bounds", bounds(t_new), "vol firmado", round(signed_vol(t_new)))
    ot = tris(mesh_from(actors["BLK_L2_Wall_Outer"].get_component_by_class(unreal.StaticMeshComponent).static_mesh, actors["BLK_L2_Wall_Outer"].get_actor_transform()))
    oi = [i for i in (info(t) for t in ot) if i]
    for tag, ts in (("ORIGINAL", t_old), ("V2", t_new)):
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
                    key = (round(n2[0]), round(n2[1]), round(n2[2]), round(d2))
                    planes[key] = planes.get(key, 0) + 1
        print(tag, "pares coplanares solapados con Outer:", cnt, planes)
except Exception:
    print(traceback.format_exc())
print("=== FIN8 ===")

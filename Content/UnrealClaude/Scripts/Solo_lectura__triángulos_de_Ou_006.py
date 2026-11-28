"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Imprime triangulos (normal y vertices en mundo) de BLK_L2_Wall_Outer cerca de la union con Wall_01 y todos los de Wall_01, para entender la geometria real del z-fighting. No modifica nada.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries

actors = {}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in ("BLK_L2_Wall_Outer", "BLK_L2_Wall_01"):
        actors[lab] = a

def world_mesh(label):
    a = actors[label]
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    sm = comp.static_mesh
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    try:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, opts, lod)
    except Exception:
        res = GS_Assets.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), opts, lod)
    mesh = res[0] if isinstance(res, tuple) else res
    GS_Xf.transform_mesh(mesh, a.get_actor_transform())
    return mesh

def first(r):
    return r[0] if isinstance(r, tuple) else r

def tris(mesh):
    n = first(GS_Q.get_num_triangle_i_ds(mesh))
    out = []
    cache = {}
    def vp(v):
        if v not in cache:
            p = first(GS_Q.get_vertex_position(mesh, v))
            cache[v] = (round(p.x), round(p.y), round(p.z))
        return cache[v]
    for t in range(n):
        r = GS_Q.get_triangle_indices(mesh, t)
        ind = r[0] if isinstance(r, tuple) else r
        a, b, c = (ind.x, ind.y, ind.z) if hasattr(ind, "x") else (ind.a, ind.b, ind.c)
        out.append((vp(a), vp(b), vp(c)))
    return out

def normal(t):
    u = [t[1][i]-t[0][i] for i in range(3)]
    v = [t[2][i]-t[0][i] for i in range(3)]
    c = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    l = math.sqrt(sum(x*x for x in c)) or 1
    return tuple(round(x/l) for x in c)

print("=== INICIO6 ===")
try:
    ot = tris(world_mesh("BLK_L2_Wall_Outer"))
    print("OUTER total", len(ot))
    near = 0
    for t in ot:
        xs = [p[0] for p in t]; ys = [p[1] for p in t]
        if max(xs) >= 300 and min(xs) <= 600 and max(ys) >= -1400 and min(ys) <= -1100:
            near += 1
            print("O n=%s %s" % (normal(t), t))
    print("OUTER cerca de la union:", near)
    wt = tris(world_mesh("BLK_L2_Wall_01"))
    print("WALL01 total", len(wt))
    for t in wt:
        print("W n=%s %s" % (normal(t), t))
except Exception:
    print(traceback.format_exc())
print("=== FIN6 ===")

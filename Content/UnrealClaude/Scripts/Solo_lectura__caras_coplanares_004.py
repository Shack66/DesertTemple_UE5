"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Detecta caras coplanares solapadas entre BLK_L2_Wall_Outer y Wall_01/02/06 (causa del z-fighting), agrupadas por plano, y mueve la camara del viewport al triangulo (solo vista). No crea assets ni modifica actores.
 */
"""
import unreal, traceback, math

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Xf = unreal.GeometryScript_MeshTransforms
GS_Q = unreal.GeometryScript_MeshQueries

names = ["BLK_L2_Wall_Outer", "BLK_L2_Wall_01", "BLK_L2_Wall_02", "BLK_L2_Wall_06"]
actors = {}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in names:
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

def tri_list(mesh):
    """Devuelve lista de (p0,p1,p2) en mundo."""
    n = first(GS_Q.get_num_triangle_i_ds(mesh))
    vcache = {}
    def vp(v):
        if v not in vcache:
            p = first(GS_Q.get_vertex_position(mesh, v))
            vcache[v] = (p.x, p.y, p.z)
        return vcache[v]
    tris = []
    for t in range(n):
        try:
            r = GS_Q.get_triangle_indices(mesh, t)
            ind = r[0] if isinstance(r, tuple) else r
            ok = r[1] if isinstance(r, tuple) and len(r) > 1 else True
            if not ok:
                continue
            a, b, c = (ind.x, ind.y, ind.z) if hasattr(ind, "x") else (ind.a, ind.b, ind.c)
            tris.append((vp(a), vp(b), vp(c)))
        except Exception:
            continue
    return tris

def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def norm(a):
    l = math.sqrt(dot(a, a))
    return (a[0]/l, a[1]/l, a[2]/l) if l > 1e-9 else None

def info(tri):
    n = norm(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))
    if n is None:
        return None
    d = dot(n, tri[0])
    mn = tuple(min(p[i] for p in tri) for i in range(3))
    mx = tuple(max(p[i] for p in tri) for i in range(3))
    return (n, d, mn, mx)

print("=== INICIO4 ===")
try:
    outer_tris = [i for i in (info(t) for t in tri_list(world_mesh("BLK_L2_Wall_Outer"))) if i]
    print("Outer triangulos validos:", len(outer_tris))
    for w in names[1:]:
        wt = [i for i in (info(t) for t in tri_list(world_mesh(w))) if i]
        print("==", w, "triangulos:", len(wt))
        groups = {}
        for (n2, d2, mn2, mx2) in wt:
            for (n1, d1, mn1, mx1) in outer_tris:
                dp = dot(n1, n2)
                if abs(dp) < 0.9995:
                    continue
                dd = d1 - d2 if dp > 0 else d1 + d2
                if abs(dd) > 0.5:
                    continue
                # solape de cajas en el plano (ignora el eje dominante de la normal)
                ax = max(range(3), key=lambda i: abs(n2[i]))
                ov = []
                for i in range(3):
                    if i == ax:
                        continue
                    ov.append(min(mx1[i], mx2[i]) - max(mn1[i], mn2[i]))
                if min(ov) <= 0.5:
                    continue
                key = (round(n2[0]), round(n2[1]), round(n2[2]), round(d2 if dp > 0 else -d2 if False else d2))
                g = groups.setdefault(key, [0, 0.0, [1e9]*3, [-1e9]*3, "misma dir" if dp > 0 else "dir opuesta"])
                g[0] += 1
                g[1] += ov[0]*ov[1]
                for i in range(3):
                    g[2][i] = min(g[2][i], max(mn1[i], mn2[i]))
                    g[3][i] = max(g[3][i], min(mx1[i], mx2[i]))
        if not groups:
            print("   sin caras coplanares solapadas")
        for key, g in sorted(groups.items(), key=lambda kv: -kv[1][1])[:8]:
            print("   plano n=%s d=%s | pares=%d | area aprox (cota sup.)=%.0f | %s | zona min=%s max=%s" % (
                key[:3], key[3], g[0], g[1], g[4],
                tuple(round(v) for v in g[2]), tuple(round(v) for v in g[3])))
except Exception:
    print(traceback.format_exc())

# camara del viewport al triangulo (solo vista)
try:
    cam_loc = unreal.Vector(900, -1800, 2100)
    cam_rot = unreal.Rotator(roll=0, pitch=-22, yaw=131)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(cam_loc, cam_rot)
    print("camara movida a", cam_loc, cam_rot)
except Exception:
    print(traceback.format_exc())
print("=== FIN4 ===")

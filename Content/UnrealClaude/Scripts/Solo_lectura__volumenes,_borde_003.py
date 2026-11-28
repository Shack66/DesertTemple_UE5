"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Mide volumen/area y bordes abiertos de Outer y muros (espacio mundo), y comprueba que vol(Outer-muro) = vol(Outer) - vol(Outer∩muro). Todo en memoria, sin assets ni cambios en actores.
 */
"""
import unreal, traceback

GS_Assets = unreal.GeometryScript_AssetUtils
GS_Bool = unreal.GeometryScript_MeshBooleans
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

def va(mesh):
    try:
        r = GS_Q.get_mesh_volume_area(mesh)
        return tuple(r)
    except Exception as e:
        return "err " + str(e)

def probe(mesh):
    out = {}
    for fname in ["get_num_triangle_ids", "get_num_open_border_edges", "get_num_open_borders", "get_num_vertex_ids", "get_is_closed_mesh", "get_is_closed"]:
        f = getattr(GS_Q, fname, None)
        if f is None:
            continue
        try:
            out[fname] = f(mesh)
        except Exception as e:
            out[fname] = "err " + str(e)
    return out

def run_bool(op, a_label, b_label):
    a = world_mesh(a_label)
    b = world_mesh(b_label)
    ident = unreal.Transform()
    r = GS_Bool.apply_mesh_boolean(a, ident, b, ident, op, unreal.GeometryScriptMeshBooleanOptions())
    return a, r

print("=== INICIO3 ===")
print("funciones MeshQueries utiles:", [n for n in dir(GS_Q) if any(k in n for k in ("border", "open", "closed", "triangle", "volume", "boundary", "vertex_id"))])
try:
    meshes = {}
    for n in names:
        m = world_mesh(n)
        meshes[n] = m
        print("MALLA", n, "vol/area:", va(m), "sonda:", probe(m))
    vo = va(meshes["BLK_L2_Wall_Outer"])
    for n in names[1:]:
        try:
            inter, r1 = run_bool(unreal.GeometryScriptBooleanOperation.INTERSECTION, "BLK_L2_Wall_Outer", n)
            sub, r2 = run_bool(unreal.GeometryScriptBooleanOperation.SUBTRACT, "BLK_L2_Wall_Outer", n)
            vi = va(inter)
            vs = va(sub)
            print("PAR Outer vs", n)
            print("   Outer      vol/area:", vo)
            print("   Outer∩muro vol/area:", vi, "sonda:", probe(inter))
            print("   Outer-muro vol/area:", vs, "sonda:", probe(sub))
            try:
                print("   coherencia (primer valor): Outer - (Outer∩muro) =", vo[0] - vi[0], "| Outer-muro =", vs[0])
            except Exception as e:
                print("   no se pudo calcular coherencia:", e)
        except Exception:
            print("ERROR en", n)
            print(traceback.format_exc())
except Exception:
    print(traceback.format_exc())
print("=== FIN3 ===")

"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Con Geometry Script calcula en memoria la interseccion Outer vs Wall_01/02/06 (mallas en espacio mundo) y reporta volumen, triangulos y bounds. No crea assets ni modifica actores.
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

def describe(mesh):
    out = {}
    try:
        out["tris"] = GS_Q.get_triangle_count(mesh)
    except Exception as e:
        out["tris"] = "err " + str(e)
    try:
        r = GS_Q.get_mesh_volume_area(mesh)
        out["volume_area"] = str(r)
    except Exception as e:
        out["volume_area"] = "err " + str(e)
    try:
        r = GS_Q.get_mesh_bounding_box(mesh)
        box = r[0] if isinstance(r, tuple) else r
        out["bbox"] = "min %s max %s" % (box.min, box.max)
    except Exception as e:
        out["bbox"] = "err " + str(e)
    return out

print("=== INICIO2 ===")
try:
    for n in names[1:]:
        try:
            outer = world_mesh("BLK_L2_Wall_Outer")
            wall = world_mesh(n)
            ident = unreal.Transform()
            bopts = unreal.GeometryScriptMeshBooleanOptions()
            GS_Bool.apply_mesh_boolean(outer, ident, wall, ident,
                                       unreal.GeometryScriptBooleanOperation.INTERSECTION, bopts)
            d = describe(outer)
            print("INTERSECCION Outer ∩", n, "->", d)
        except Exception:
            print("ERROR en", n)
            print(traceback.format_exc())
except Exception:
    print(traceback.format_exc())
print("=== FIN2 ===")

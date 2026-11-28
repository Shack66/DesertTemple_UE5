# @UnrealClaude Script
# @Description: Prueba SOLO EN MEMORIA. Copia la malla de BLK_L2_Floor a una DynamicMesh, le une una caja que rellena el hueco entre Y=250 y Y=750, e imprime los resultados y la documentacion de las funciones usadas. No crea assets, no modifica actores ni el nivel.
import unreal

def doc(fn):
    try:
        print("DOC", fn.__name__ if hasattr(fn, "__name__") else fn, "::", (fn.__doc__ or "").strip().replace("\n", " ")[:420])
    except Exception as e:
        print("DOC error", e)

fl = None
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == "BLK_L2_Floor":
        fl = a
comp = fl.get_component_by_class(unreal.StaticMeshComponent)
sm = comp.static_mesh
print("MALLA_ORIGINAL", sm.get_path_name())
try:
    bs = sm.get_editor_property("body_setup")
    print("COLISION trace_flag =", bs.get_editor_property("collision_trace_flag"))
except Exception as e:
    print("COLISION error", e)
try:
    print("MATERIALES", [str(m.material_interface.get_path_name()) if m.material_interface else None for m in sm.static_materials])
except Exception as e:
    print("MATERIALES error", e)

print("--- docs ---")
doc(unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh)
doc(unreal.GeometryScript_MeshBooleans.apply_mesh_boolean)
doc(unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh)
prim = sorted(n for n in dir(unreal) if n.startswith("GeometryScript_") and "Primitive" in n)
print("PRIMITIVAS", prim)
for n in prim:
    cls = getattr(unreal, n)
    if hasattr(cls, "append_box"):
        doc(cls.append_box)
print("LOD/Options", [n for n in dir(unreal) if n in ("GeometryScriptMeshReadLOD", "GeometryScriptLODType", "GeometryScriptPrimitiveOptions", "GeometryScriptPrimitiveOriginMode", "GeometryScriptMeshBooleanOptions")])

print("--- prueba en memoria ---")
try:
    dm = unreal.DynamicMesh()
except Exception as e:
    print("DynamicMesh() fallo:", e)
    dm = unreal.new_object(unreal.DynamicMesh, outer=unreal.get_transient_package())
try:
    lod = unreal.GeometryScriptMeshReadLOD(unreal.GeometryScriptLODType.MAX_AVAILABLE, 0)
    dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
    print("COPIA outcome:", outcome)
except Exception as e:
    print("COPIA error:", e)
print("=== FIN4 ===")

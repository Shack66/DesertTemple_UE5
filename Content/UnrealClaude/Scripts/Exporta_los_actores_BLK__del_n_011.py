"""
/** @UnrealClaude Script
 * @Description: Exporta a FBX (1 uu = 1 cm) todos los actores con etiqueta BLK_ del nivel abierto a C:/UE/Export/Blockout_B.fbx. Cambia la seleccion temporalmente y la restaura. No modifica actores ni assets.
 */
"""
import unreal, traceback

OUT = "C:/UE/Export/Blockout_B.fbx"

print("=== INICIO10 ===")
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = ues.get_editor_world()
    print("mundo:", world.get_name())
    prev = list(eas.get_selected_level_actors())
    blk = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("BLK_")]
    print("actores BLK_:", len(blk))
    nonmesh = [a.get_actor_label() for a in blk if not isinstance(a, unreal.StaticMeshActor)]
    print("BLK_ que no son StaticMeshActor:", nonmesh)
    eas.set_selected_level_actors(blk)

    task = unreal.AssetExportTask()
    task.object = world
    task.filename = OUT
    task.automated = True
    task.prompt = False
    task.replace_identical = True
    task.selected = True
    task.write_empty_files = False
    task.options = unreal.FbxExportOption()
    ok = unreal.Exporter.run_asset_export_task(task)
    print("export resultado:", ok)

    eas.set_selected_level_actors(prev)
    print("seleccion restaurada:", len(prev))
except Exception:
    print(traceback.format_exc())
print("=== FIN10 ===")

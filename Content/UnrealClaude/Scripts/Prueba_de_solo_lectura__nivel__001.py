# @UnrealClaude Script
# @Description: Prueba de solo lectura. Imprime el nivel abierto, la version de Python y si Geometry Script (booleanos) esta disponible. No modifica nada.
import sys
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("Nivel abierto:", world.get_name() if world else None)
print("Python:", sys.version.split()[0])

nombres = [
    "GeometryScriptLibrary_MeshBooleanFunctions",
    "GeometryScriptLibrary_StaticMeshFunctions",
    "GeometryScriptLibrary_MeshPrimitiveFunctions",
    "DynamicMeshActor",
]
for n in nombres:
    print(n, "->", "DISPONIBLE" if hasattr(unreal, n) else "NO encontrado")

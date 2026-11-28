# @UnrealClaude Script
# @Description: Mueve solo la camara del viewport del editor para mirar el piso L2 desde arriba. Imprime la camara original para restaurarla. No modifica actores ni el nivel.
import unreal

loc, rot = unreal.EditorLevelLibrary.get_level_viewport_camera_info()
print("CAMARA_ORIGINAL loc=(%.2f,%.2f,%.2f) rot=(pitch=%.4f,yaw=%.4f,roll=%.4f)" % (loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll))

nueva_loc = unreal.Vector(-1050.0, 250.0, 3600.0)
nueva_rot = unreal.Rotator(roll=0.0, pitch=-90.0, yaw=90.0)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(nueva_loc, nueva_rot)
print("CAMARA_MOVIDA_ARRIBA")

"""
/** @UnrealClaude Script
 * @Description: Solo lectura. Lista malla, escala, colision y bounds de BLK_L2_Wall_* y calcula solapes AABB contra Wall_Outer. No modifica nada.
 */
"""
import unreal

names = ["BLK_L2_Wall_Outer", "BLK_L2_Wall_01", "BLK_L2_Wall_02", "BLK_L2_Wall_06"]
found = {}
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in names:
        found[lab] = a

print("=== INICIO1 ===")
info = {}
for n in names:
    a = found.get(n)
    if a is None:
        print(n, "NO ENCONTRADO")
        continue
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    mesh = comp.static_mesh if comp else None
    mpath = mesh.get_path_name() if mesh else None
    flag = None
    try:
        bs = mesh.get_editor_property("body_setup")
        flag = str(bs.get_editor_property("collision_trace_flag"))
    except Exception as e:
        flag = "err: " + str(e)
    origin, ext = a.get_actor_bounds(False)
    mn = (origin.x - ext.x, origin.y - ext.y, origin.z - ext.z)
    mx = (origin.x + ext.x, origin.y + ext.y, origin.z + ext.z)
    info[n] = (mn, mx)
    print(n, "| mesh:", mpath, "| collision:", flag)
    print("   bounds min", tuple(round(v, 1) for v in mn), "max", tuple(round(v, 1) for v in mx))

def overlap(a, b):
    d = []
    for i in range(3):
        lo = max(a[0][i], b[0][i])
        hi = min(a[1][i], b[1][i])
        d.append(max(0.0, hi - lo))
    return d

if "BLK_L2_Wall_Outer" in info:
    for n in names[1:]:
        if n in info:
            d = overlap(info["BLK_L2_Wall_Outer"], info[n])
            vol = d[0] * d[1] * d[2]
            print("SOLAPE AABB Outer vs", n, "dx,dy,dz =", tuple(round(v, 1) for v in d), "vol =", round(vol, 1))
print("=== FIN1 ===")

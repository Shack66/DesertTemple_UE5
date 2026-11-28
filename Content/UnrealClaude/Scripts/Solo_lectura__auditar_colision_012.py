# @UnrealClaude Script
# @Description: Solo lectura. Audita la colision (trace flag, formas simples, perfil de colision) de los actores del piso 2 (Z>=1100, o con L2/P2 en la etiqueta) y de las escaleras, agrupando los repetidos, y lista las funciones de normales de Geometry Script con su documentacion. No modifica nada.
import unreal

actores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
filas = {}
detalle = []
for a in actores:
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    label = a.get_actor_label()
    origin, extent = a.get_actor_bounds(False)
    es_piso2 = origin.z >= 1100 or any(k in label for k in ("L2", "P2", "Stairs"))
    if not es_piso2:
        continue
    comp = a.get_component_by_class(unreal.StaticMeshComponent)
    sm = comp.static_mesh if comp else None
    if not sm:
        detalle.append((label, "SIN MALLA"))
        continue
    try:
        bs = sm.get_editor_property("body_setup")
        flag = str(bs.get_editor_property("collision_trace_flag")).split(".")[-1].split(":")[0]
        agg = bs.get_editor_property("agg_geom")
        formas = "box=%d convex=%d sphere=%d" % (len(agg.get_editor_property("box_elems")), len(agg.get_editor_property("convex_elems")), len(agg.get_editor_property("sphere_elems")))
    except Exception as e:
        flag, formas = "ERR", str(e)[:60]
    try:
        perfil = str(comp.get_collision_profile_name())
        enabled = str(comp.get_collision_enabled()).split(".")[-1].split(":")[0]
    except Exception as e:
        perfil, enabled = "ERR", str(e)[:40]
    clave = (sm.get_path_name(), flag, formas, perfil, enabled)
    filas.setdefault(clave, []).append(label)

print("=== AUDITORIA COLISION PISO 2 ===")
for clave, labels in sorted(filas.items(), key=lambda kv: kv[0][0]):
    ejemplo = ", ".join(labels[:4]) + (" ... (+%d)" % (len(labels) - 4) if len(labels) > 4 else "")
    print("[%d] mesh=%s | trace=%s | %s | perfil=%s | enabled=%s | actores: %s" % (len(labels), clave[0].split("/")[-1], clave[1], clave[2], clave[3], clave[4], ejemplo))
for d in detalle:
    print("DETALLE", d)

print("=== FUNCIONES DE NORMALES ===")
for n in dir(unreal):
    if n.startswith("GeometryScript_"):
        cls = getattr(unreal, n)
        fns = [f for f in dir(cls) if "normal" in f.lower() and not f.startswith("_")]
        if fns:
            print(n, "->", fns)
            for f in fns:
                if f in ("recompute_normals", "set_per_vertex_normals", "compute_split_normals", "compute_split_normals_from_poly_groups", "compute_mesh_normals"):
                    d = (getattr(cls, f).__doc__ or "").strip().replace("\n", " ")
                    print("  DOC", f, "::", d[:380])
print("=== FIN10 ===")

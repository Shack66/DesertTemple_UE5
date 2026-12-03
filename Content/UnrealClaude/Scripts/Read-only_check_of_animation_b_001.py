/** @UnrealClaude Script
 * @Description: Read-only. Compute component-space positions of a few Link bones from A_Link_Idle to verify FBX animation data against Blender. */
import unreal
anim = unreal.load_asset('/Game/Characters/Link_Clean/Anims/A_Link_Idle')
print("anim:", anim, "frames:", anim.get_editor_property('number_of_sampled_frames') if anim else None, "len:", anim.get_editor_property('sequence_length') if anim else None)
spine = ['root','root_x','spine_01_x','spine_02_x','spine_03_x','spine_04_x']
chains = {
 'tunicFrt1_L': ['root','root_x','Bip001_tunicBotFrt_L','Bip001_tunicBotFrt1_L'],
 'tunicFrt_L': ['root','root_x','Bip001_tunicBotFrt_L'],
 'head_x': spine+['neck_x','head_x'],
 'ponytail2': spine+['neck_x','head_x','Bip001_Ponytail','Bip001_Ponytail1','Bip001_Ponytail2'],
 'hand_l': spine+['shoulder_l','arm_stretch_l','forearm_stretch_l','hand_l'],
 'foot_l': ['root','root_x','thigh_stretch_l','leg_stretch_l','foot_l'],
}
def comp(chain, t):
    c = None
    for n in chain:
        lt = unreal.AnimationLibrary.get_bone_pose_for_time(anim, n, t, False)
        c = lt if c is None else unreal.MathLibrary.compose_transforms(lt, c)
    return c.translation
for f in (1, 50, 98, 120):
    t = (f-1)/24.0
    for k, ch in chains.items():
        try:
            p = comp(ch, t)
            print("f%d %s x=%.2f y=%.2f z=%.2f" % (f, k, p.x, p.y, p.z))
        except Exception as e:
            print("f%d %s ERR %s" % (f, k, e))
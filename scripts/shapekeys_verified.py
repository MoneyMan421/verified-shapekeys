"""Verified Shapekeys — create the ARKit 52 facial shape keys and the 15
visemes for a Blender character head, with drivers, NON-DESTRUCTIVELY.

Improvement over the reference design (el4cteo/blender-facial-shapekeys, MIT):
this version never rebuilds or renames an existing key. A key that is already
present is reported as present and left untouched; only missing keys are
created. Verification is a separate script (check_shapekeys.py) so the claim
"52 + 15, spelled exactly" is measured, not asserted.

Keys are created EMPTY (no deformation) — sculpting stays with the artist.
Drivers: one scripted driver per ARKit key, driven by a custom property on
the head object named "ARKit <name>". Viseme keys are created without drivers.

CLI:
  blender -b f.blend -P shapekeys_verified.py -- --objects Head \
      [--visemes|--no-visemes] [--drivers|--no-drivers] [--remove] [--save out.blend]
MCP / console:
  import shapekeys_verified as s; print(s.run(objects=["Head"]))
"""

import json
import sys

import bpy

ARKIT = [
    "browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft",
    "browOuterUpRight",
    "cheekPuff", "cheekSquintLeft", "cheekSquintRight",
    "eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "eyeLookDownRight",
    "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight",
    "eyeLookUpLeft", "eyeLookUpRight", "eyeSquintLeft", "eyeSquintRight",
    "eyeWideLeft", "eyeWideRight",
    "jawForward", "jawLeft", "jawOpen", "jawRight",
    "mouthClose", "mouthDimpleLeft", "mouthDimpleRight", "mouthFrownLeft",
    "mouthFrownRight", "mouthFunnel", "mouthLeft", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight", "mouthPucker",
    "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower",
    "mouthShrugUpper", "mouthSmileLeft", "mouthSmileRight",
    "mouthStretchLeft", "mouthStretchRight", "mouthUpperUpLeft",
    "mouthUpperUpRight",
    "noseSneerLeft", "noseSneerRight",
    "tongueOut",
]

VISEMES = [
    "viseme_sil", "viseme_PP", "viseme_FF", "viseme_TH", "viseme_DD",
    "viseme_kk", "viseme_CH", "viseme_SS", "viseme_nn", "viseme_RR",
    "viseme_aa", "viseme_E", "viseme_I", "viseme_O", "viseme_U",
]

DRIVER_PROP_PREFIX = "ARKit "


def _mesh_objects(objects):
    if objects:
        found = [bpy.data.objects[name] for name in objects
                 if name in bpy.data.objects]
    else:
        found = [obj for obj in bpy.context.selected_objects]
    return [obj for obj in found if obj.type == "MESH"]


def _ensure_drivers(obj, names):
    """One scripted driver per ARKit key, from the object's custom property
    "ARKit <name>". Existing drivers are left untouched."""
    added = []
    if not obj.data.shape_keys:
        return added
    key_blocks = obj.data.shape_keys.key_blocks
    anim = obj.data.shape_keys.animation_data
    existing_paths = set()
    if anim and anim.drivers:
        existing_paths = {drv.data_path for drv in anim.drivers}
    for name in names:
        prop = DRIVER_PROP_PREFIX + name
        if prop not in obj:
            obj[prop] = 0.0
        path = 'key_blocks["%s"].value' % name
        if path in existing_paths:
            continue
        kb = key_blocks[name]
        fcurve = kb.driver_add("value")
        drv = fcurve.driver
        drv.type = "SCRIPTED"
        drv.expression = "var"
        var = drv.variables.new()
        var.name = "var"
        var.type = "SINGLE_PROP"
        var.targets[0].id = obj
        var.targets[0].data_path = '["%s"]' % prop
        added.append(name)
    return added


def _create(obj, visemes, drivers):
    created, present = [], []
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis", from_mix=False)
        created.append("Basis")
    key_blocks = obj.data.shape_keys.key_blocks
    wanted = list(ARKIT) + (list(VISEMES) if visemes else [])
    for name in wanted:
        if name in key_blocks:
            present.append(name)
            continue
        kb = obj.shape_key_add(name=name, from_mix=False)
        kb.value = 0.0
        kb.slider_min = 0.0
        kb.slider_max = 1.0
        kb.interpolation = "KEY_CATMULL_ROM"
        created.append(name)
    drivers_added = _ensure_drivers(obj, ARKIT) if drivers else []
    return {"object": obj.name, "created": created, "present": present,
            "drivers_added": drivers_added}


def _remove(obj):
    removed = []
    if not obj.data.shape_keys:
        return {"object": obj.name, "removed": removed}
    key_blocks = obj.data.shape_keys.key_blocks
    wanted = list(ARKIT) + list(VISEMES)
    for name in wanted:
        if name in key_blocks:
            obj.shape_key_remove(key_blocks[name])
            removed.append(name)
    for name in ARKIT:
        prop = DRIVER_PROP_PREFIX + name
        if prop in obj:
            del obj[prop]
    if obj.data.shape_keys and len(obj.data.shape_keys.key_blocks) == 1:
        basis = obj.data.shape_keys.key_blocks[0]
        obj.shape_key_remove(basis)
        removed.append("Basis")
    return {"object": obj.name, "removed": removed}


def run(objects=None, visemes=True, drivers=True, remove=False, **_):
    targets = _mesh_objects(objects)
    if not targets:
        raise ValueError("no mesh objects to work on")
    results = []
    for obj in targets:
        if remove:
            results.append(_remove(obj))
        else:
            results.append(_create(obj, visemes, drivers))
    return {"action": "remove" if remove else "create", "results": results}


def _cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    objects, visemes, drivers, remove, save = [], True, True, False, None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--objects":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"):
                objects.append(argv[i])
                i += 1
            continue
        if arg == "--no-visemes":
            visemes = False
        elif arg == "--visemes":
            visemes = True
        elif arg == "--no-drivers":
            drivers = False
        elif arg == "--drivers":
            drivers = True
        elif arg == "--remove":
            remove = True
        elif arg == "--save":
            i += 1
            save = argv[i]
        i += 1
    result = run(objects=objects or None, visemes=visemes,
                 drivers=drivers, remove=remove)
    print("SHAPEKEYS_RESULT " + json.dumps(result))
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=save)


if __name__ == "__main__":
    _cli()

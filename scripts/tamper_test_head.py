"""Tamper with a keyed test head to prove the checker can FAIL:
  - rename eyeBlinkLeft -> eyeBlinkLft (one spec name gone, one extra key)
  - delete tongueOut (one spec key missing)
  - set mouthSmileLeft slider_max to 0.5 (slider range off spec)
The checker must report all three. CLI:
  blender -b keyed.blend -P tamper_test_head.py -- --save tampered.blend
"""

import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    save = argv[argv.index("--save") + 1] if "--save" in argv else None
    head = bpy.data.objects["Head"]
    keys = head.data.shape_keys.key_blocks
    keys["eyeBlinkLeft"].name = "eyeBlinkLft"
    head.shape_key_remove(keys["tongueOut"])
    keys["mouthSmileLeft"].slider_max = 0.5
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=save)
    print("TAMPER_DONE")


if __name__ == "__main__":
    main()

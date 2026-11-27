"""Build the proof fixture: a clean .blend holding one UV sphere named
"Head" and nothing else. CLI:
  blender -b --factory-startup -P make_test_head.py -- --out test-head.blend
"""

import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[argv.index("--out") + 1] if "--out" in argv else "test-head.blend"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=1.0, location=(0, 0, 0))
    head = bpy.context.active_object
    head.name = "Head"
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("TEST_HEAD_SAVED " + out)


if __name__ == "__main__":
    main()

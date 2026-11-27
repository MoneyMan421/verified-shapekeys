"""Check Shapekeys — verify a head's shape keys against the locked spec.

For each named mesh object this checker measures, from the .blend itself:
  - Basis present
  - every ARKit 52 name present, spelled exactly (byte-for-byte)
  - every one of the 15 viseme names present, spelled exactly
  - slider range 0.0-1.0 and value 0.0 on every expected key
  - one driver per ARKit key, driven by the object's "ARKit <name>" property
  - unexpected extra keys are reported as NOTED, not failed (a production
    head may carry keys of its own; missing or wrong spec keys are the fail)

Prints one line:  CHECK_RESULT {json}
The JSON carries the verdict and every measured figure. Exit status is
reported in the JSON ("verdict": "PASS" | "FAIL"); the calling harness
reads the line, because Blender does not reliably propagate script exits.

CLI:
  blender -b f.blend -P check_shapekeys.py -- --objects Head [--out check.json]
"""

import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapekeys_verified import ARKIT, VISEMES, DRIVER_PROP_PREFIX


def check_object(obj, expect_visemes=True):
    failures = []
    notes = []
    keys = {}
    if obj.data.shape_keys:
        keys = {kb.name: kb for kb in obj.data.shape_keys.key_blocks}
    if "Basis" not in keys:
        failures.append("Basis missing")
    expected = list(ARKIT) + (list(VISEMES) if expect_visemes else [])
    missing = [name for name in expected if name not in keys]
    for name in missing:
        failures.append("missing key: %s" % name)
    bad_slider = []
    bad_value = []
    for name in expected:
        kb = keys.get(name)
        if kb is None:
            continue
        if kb.slider_min != 0.0 or kb.slider_max != 1.0:
            bad_slider.append(name)
        if kb.value != 0.0:
            bad_value.append(name)
    for name in bad_slider:
        failures.append("slider range not 0.0-1.0: %s" % name)
    for name in bad_value:
        failures.append("value not 0.0: %s" % name)
    extras = sorted(set(keys) - set(expected) - {"Basis"})
    for name in extras:
        notes.append("extra key noted: %s" % name)

    drivers_found = 0
    driver_missing = []
    anim = obj.data.shape_keys.animation_data if obj.data.shape_keys else None
    driver_paths = {}
    if anim and anim.drivers:
        for drv in anim.drivers:
            driver_paths[drv.data_path] = drv
    for name in ARKIT:
        path = 'key_blocks["%s"].value' % name
        drv = driver_paths.get(path)
        ok = False
        if drv is not None:
            for var in drv.driver.variables:
                for target in var.targets:
                    if target.data_path == '["%s"]' % (DRIVER_PROP_PREFIX + name):
                        ok = True
        if ok:
            drivers_found += 1
        else:
            driver_missing.append(name)
    for name in driver_missing:
        failures.append("driver missing or mis-targeted: %s" % name)

    return {
        "object": obj.name,
        "total_keys": len(keys),
        "arkit_expected": len(ARKIT),
        "arkit_present": sum(1 for n in ARKIT if n in keys),
        "visemes_expected": len(VISEMES) if expect_visemes else 0,
        "visemes_present": sum(1 for n in VISEMES if n in keys)
        if expect_visemes else 0,
        "drivers_expected": len(ARKIT),
        "drivers_present": drivers_found,
        "failures": failures,
        "notes": notes,
        "verdict": "FAIL" if failures else "PASS",
    }


def run(objects=None, expect_visemes=True):
    if objects:
        targets = [bpy.data.objects[n] for n in objects
                   if n in bpy.data.objects]
    else:
        targets = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    targets = [o for o in targets if o.type == "MESH"]
    results = [check_object(o, expect_visemes) for o in targets]
    verdict = "PASS" if results and all(
        r["verdict"] == "PASS" for r in results) else "FAIL"
    return {"verdict": verdict, "results": results}


def _cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    objects, out = [], None
    i = 0
    while i < len(argv):
        if argv[i] == "--objects":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"):
                objects.append(argv[i])
                i += 1
            continue
        if argv[i] == "--out":
            i += 1
            out = argv[i]
        i += 1
    result = run(objects=objects or None)
    print("CHECK_RESULT " + json.dumps(result))
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)


if __name__ == "__main__":
    _cli()

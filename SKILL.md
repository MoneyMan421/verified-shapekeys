---
name: verified-shapekeys
description: "Create the ARKit 52 facial shape keys and 15 visemes for a Blender character head — then verify them. Use whenever a face needs shape keys, blendshapes, a facial rig, or lip sync (visemes) in Blender, and whenever an existing head's keys need checking against the spec. The creation call is non-destructive and the checker measures the result: counts, exact spellings, slider ranges, drivers."
---

# Verified Shapekeys

By Collin. A measurement record, not a warranty.

One call creates the facial shape-key scaffolding for a Blender character
head; a second call **checks what is actually in the file** — every name,
counted and spelled, before anyone trusts it.

## What it creates

- **Basis** first, then the **ARKit 52** — the canonical Apple ARKit names
  (browDownLeft … tongueOut). The list of record lives in
  `scripts/shapekeys_verified.py`; the checker enforces the same list, so
  the spec and the test can never drift apart.
- The **15 visemes**: viseme_sil, viseme_PP, viseme_FF, viseme_TH,
  viseme_DD, viseme_kk, viseme_CH, viseme_SS, viseme_nn, viseme_RR,
  viseme_aa, viseme_E, viseme_I, viseme_O, viseme_U.
- Every key **empty** (no deformation — sculpting stays with the artist),
  value 0.0, slider range 0.0–1.0, interpolation Catmull-Rom.
- One scripted **driver** per ARKit key, driven by a custom property on the
  head object named `ARKit <name>`. Viseme keys are created without drivers.

## The two improvements over the reference design

This skill builds on the design of el4cteo/blender-facial-shapekeys
(MIT, © 2026 El4cteo) and fixes the two things that design leaves open:

1. **Non-destructive.** The reference rebuilds on re-run. This version
   never rebuilds, renames, or deletes an existing key: a key that is
   present is reported as present and left untouched; only missing keys
   are created. Re-running is safe on a head that already carries work.
2. **Verified.** Creation is a claim; the checker is the measurement.
   `scripts/check_shapekeys.py` opens the .blend and reports, per object:
   Basis present; ARKit present out of 52; visemes present out of 15;
   drivers present out of 52; every slider at 0.0–1.0; every value at 0.0;
   each failure named. Extra keys a production head carries are reported
   as *noted*, not failed — missing or off-spec keys are the failure.

## Run it

```
blender -b f.blend -P scripts/shapekeys_verified.py -- --objects Head [--save out.blend]
blender -b out.blend -P scripts/check_shapekeys.py   -- --objects Head [--out check.json]
```

Options: `--no-visemes`, `--no-drivers`, and `--remove` (removes only this
skill's keys, drivers, and `ARKit *` properties; a Basis shared with other
keys is left in place). From a console or MCP session:
`import shapekeys_verified as s; s.run(objects=["Head"])`.

## Proof — run 001, 2026-11-27

Measured on Blender **4.2.9 LTS** against a clean test head (UV sphere,
no keys). Full record: `records/run-001/`.

| Test | Result |
|---|---|
| Create, then check | **PASS** — 68 keys total (Basis + 52 + 15); ARKit 52/52; visemes 15/15; drivers 52/52; zero failures |
| Re-run create on the keyed file | created **0** new keys; check **PASS**; total still 68 — non-destructive, proven |
| Tampered file (eyeBlinkLeft renamed, tongueOut deleted, mouthSmileLeft slider capped at 0.5) | **FAIL**, naming all of it: missing eyeBlinkLeft, missing tongueOut, slider range on mouthSmileLeft, its driver missing; the renamed key noted as extra |
| `--remove` | 0 keys, 0 drivers, 0 properties of this skill remain |

## Compatibility

| Blender | Status |
|---|---|
| 4.2.9 LTS | **Verified** — run 001 above, on this machine |
| 5.x | Unverified — the scripts use `bpy` only and are expected to run, but no run is on record, so no claim is made |

## Limits

- Keys are created empty. This skill standardises the scaffolding and
  proves it; it does not sculpt, animate, or make a face lip-sync-ready.
- The checker verifies names, counts, ranges, values, and driver targets.
  It does not judge deformation quality — there is no deformation to judge.

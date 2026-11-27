# Run 001 — Verified Shapekeys proof

Date: 2026-11-27. Machine: this VM. Blender 4.2.9 LTS
(/home/hatch/workspace/tools/blender/blender).

## Fixture

`proof/test-head.blend` — one UV sphere named "Head", no shape keys
(sha256 fbb2ad898ba7e9b7758ec16917d5b547700d6d964486c4047151deb93a7c61c0).
Built by `scripts/make_test_head.py` from factory-empty settings.

## Steps and measured results

1. **Create** (`shapekeys_verified.py --objects Head`) on the fixture.
   Created Basis + 52 ARKit + 15 visemes = 68 keys; 52 drivers added.
   Saved as `proof/test-head-keyed.blend`
   (sha256 e431cd2f24e39d9938d148db16e02aceb64345dc65f93d4958dc61fe20c2b1d0).
2. **Check** (`check_shapekeys.py`) on the keyed file → **PASS**:
   total_keys 68, arkit_present 52/52, visemes_present 15/15,
   drivers_present 52/52, failures [], notes [].
   Raw output: `check-clean.json`.
3. **Re-run create** on the keyed file → created [] (zero new keys),
   present 67 + Basis already there; check again → **PASS**, total_keys
   still 68. Raw output: `check-rerun.json`. Non-destructive, proven.
4. **Tamper** (`tamper_test_head.py`): renamed eyeBlinkLeft to
   eyeBlinkLft, deleted tongueOut, set mouthSmileLeft slider_max 0.5.
   Check → **FAIL** with failures: missing key eyeBlinkLeft; missing key
   tongueOut; slider range not 0.0-1.0 mouthSmileLeft; driver missing or
   mis-targeted eyeBlinkLeft. Note: extra key noted eyeBlinkLft.
   arkit_present 50/52, total_keys 67. Raw output: `check-tampered.json`.
5. **Remove** (`shapekeys_verified.py --remove`) on a copy of the keyed
   file → all 68 keys removed. Check afterwards: total_keys 0,
   arkit_present 0, visemes_present 0, drivers_present 0.
   Raw output: `check-removed.json`.

## Incident

First checker run failed with ModuleNotFoundError: Blender's Python did
not pick up the scripts directory from the environment. Fixed by having
the checker insert its own directory into sys.path. The fix is in the
shipped `check_shapekeys.py`; all results above are from the fixed version.

## Verdict

The skill does what SKILL.md claims, on Blender 4.2.9 LTS: it creates the
full set spelled exactly, it proves it with the checker, it fails loudly
on a tampered file, re-running changes nothing, and remove leaves nothing.

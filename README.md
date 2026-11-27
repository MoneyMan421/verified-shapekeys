# Verified Shapekeys

ARKit 52 facial shape keys and 15 visemes for a Blender character head —
created non-destructively, and **verified name-by-name, count-by-count**.

By Collin. A measurement record, not a warranty.

Most shape-key tools ask you to trust that the right keys landed. This one
checks: a separate checker script opens the .blend and measures what is
actually in it — every name spelled exactly, every count, every slider
range, every driver target — and files the result as a dated Proof Record.

## What you get

- `SKILL.md` — the skill pack (for Claude Code, Cursor, and similar coding
  agents): what it creates, how to run it, its proof, its limits.
- `scripts/shapekeys_verified.py` — the creator. One call: Basis, the
  ARKit 52, the 15 visemes, one driver per ARKit key. **Non-destructive**:
  existing keys are reported and left untouched; only missing keys are
  created. `--remove` takes out only what this skill put in.
- `scripts/check_shapekeys.py` — the checker. PASS/FAIL per object with
  every failure named; extra keys a production head carries are noted,
  not failed.
- `scripts/make_test_head.py` — builds the clean proof fixture.
- `records/run-001/` — the proof: run log, measurements, the checker's raw
  JSON outputs, and Proof Record VSK-001 (Proof Record standard v0.3.0).

## The proof, in one table

Measured on Blender 4.2.9 LTS, 2026-11-27 (full record in
`records/run-001/`):

| Test | Result |
|---|---|
| Create, then check | **PASS** — 68 keys (Basis + 52 + 15); drivers 52/52; zero failures |
| Re-run create | 0 new keys; check PASS; total still 68 |
| Tampered file (one key renamed, one deleted, one slider capped) | **FAIL**, naming all of it |
| `--remove` | 0 of the skill's keys, drivers, or properties remain |

Blender 5.x is **unverified** — the scripts use `bpy` only and are expected
to run, but no run is on record, so no claim is made. Keys are created
empty by design: this standardises and proves the scaffolding; the
sculpting stays with the artist.

## Design credit

The creation design builds on el4cteo/blender-facial-shapekeys (MIT,
© 2026 El4cteo). The non-destructive re-run behaviour and the verification
layer are this repo's additions.

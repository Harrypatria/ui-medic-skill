## Shape
<!-- One of: SKILL.md edit · schema change · script change · docs/template change. -->

## What changed
<!-- Short summary. What file or files, and why. -->

## Evidence
```text
# Paste the full output of:
python scripts/validate.py
```

## Checklist
- [ ] `python scripts/validate.py` exits `0` (output pasted above).
- [ ] If a schema changed: an example under `examples/` validates against the new schema.
- [ ] If a subskill changed: `name` matches directory, no `Use for:` stub, `Workflow` names real evidence.
- [ ] If a script changed: Python 3.11 stdlib unless the dep is already in `scripts/requirements.txt`.
- [ ] `CHANGELOG.md` `## Unreleased` has a one-line entry.
- [ ] `KNOWN-LIMITATIONS.md` reflects reality after this change.
- [ ] No unrelated reformatting.

# Inventory

Read the code for a named product area and write its Requirements Inventory (`docs/agents/design-inventory/<area>.md`). Needs no Paper link, Spec, tracker config, or Gate (starts without `open-paper-file`). If the area boundary is unclear, ask once naming candidate routes/modules with a recommendation.

## Steps

1. **Fix boundary & revision:** name owned routes, screens, and shared hosts plus the inspected commit/revision. On a refresh of an existing file, preserve every ID, re-inspect rows whose code changed since the recorded revision, add new rows, and mark removed behavior `Absent at <revision>` for the user to decide.
2. **Walk every entry point in the boundary:** cover navigation/direct links, each role, screen actions, validation, empty/loading/error states, recovery/return paths, and side effects (persistence, notifications, downstream events). Follow shared components into every host inside the boundary. Use tests/prior specs as supporting evidence.
3. **Write `docs/agents/design-inventory/<area>.md`** (under the Manifest Root) with header (area, boundary, revision, date), table, `Unscanned`, and `Open questions`, then validate with `python3 scripts/paper_validate.py inventory <file>`:

| ID | Requirement | Kind | Evidence | Status |
| --- | --- | --- | --- | --- |
| R-12 | Role + entry point + action + observable outcome (or 1-sentence Nonvisual rule) | Visible \| Nonvisual | Code entry point & proof at recorded revision | Keep |

Rules:
- **ID** stays stable for the life of the file.
- **Status** starts as `Keep`; only an explicit user decision changes it to `Change` or `Retire` (a missing control in a design never retires a capability).
- Suspected code defects or test/code discrepancies carry no product authority — record them under `Open questions` with evidence.
- Later Jobs add owning Paper Target, surface refs, and `Paper sync pending` entries to this file.

## Ends with

Report boundary, revision, counts by `Kind`, unscanned parts, and open questions. Offer **Sketch** and **Size-up** without starting either.

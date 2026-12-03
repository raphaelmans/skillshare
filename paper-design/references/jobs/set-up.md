# Set-up

Create, refresh, or update this repository's single Paper Manifest at `docs/agents/paper.md`, mapping 1 repository to N Paper design links (including V1, V2, V3 continuation volumes when a file reaches a size limit, or files split by product area). Its only write is that file.

## Triggers

- "Set up paper-design for this repo with `<link>`" (or multiple links: `<v1-link>` and `<v2-link>`)
- "Add `<v2-link>` to the Paper manifest", "V1 hit the size limit, add `<v2-link>` as the active file"
- "Mark V1 as full", "remove `<link>` from the manifest"
- "Refresh the Paper manifest", "re-index the Paper file(s)"
- "Point the manifest at this file instead: `<link>`", "replace V1 with `<link>`"

## Needs

- Paper target links per [open-paper-file](../steps/open-paper-file.md#resolve-the-targets), or a named existing target for status/scope/remove updates.
- Exactly one Manifest Root: the one directory holding `docs/agents/`. Stop and ask when the repository does not resolve exactly one.
- No spec and no tracker config; report whether `docs/agents/issue-tracker.md` exists.

## Steps

1. Inspect any existing `docs/agents/paper.md` (or legacy root `PAPER.md`) first, then determine the schema and operation:
   - **Schema:** read Schema 1 as a 1-target manifest; write Schema 2 for new manifests and for any multi-target, status, or scope update (keep Schema 1 only on a single-target refresh unless upgrade is requested). Legacy root `PAPER.md`, unsupported schema, or malformed files require **Manifest Migration**: keep the file unchanged, show the move or conversion to Schema 2, and wait for one approval.
   - **Operation:**
     - **Create, refresh, explicit add, status/scope update, or remove:** authorized directly by the Set-up request. Pure status/scope/remove updates on already-recorded targets skip Steps 2–4 and go straight to Step 5.
     - **Explicit replace / retarget** (such as "point the manifest at `<link>` instead" or "replace V1 with `<link>`"): show the retarget plan naming the replaced target and apply it.
     - **Unclear different target:** ask once whether to **add** the file alongside the existing target(s) or **replace** an existing target, and stop until answered.
2. [open-paper-file](../steps/open-paper-file.md) for the target(s) to inspect.
3. [map-the-page-tree](../steps/map-the-page-tree.md) once per inspected file; reuse that result for writing and cross-file duplicate checks.
4. [read-the-ui-system](../steps/read-the-ui-system.md) for workspaces mapped to observed surfaces.
5. Write the manifest (below) after every inventory and preservation decision is resolved. Paper stays untouched.

## Manifest schema 2

```markdown
# Paper Manifest

Schema: 2

## Paper Targets

| Target | File | URL | File ID hint | Scope | Status | Inspected |
| --- | --- | --- | --- | --- | --- | --- |

## Pages

| Target | Type | Page | Page ID hint |
| --- | --- | --- | --- |

## Component Families

| Target | Owner page | Component family | States or variations | Node ID hint | Workspace | Repository paths | Verified commit |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Screen Artboards

| Target | Owner page | Artboard | Scenario | Viewport | Node ID hint | Workspace | Repository paths | Verified commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## UI System Context

| Workspace | Classification | Configuration and component roots | Verified commit |
| --- | --- | --- | --- |
```

Target columns and rules:

- **Target**: a short unique human label used in downstream tables (such as `v1`, `v2`, `core`, `billing`, or a concise file name).
- **Scope**: what product areas or role the file holds (such as `Shared components, Auth`, `Continuation for new features`, or `All`).
- **Status**: `Active` (accepts new pages and edits), `Full` (size/capacity limit reached; existing canonical surfaces remain readable and linkable, new work goes to an `Active` file), or `Archived` (superseded predecessor kept for reference only; excluded from active canonical ownership).
- Existing **Schema 1** single-target manifests (`Schema: 1` with a single `## Paper Target` block and no `Target` column) remain valid for single-file repositories when read by any Job.

Format rules:

- Write `None observed` under an empty inventory heading.
- Escape table delimiters in values.
- Sketch and Archive pages appear in Pages only.
- Drop a legacy `## Planning Convention` section on refresh.

On refresh or partial update:

- Refresh only the file(s) inspected in this run; preserve uninspected registered files' rows untouched.
- Keep entries confirmed against live Paper and the repository.
- Update only entries whose evidence changed.
- Add new valid canonical entries.
- Preserve any **Paper sync pending** inventory entries across refreshes. Structural discovery alone cannot establish visual agreement or resolve those entries.
- Remove an entry only when the complete scan of its owning file proves the surface absent (or when the user explicitly removed that file from the manifest). A lookup failure, rename, or stale locator is not proof; match by human names first.
- Leave surfaces with Structure Findings (including cross-file duplicate canonical owners) out of the inventory.
- Keep unrelated user-written content when schema ownership stays clear; otherwise stop for Manifest Migration approval.

## Ends with

A report:

- Manifest Root and every registered Paper Target (with Target label, Status, and Scope), noting which files were inspected vs preserved
- Counts of canonical pages, Component Families, Screen Artboards (per file and total when multiple files exist), and mapped workspaces
- Entries retained, added, updated, and removed
- Whether tracker config exists
- Structure Findings excluded (including cross-file conflicts), and Pending Evidence
- Retarget, add/upgrade, migration, locator, or freshness issues

Set-up issues no verdict and ends there.

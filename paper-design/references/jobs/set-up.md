# Set-up

Create, refresh, or update the repository's single Paper Manifest at `docs/agents/paper.md` (1 repo → N Paper links). Its only write is that file; never mutates Paper or issues a parity verdict.

## Needs

- Explicit source-1 link(s) to create/add/retarget, or named existing target(s) for status/scope/remove updates.
- Exactly one Manifest Root (directory holding `docs/agents/`); stop and ask if ambiguous. No Spec or Gate needed; report whether `docs/agents/issue-tracker.md` exists.

## Steps

1. **Inspect existing manifest** (`docs/agents/paper.md` or legacy root `PAPER.md`) and validate with `python3 scripts/paper_validate.py manifest <path>`:
   - **Schema:** Schema 1 remains readable for 1-target repos; write **Schema 2** for new manifests and any multi-target, status, or scope update (use `python3 scripts/paper_validate.py upgrade-manifest` to upgrade Schema 1 → 2 cleanly). Legacy root `PAPER.md`, unsupported schema, or malformed files require **Manifest Migration**: stop unchanged, show conversion to `docs/agents/paper.md` Schema 2, and wait for one approval.
   - **Operation:** create, refresh, explicit add, status/scope update, or remove are directly authorized (pure status/scope/remove on recorded targets skip Steps 2–4). Explicit replace/retarget shows the retarget plan naming the replaced target and applies it. If a different target link's intent is unclear, ask once: **add** alongside existing target(s) or **replace** one?
2. [open-paper-file](../steps/open-paper-file.md) for target(s) to inspect.
3. Run the live page-tree scan from [Check-structure](check-structure.md) once per inspected file (reusing for cross-file duplicate checks).
4. [read-the-ui-system](../steps/read-the-ui-system.md) only for workspaces mapped to observed surfaces.
5. **Write `docs/agents/paper.md`** and verify clean with `python3 scripts/paper_validate.py manifest docs/agents/paper.md`.

## Schema 2 & refresh rules

- Sections: `Schema: 2`, `## Paper Targets` (`Target | File | URL | File ID hint | Scope | Status | Inspected`), `## Pages` (`Target | Type | Page | Page ID hint`), `## Component Families` (`Target | Owner page | Component family | States or variations | Node ID hint | Workspace | Repository paths | Verified commit`), `## Screen Artboards` (`Target | Owner page | Artboard | Scenario | Viewport | Node ID hint | Workspace | Repository paths | Verified commit`), `## UI System Context` (`Workspace | Classification | Configuration and component roots | Verified commit`).
- `Status` is `Active` (accepts new work), `Full` (capacity reached; existing surfaces remain readable/linkable; new work goes to an `Active` file), or `Archived` (reference only; excluded from canonical ownership).
- Write `None observed` under empty inventory sections; put Sketch/Archive pages in `## Pages` only; drop legacy `## Planning Convention`; exclude surfaces with Structure Findings (including cross-file duplicates).
- **Preserve on refresh/partial update:** touch only inspected file(s) and keep uninspected targets' rows untouched; preserve any `## Paper sync pending` and `## Verification` sections; remove an entry only when a complete scan of its owning file proves absence (match by human names first; lookup failure/rename is not proof) or user removed that file. Keep unrelated user content if schema stays clear, else ask for Manifest Migration.
- **Optional `## Verification` config:** configure Verification execution in `docs/agents/paper.md` (shared) or gitignored `docs/agents/paper.local.md` (machine-specific override) with keys `Runner` (`local` \| `remote-t3-thread`), `Environment`, `Project`, `Worktree` (`match-branch` \| `existing-worktree` \| `root`), `Worktree path`, `Branch`, `Start from origin`, `Model`, `Effort`, and `Runtime mode`. Validate with `python3 scripts/paper_validate.py verification-config .`.

## Ends with

Report Manifest Root, all registered Targets (label, Status, Scope, inspected vs preserved), canonical page/family/artboard counts (per file & total), entries retained/added/updated/removed, tracker config presence, excluded Structure Findings, `Pending Evidence`, and any migration/retarget/freshness issues.

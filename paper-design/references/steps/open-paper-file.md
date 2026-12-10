# open-paper-file

Resolve Paper Target(s), confirm Paper MCP is connected, and open each file. Run first in every Job except Inventory and metadata-only Set-up updates (tracker config checks and focused target lookup may precede the first Paper call).

## Resolve targets

Take the first source that resolves the working set:
1. **Paper link(s) in the latest message.** Open all links in the working set. If old and new links are both supplied and unclear, ask once.
2. **Target(s) recorded on an explicitly referenced inventory entry, Spec, or UI Ticket** (including parent Design Section). Read just enough to identify all files for in-scope surfaces; resolve conflicting owners for the same surface before acting.
3. **Paper link(s) in recent conversation belonging to the requested work** (ignore unrelated files discussed earlier).
4. **Valid `docs/agents/paper.md` (Schema 2 or 1, or legacy root `PAPER.md`) under one Manifest Root.** Open non-archived target(s) matching requested Scope, Pages, or surfaces (plus files owning referenced shared components/tokens). Unscoped Check-structure opens all non-archived targets. A manifest pointing only to a known predecessor cannot resolve a new-design request.
5. **Otherwise ask for the link(s) and stop.**

Special cases:
- **Set-up** requires source 1 link(s) to create/add/retarget; an unscoped refresh opens `Active` targets (plus explicitly named `Full`/`Archived` targets).
- **Predecessor read set:** when a new/continuation target comes from sources 1–3 (outside an explicit Set-up retarget), still read `docs/agents/paper.md` if present and keep any `Active`/`Full` predecessor owning modified existing screens or shared components in the read set. If a modified existing product's prior link is absent from `docs/agents/paper.md`, note the gap and flag Set-up.
- **Never guess targets:** the open/active file, recent files, `list_files`, the selection, and bare file IDs are never targets. Ask if plausible links conflict or a link is inaccessible. A renamed file with the same file ID is the same target (mention once; update at next authorized manifest write).

## Resolve the write target

Each write surface needs one destination file:
- **Existing surfaces** stay in their owning file unless `Full` or relocation is approved.
- **New pages, new surfaces, Sketches** go to the explicit write target, else the single matching `Active` file (or sole `Active` file).
- If multiple `Active` files fit, ask once with a recommendation and stop. Never draw new pages/artboards in a `Full` file; if all files are `Full`, ask for a continuation link.

## Connect and open

1. Call `get_guide({ topic: "paper-mcp-instructions" })` once per connected session as the first Paper call.
2. Call `open_file` (in parallel for multiple targets) and maintain a `target → fileId` map across Jobs while connected. Pass explicit `fileId` to every Paper call; never mix `pageId` or `nodeId` across files.
3. Name files by human name/link in user-facing text; omit raw node IDs.
4. **If disconnected** (tools missing or guide fails): stop immediately, tell the user to open Paper Desktop with the file(s) available and reconnect `/mcp` (connects only at startup/reconnect). Run no other Step and ask for no approval until connected.

## Reference a specific surface

Prefer a verified node link. If Paper exposes only a page link, pair it with the exact artboard/frame name, enclosing frame/parent path if ambiguous, and scenario/state/viewport. Name the Paper Target at the report header for single-file work, and per surface when spanning multiple files. Confirm node identity before publishing; an unresolved/ambiguous locator is `Pending Evidence` (never substitute the base file URL or active file).

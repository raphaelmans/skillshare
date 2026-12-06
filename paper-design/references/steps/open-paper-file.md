# open-paper-file

Resolve one or more Paper Targets, confirm Paper is connected, and open each target file. Run this Step first in every Job except Inventory (which reads only code) and metadata-only Set-up updates. Tracker setup checks and the focused target lookup below can precede the first Paper call.

- **Reads:** the user's message, recent conversation, the Paper Target(s) in `docs/agents/paper.md`, the Paper MCP
- **May change:** nothing

## Resolve the target(s)

Take the first source that resolves the Paper file link(s) for the requested work:

1. **The Paper file link(s) in the latest message.** Open every link supplied as part of a working set. When old and new designs are both supplied, open the one(s) identified as the target; if unclear, ask once.
2. **The target(s) recorded on an explicitly referenced inventory entry, Spec, or UI Ticket**, including the ticket's parent Design Section. Read just enough of the named record to identify the target(s), opening every file referenced for the in-scope surfaces. When references disagree about which file owns the **same** surface, resolve the discrepancy before acting.
3. **Paper file link(s) in recent conversation that belong to the requested work.** Include all links in the active working set and ignore unrelated files discussed earlier.
4. **The Paper Target(s) in a valid `docs/agents/paper.md` (Schema 2 multi-target or Schema 1 single-target, or legacy root `PAPER.md`) under one Manifest Root.** When the manifest lists multiple files, open the non-archived file(s) whose recorded Scope, Pages, or canonical surfaces match the requested work (plus any file holding referenced shared components or tokens). For Check-structure with no named file, open all non-archived targets in the manifest. A manifest pointing only to a known predecessor cannot resolve a request for a new design.
5. **Otherwise ask for the link(s) and stop.**

Set-up requires explicit source 1 link(s) to create, add, or retarget; an unscoped refresh of an existing valid manifest opens its `Active` targets (plus any `Full` or `Archived` targets explicitly named).

For a new or continuation target resolved from sources 1–3 (outside an explicit Set-up retarget), also read `docs/agents/paper.md` when present and keep any `Active` or `Full` predecessor target owning modified existing screens or shared components in the read set. When modifying an existing product whose prior design link is absent from `docs/agents/paper.md`, note the gap and flag Set-up to register it.

When several plausible candidate links conflict and do not form one working set, ask which one(s) to use. A target comes only from an explicit link or a valid committed manifest entry: the open/active file, recent files, `list_files`, the selection, and a bare file ID are never targets. When a link is invalid or inaccessible, ask for a corrected link and stop.

A renamed file that keeps the manifest's file ID is the same target: continue, mention the new name once, and update the recorded name at the next authorized manifest write.

## Resolve the write target

For write Jobs (Sketch, Design, Verification, Design-verification, Reconcile) and scoping (Size-up), each surface write needs one destination Paper Target:

- **Existing surfaces** stay in their owning file unless that file is `Full` or the approved plan relocates them to an `Active` file.
- **New pages, new surfaces, and Sketches** go to the explicitly named write target, else the single `Active` file whose Scope covers the area (or the sole `Active` file).
- When several `Active` files could plausibly host new work, ask once which should receive it (with a recommendation) and stop. Keep `Full` files free of new pages or artboards; if every registered file is `Full`, stop and ask for a continuation link.

## Connect and open

1. Call `get_guide({ topic: "paper-mcp-instructions" })` once per connected session as the first Paper call.
2. Call `open_file` (in parallel when opening multiple unopened targets) and keep a map of each target to its returned canonical `fileId`. Reuse the loaded guide and `target → fileId` map across Jobs in the same conversation while connected.
3. Pass the exact owning `fileId` to every later Paper call that accepts `fileId`, keeping every `pageId` and `nodeId` paired with its owning file.
4. Name every resolved file in the report by its human name or link. Keep raw node IDs out of user-facing text.

### If Paper is not connected

When the Paper tools are missing or the guide call fails, stop and say Paper is not connected. Tell the user to open Paper Desktop with the file(s) available and reconnect the `paper` MCP server (`/mcp`); it connects only at startup or reconnect. Run no other Step and ask for no approval until it connects, because a report made before reconnecting has to be repeated.

Done when: every resolved target file is open with its canonical `fileId` held (and any needed write target is unambiguous), or the Job has stopped with a single clear ask.

## Reference a specific surface

Where a Job calls for an artboard or component link, prefer a verified node link. When Paper exposes only a page link, pair it with the exact artboard or frame name, enclosing frame if needed, and scenario, state or viewport. Identify the owning Paper Target once at the report or plan header when all surfaces share one file, and per surface when surfaces span multiple files. Resolve the node on that page and confirm its identity before publishing it. Tell the implementer which node to read. An ambiguous locator is Pending Evidence. The base file URL identifies the file.

# Check-structure

Audit one or more Paper files' page arrangement against the page conventions (including cross-file single ownership when multiple files are inspected) and report Structure Findings. Read-only.

## Triggers

- "Is the Paper file organised properly?", "check the page structure"
- "Which components are on the wrong page?"
- "Show me the page tree and what's on it" (inventory report)

## Needs

Paper Target(s). No spec, tracker config, or Gate.

## Steps

1. [open-paper-file](../steps/open-paper-file.md)
2. [map-the-page-tree](../steps/map-the-page-tree.md) across every inspected file. Inspect live Paper even when the Paper Manifest holds locator hints.
3. [read-the-ui-system](../steps/read-the-ui-system.md) only when the user asked for an inventory that maps surfaces to repository workspaces.

## Ends with

A read-only report:

- Each Paper Target inspected, per-file and total page counts, inspected canonical-surface counts, and the classified tree per file.
- For an inventory request: the Step's Component Families and Screen Artboards by Paper Target and owner page.
- The Step's Structure Findings grouped by convention (including cross-file duplicate canonical owners), or "No Structure Findings".
- The Step's Pending Evidence.

The report changes nothing and authorizes nothing.

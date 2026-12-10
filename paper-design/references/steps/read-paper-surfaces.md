# read-paper-surfaces

Read only the Paper frames and artboards a Job needs using exact values (`get_tree_summary`, `get_jsx`, `get_computed_styles`, `get_tokens`), never screenshots or the selection. Read-only.

1. Pass each owning file's `fileId` from [open-paper-file](open-paper-file.md). For redesigns, follow coverage to target artboards, component states, and shared layout (including unticketed surfaces); read Sketch or legacy spec-named pages when they hold the needed design.
2. Start with `get_tree_summary`, then batch `get_jsx` and `get_computed_styles` where exact values are needed. Read tokens per owning file.
3. When writing surfaces up, record owning file, screens/scenarios, states, real text, actions, navigation, and canonical components used.
4. Cache keyed by file+surface across Jobs while inputs are unchanged; mark unreadable surfaces `Pending Evidence`.

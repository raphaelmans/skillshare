# read-the-ui-system

Learn each affected workspace's visual language and component vocabulary. Read-only; authorizes no `shadcn init`, registry additions, or code/dependency edits.

## Split authority

- **Spec-driven work:** Spec owns behavior/rules/scope; repository supplies established visual language; Paper owns composition.
- **Partial design / redesign:** accepted decisions + evidenced retained requirements own behavior; selected Paper target owns new typography, tokens, navigation, and composition (record repo style/component differences as port work while preserving accessibility/behavior contracts).

## Per-workspace audit

Audit each affected workspace independently (in monorepos, never extrapolate across workspaces). Check package manifest, `components.json`, Tailwind/CSS config, resolved aliases, component roots, and custom wrappers (`shadcn info --json` if available; mark unavailable tooling `Pending Evidence`):
- **Configured:** record framework, RSC mode, preset, resolved aliases (never assume `@/components/ui`), Tailwind/CSS entry, base/style, icon library, installed components, registries, and wrappers. Reuse order: existing domain wrappers → installed components → compositions of installed primitives → approved registry addition / custom component.
- **Compatible but unconfigured:** report shadcn as optional only (never a gap or audit evidence).
- **Not applicable:** use the workspace's own system.

Resolve fonts and tokens under the authority above (if repo lacks a visual system, use existing Paper tokens, carrying them from an earlier Paper Target when a continuation file has none). For Set-up, audit only workspaces mapped to observed surfaces without proposing adoption. Reuse in-session while workspace config is unchanged.

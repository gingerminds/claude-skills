# Stack: Symfony — dispatcher

Entry point for Symfony specifics (Form 2: split folder), API Platform included. `MAIN.md` routes; it holds no detail itself. Covers Symfony 6.4 LTS, 7.x and 8.x, back and front (Twig, AssetMapper / Webpack Encore, Stimulus, Symfony UX).

**Always** load `${CLAUDE_PLUGIN_ROOT}/stack/symfony/core.md` (quality toolchain, translation, cache vocabulary, version line).

**Then** load the nature the caller needs:

| Caller | Nature to load |
|---|---|
| `/gm:symfony` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/dev.md` |
| `/gm:review`, `/gm:merge-review` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/review.md` |
| `/gm:security` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/security.md` |
| `/gm:archi-c4` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/archi.md` |

Load only the relevant nature(s), not all four — that's what keeps each run focused.

A **Sylius** project is detected as `sylius`, not `symfony`: its own dispatcher `${CLAUDE_PLUGIN_ROOT}/stack/sylius/MAIN.md` loads these files first, then the Sylius layer.

Cross-stack resources (stack-independent): `${CLAUDE_PLUGIN_ROOT}/shared/runner.md`, `${CLAUDE_PLUGIN_ROOT}/shared/stack-detect.md`.

All paths are anchored on `${CLAUDE_PLUGIN_ROOT}` (the plugin install dir) so they resolve identically however this file was loaded.

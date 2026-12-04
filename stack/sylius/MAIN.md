# Stack: Sylius — dispatcher

Entry point for Sylius specifics (Form 2: split folder). Sylius **is** a Symfony application: this stack is a layer on top of `stack/symfony/`, never a replacement. `MAIN.md` routes; it holds no detail itself. Covers Sylius **1.x** (1.12+) and **2.x**.

**Always** load, in this order:

1. `${CLAUDE_PLUGIN_ROOT}/stack/symfony/core.md` — Symfony baseline (quality toolchain, translation, cache vocabulary).
2. `${CLAUDE_PLUGIN_ROOT}/stack/sylius/core.md` — Sylius baseline (1.x vs 2.x, resources, channels).

**Then** load the nature the caller needs — the Symfony file first, the Sylius file second (the Sylius file only adds to or narrows the Symfony one):

| Caller | Natures to load |
|---|---|
| `/gm:sylius` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/dev.md` + `${CLAUDE_PLUGIN_ROOT}/stack/sylius/dev.md` |
| `/gm:review`, `/gm:merge-review` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/review.md` + `${CLAUDE_PLUGIN_ROOT}/stack/sylius/review.md` |
| `/gm:security` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/security.md` + `${CLAUDE_PLUGIN_ROOT}/stack/sylius/security.md` |
| `/gm:archi-c4` | `${CLAUDE_PLUGIN_ROOT}/stack/symfony/archi.md` + `${CLAUDE_PLUGIN_ROOT}/stack/sylius/archi.md` |

Load only the relevant nature, not all four — that's what keeps each run focused. When the two files disagree, the Sylius one wins for Sylius code.

Cross-stack resources (stack-independent): `${CLAUDE_PLUGIN_ROOT}/shared/runner.md`, `${CLAUDE_PLUGIN_ROOT}/shared/stack-detect.md`.

All paths are anchored on `${CLAUDE_PLUGIN_ROOT}` (the plugin install dir) so they resolve identically however this file was loaded.

---
name: sylius
description: Guides Sylius 1.x/2.x e-commerce development on top of the Symfony skill — resource and model overrides, order processors, promotions, channels, state machines, template events / Twig hooks, grids, API and plugins — with the house quality toolchain. Use when implementing or reviewing code in a Sylius shop or a Sylius plugin, or when the user asks for Sylius expertise. For a Symfony project without Sylius, use /gm:symfony.
---

# Sylius Expert

Entry point for Sylius development (shop projects and Sylius plugins), **1.x and 2.x**. Sylius is a Symfony application: this skill follows the `/gm:symfony` workflow and loads the Symfony knowledge first, then the Sylius layer on top. The knowledge lives in the shared stack resources so `/gm:review`, `/gm:security` and this skill draw from one source.

## Load the knowledge

Load `${CLAUDE_PLUGIN_ROOT}/stack/sylius/MAIN.md` for the **dev** nature — it pulls, in order, `stack/symfony/core.md`, `stack/sylius/core.md` (1.x vs 2.x, resources, channels), `stack/symfony/dev.md` and `stack/sylius/dev.md` (customization order, model overrides, business rules, admin/shop front, API, plugins, testing). Apply that discipline throughout the work below; where the Sylius file narrows the Symfony one, the Sylius file wins.

**First thing: the Sylius major.** Read `sylius/sylius` (or `sylius/core-bundle`) in `composer.lock` and state it — template events or Twig hooks, winzou or Workflow, Payum or Payment Requests all depend on it.

**`dev` is the baseline, not always enough.** When the ticket reaches beyond plain feature work, also load the nature(s) it implicates, Symfony file then Sylius file, as `MAIN.md` lists them:

- Ticket with **security / access / payment / data-exposure** implications (admin access, customer data, checkout and payment, API exposure, an advisory, an upgrade) → also load `stack/symfony/security.md` + `stack/sylius/security.md`.
- Working against **existing code you must not regress**, or a change where cart performance or standards are the crux → also load `stack/symfony/review.md` + `stack/sylius/review.md` (the formal pass still runs later via `/gm:review`).

Let the ticket brief's **Contraintes / risques** drive this. Load what's relevant, skip the rest.

## Start from the ticket

If the work comes from a ticket and you don't already have its intent in context, run **`/gm:ticket`** first — it digests the ticket into a brief (goal, "À regarder", acceptance criteria) that tells you where to focus the survey below. If the user already gave you the intent, carry on.

## Survey the existing code first

Before writing any code, **read what the project already customizes** — don't reinvent or duplicate. When a ticket brief exists, let its "À regarder" list steer where you look first. Unless you've already done this in the current session:

- `composer.json` / `composer.lock`: Sylius major and minor, Symfony line, API Platform, installed plugins (`sylius/*` and third-party), asset pipeline.
- `config/packages/_sylius.yaml` and `sylius_*` files: overridden resources (models, repositories, factories, forms), grids, fixtures suites, template events (1.x) or Twig hooks (2.x).
- `src/`: overridden models (`src/Entity/<Domain>/`), order processors, promotion rule checkers/actions, calculators, resolvers, state-machine callbacks/listeners, form type extensions, menu listeners; `templates/bundles/Sylius*Bundle/` overrides.
- When the runner allows it: `bin/console debug:container --tag=sylius.order_processor` (and the other tags the change touches), `debug:router`, `sylius:debug:resource <alias>` when available.
- The **quality toolchain** files and Makefile targets, as in `/gm:symfony`.
- Surface any existing customization your change should extend or supersede — and flag conflicts before coding (two overrides of the same model, a processor at a clashing priority…).

State briefly what you found (or confirm there's nothing relevant) before proposing an approach.

## Approach

Classify the problem (catalog, cart/checkout, promotion, shipping/tax/payment, customer, admin, shop front, API, plugin) and propose the cleanest approach following the **customization order** of `stack/sylius/dev.md` — configuration, then extension point, then resource override or form type extension, then decoration, template override last — citing the one you rely on and why the earlier ones don't fit. Then implement it, with a reviewed Doctrine migration for any model change.

Add or update the tests the change needs and run them via the runner (`${CLAUDE_PLUGIN_ROOT}/shared/runner.md`), Behat included when the project has a suite, then the quality toolchain (**Rector, PHP-CS-Fixer, then PHPStan level 8 and phpcs**) on the changed files — fix what they report, never silence it. Raise edge cases (channels, locales, currencies, promotions stacking, order recalculation) and performance risks only where they bear on this change.

**Touches the rendering** (shop or admin templates, hooks/events, Sass/CSS, JS/Stimulus, images, emails)? Follow `${CLAUDE_PLUGIN_ROOT}/shared/visual-evidence.md`: list the affected pages/emails — per channel when the rendering differs — and **capture the "before" screenshots before editing any file**. After implementing, rebuild the assets + `bin/console cache:clear`, then capture the matching "after" screenshots and check the pair actually shows the change.

**Review before wrapping up** — once the change is complete, run **`/gm:review`** on it to get a severity-ranked verdict before it goes anywhere near a merge request. Don't consider the work done until that review has run.

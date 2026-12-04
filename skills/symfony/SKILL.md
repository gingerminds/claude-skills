---
name: symfony
description: Guides Symfony 6.4/7/8 development, back and front — services, Doctrine, forms, security voters, events, Messenger, API Platform, Twig, AssetMapper/Encore, Stimulus and Symfony UX — with the house quality toolchain (Rector, PHP-CS-Fixer, phpcs, PHPStan level 8). Use when implementing or reviewing Symfony or API Platform code, controllers, services, entities, API resources, Twig templates, or when the user asks for Symfony expertise. Not for a Sylius project (use /gm:sylius).
---

# Symfony Expert

Entry point for Symfony development, back and front, API Platform included. This skill carries the **workflow**; the Symfony knowledge itself lives in the shared stack resource so `/gm:review`, `/gm:security` and this skill draw from one source.

A **Sylius** project (`sylius/sylius` or `sylius/core-bundle` in `composer.json`) goes to **`/gm:sylius`**, which builds on this same knowledge plus the Sylius layer.

## Load the Symfony knowledge

Load `${CLAUDE_PLUGIN_ROOT}/stack/symfony/MAIN.md` for the **dev** nature — it pulls `core.md` (version line, quality toolchain, translation, cache vocabulary) + `dev.md` (architecture, Doctrine, configuration, security, tagged services, decoration, events and Messenger, API Platform, front, testing). Apply that discipline throughout the work below.

**`dev` is the baseline, not always enough.** `MAIN.md` is the dispatcher — it lists every nature the stack exposes (`dev` / `review` / `security` / `archi`, on top of the always-loaded `core`). When the ticket reaches beyond plain feature work, also load the nature(s) it implicates so you build with the right lens from the start, not after the fact:

- Ticket with **security / access / data-exposure** implications (authentication, voters, API exposure, private data, file handling, an advisory to patch, a version upgrade) → also load `${CLAUDE_PLUGIN_ROOT}/stack/symfony/security.md`.
- Working against **existing code you must not regress**, or a change where performance/standards are the crux → also load `${CLAUDE_PLUGIN_ROOT}/stack/symfony/review.md` to keep its checklist in mind while coding (the formal pass still runs later via `/gm:review`).

Let the ticket brief's **Contraintes / risques** drive this: each concern there maps to a nature. Load what's relevant, skip the rest — don't pull all four by reflex.

## Start from the ticket

If the work comes from a ticket and you don't already have its intent in context, run **`/gm:ticket`** first — it digests the ticket into a brief (goal, "À regarder", acceptance criteria) that tells you where to focus the survey below. If the user already gave you the intent, carry on.

## Survey the existing code first

Before writing any code, **read the project's application code** to build a picture of what already exists — don't reinvent or duplicate. When a ticket brief exists, let its "À regarder" list steer where you look first. Unless you've already done this in the current session:

- Read `composer.json` / `composer.lock` for the Symfony line, the PHP version, API Platform, the asset pipeline (`symfony/asset-mapper` or `symfony/webpack-encore-bundle`), Symfony UX packages and the in-house bundles.
- Skim `src/` (Controller, Entity, Repository, services, EventSubscriber/Listener, Message/MessageHandler, Command, Form, Security, Twig, ApiResource/State), `config/services.yaml`, `config/packages/`, `templates/` and `assets/`.
- When the runner allows it, ask the container rather than guess: `bin/console debug:router`, `debug:container <id>`, `debug:autowiring <keyword>`, `debug:event-dispatcher <event>`, `debug:messenger`.
- Identify reusable **services, voters, form types, tagged-service families, Twig components and Stimulus controllers** you could extend or inject rather than rebuild.
- Note the **local idioms** (attributes vs YAML, DTOs vs entities in forms and API, folder layout, naming) so new code matches the surrounding style.
- Check the **quality toolchain** files (`rector.php`, `.php-cs-fixer.dist.php`, `phpcs.xml.dist`, `phpstan.dist.neon`) and the Makefile targets that run them.
- Surface any existing code your change should touch, decorate, or supersede — and flag conflicts before coding.

State briefly what you found (or confirm there's nothing relevant) before proposing an approach.

## Approach

Classify the problem (domain logic, HTTP/API, persistence, presentation, or a cross-cutting concern: security, async, cache) and propose the cleanest approach, citing the pattern you rely on (service, DTO + validation, voter, tagged services, decoration, event listener, Messenger message, API Platform provider/processor, Twig/Live Component, Stimulus controller), then implement it. Schema changes come with a reviewed Doctrine migration.

Add or update the tests the change needs and run them via the runner (`${CLAUDE_PLUGIN_ROOT}/shared/runner.md`), then the quality toolchain of `core.md` on the changed files: **Rector, PHP-CS-Fixer, then PHPStan (level 8) and phpcs** — fix what they report, never silence it. Raise edge cases and performance risks (N+1, hydration, HTTP cache, synchronous slow work) only where they bear on this change.

**Touches the rendering** (Twig, Sass/CSS, Stimulus/JS, images/SVG, email templates, form themes)? Follow `${CLAUDE_PLUGIN_ROOT}/shared/visual-evidence.md`: list the affected pages/emails and **capture the "before" screenshots before editing any file**. After implementing, rebuild the assets (`sass:build` / `importmap:install` for AssetMapper, the Encore build otherwise) + `bin/console cache:clear`, then capture the matching "after" screenshots and check the pair actually shows the change.

**Review before wrapping up** — once the change is complete, run **`/gm:review`** on it to get a severity-ranked verdict before it goes anywhere near a merge request. Don't consider the work done until that review has run.

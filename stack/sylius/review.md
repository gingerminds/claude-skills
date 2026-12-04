# Sylius — review

Sylius-specific review checklist. Layered on `stack/symfony/review.md` (all of it applies) and the generic `gm:review` dimensions. Assumes `stack/symfony/core.md` and `stack/sylius/core.md` are loaded. Consumed by `/gm:review` and `/gm:merge-review`.

## Version fit

- The code targets the project's Sylius major: Twig hooks in a 1.x project, `sylius_template_event` in a 2.x one, winzou callbacks on a Workflow-based 2.x setup (or the reverse) — flag it.

## Customization discipline

- A Sylius class copied, a vendor file edited, or a Sylius service id redefined instead of configuration, a tagged extension point, a form type extension or a decoration.
- A full template override where a template event (1.x) or a Twig hook (2.x) would do — fragile at every upgrade.
- A model override missing its resource configuration, its interface, or its migration.

## Business rules

- Total-changing logic outside an **order processor**, or a processor that isn't idempotent or sits at the wrong priority.
- State changed by hand instead of a transition; side effects not tied to a transition callback/listener.
- **Channel / locale / currency** hardcoded, or read from the request instead of the contexts; prices not taken from `ChannelPricing`; shop texts stored outside translation entities.
- Promotions, shipping or tax rules hardcoded instead of their tagged extension points.

## Performance

- N+1 on product variants, channel pricings, translations, images or taxons in shop listings and grids — no fetch-joining repository method behind the page or the grid, or translations joined for every locale instead of the current one.
- Heavy work in an order processor (runs on every cart recalculation): external calls, unbounded queries.
- Catalog promotion or reindexing work done synchronously on a large catalog.

## Security (app-level)

- New admin routes outside the admin firewall / without the admin access check; shop actions on an order or a customer resource without checking it belongs to the current customer.
- API operations added to the shop context without a `security` expression; admin-only fields writable from the shop API.
- Payment and checkout flows: amounts trusted from the client instead of recomputed from the order.

## Language

- New strings missing from one of the shop's locales; translation keys added in the wrong domain.

> Dependency/advisory security (Sylius and plugin CVEs, maintained versions) is **not** here — that's `security.md`, consumed by `/gm:security`.

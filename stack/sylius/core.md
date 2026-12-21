# Sylius — core (shared)

Sylius baseline shared by every Sylius consumer. Loaded **after** `stack/symfony/core.md`, whose rules (quality toolchain, house rule, translation, cache vocabulary) all apply.

## Version line: 1.x or 2.x

Read `sylius/sylius` (or `sylius/core-bundle`) in `composer.lock` **before anything else**: the two majors differ on most extension points, and advice for the wrong one breaks the project. State the version you're working against.

| Area | Sylius 1.x (1.12 – 1.14) | Sylius 2.x |
|---|---|---|
| Symfony line | 5.4 / 6.4 | 6.4 / 7.x |
| Template extension | **Template events** (`sylius_template_event()`, configured under `sylius_ui.events`) + overrides in `templates/bundles/` | **Twig Hooks** (`{% hook %}`, configured under `sylius_twig_hooks.hooks`) + overrides in `templates/bundles/` |
| Admin / shop UI | Semantic UI + jQuery | Bootstrap 5 (Tabler admin), Symfony UX (Stimulus, Live Components) |
| State machines | winzou state machine (Symfony Workflow optional from 1.13) | Symfony Workflow by default |
| Payments | Payum gateways | Payment Requests (Payum kept for legacy gateways) |
| Doctrine mapping of app entities | XML or annotations/attributes, as the project does | Attributes or XML, as the project does |

Never port a 2.x idiom to a 1.x project (or the reverse). When a change would be much simpler on 2.x, say so as a remark, don't upgrade inside a feature.

## Sylius vocabulary

- **Resources**: Sylius models are resources (SyliusResourceBundle): model class, interface, repository, factory, form type, controller, all **configurable** — overriding a model or a repository is done in configuration (`sylius_<domain>.resources.<name>.classes`), not by editing vendor or redefining services by hand.
- **Channels, locales, currencies**: everything shop-facing is channel-aware — prices through `ChannelPricing`, catalog visibility per channel, texts in **translation entities** (`ProductTranslation`…). Never hardcode a channel, locale or currency code.
- **Order processing**: the cart is recalculated by **order processors** (tagged `sylius.order_processor`, ordered by priority); adjustments carry promotions, taxes and shipping.
- **Grids** (SyliusGridBundle) describe admin listings; **fixtures** (`sylius:fixtures:load`, suites in `config/packages/`) describe demo/test data.
- Sylius core code uses **Behat** and **PHPSpec**; an application project uses what it already has (PHPUnit, Behat).

## Detection

Sylius is identified by `sylius/sylius` or `sylius/core-bundle` in `composer.json`, tested **before** Symfony (see `${CLAUDE_PLUGIN_ROOT}/shared/stack-detect.md`). A Sylius **plugin** repository has `"type": "sylius-plugin"` and usually a test application under `tests/Application/`. Application code lives under `src/` (overridden models often under `src/Entity/<Domain>/`), Sylius configuration in `config/packages/_sylius.yaml` and `config/packages/sylius_*.yaml`, template overrides under `templates/bundles/Sylius*Bundle/`.

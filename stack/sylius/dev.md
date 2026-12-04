# Sylius — dev

Sylius development knowledge, 1.x and 2.x. Loaded **after** `stack/symfony/dev.md` (all of it applies) and `stack/sylius/core.md` (version line, vocabulary). Consumed by `/gm:sylius`.

## Customize, never fork

Order of preference when Sylius doesn't do what the ticket asks:

1. **Configuration** (`_sylius.yaml`, `sylius_*` keys): channels, grids, fixtures, menus, resource options.
2. **Extension points**: a tagged service (order processor, promotion rule checker or action, catalog promotion scope/action, shipping calculator, tax calculator, resolver), an event listener on a resource event (`sylius.<resource>.pre_create`, `post_update`…), a state-machine callback/listener.
3. **Model/repository/form override through resource configuration** (see below), or a **form type extension** (`AbstractTypeExtension`) to add a field to a Sylius form.
4. **Service decoration** (`#[AsDecorator]`) of a Sylius service, keeping its interface.
5. **Template override** (`templates/bundles/Sylius*Bundle/...`) — last resort for markup: prefer a template event (1.x) or a Twig hook (2.x), which survive upgrades.

Never edit `vendor/`, never copy a Sylius class to change one line, never redefine a Sylius service id by hand.

## Overriding a model

- Extend the Sylius base class (`Sylius\Component\Core\Model\Product`…) in `src/Entity/<Domain>/`, implement the Sylius interface (and your own interface for the new behaviour), map the new fields in the project's mapping style.
- Register it in the resource configuration (`sylius_product: resources: product: classes: model: App\Entity\Product\Product`), plus repository/factory/form when they change too.
- A new field shown in the admin → form type extension + Twig hook (2.x) or template event block (1.x) + translations; exposed in the API → serialization config of the resource.
- Generate and review the Doctrine migration like any Symfony change.

## Business rules

- **Cart and checkout**: logic that changes totals belongs in an **order processor** (`sylius.order_processor` tag, with a priority placed relative to the core processors) — never in a controller or a Twig template. Processors must be idempotent: they run on every recalculation.
- **Promotions**: a custom rule = a rule checker + its configuration form type, tagged; a custom effect = a promotion action, tagged. Catalog promotions have their own scopes/actions.
- **Shipping / taxes / payments**: custom calculators and gateways through their tagged extension points; never hardcode a rate or a channel.
- **State machines**: react to transitions (order, payment, shipment, checkout) with callbacks (winzou, 1.x) or Workflow listeners (2.x); don't mutate a state property by hand.
- **Channel awareness**: read the current channel/locale/currency from their contexts (`ChannelContextInterface`, `LocaleContextInterface`, `CurrencyContextInterface`), not from the request.

## Eager loading (on top of Symfony's)

- Shop listings and product pages walk **variants, channel pricings, translations, images, taxons** and options: load them through a custom repository method (or the grid/repository method the resource configuration points to) that fetch-joins what the template uses, translations filtered on the current locale — not lazily from Twig.
- Override the Sylius repository through the resource configuration (`classes: repository`) to add those methods; don't add `fetch: 'EAGER'` to an overridden model's mapping.
- Admin grids: the grid's repository method (`repository.method`) carries the joins its fields and filters need.
- Order processors run on every cart recalculation: they reuse what the order already holds instead of re-querying per item.

## Admin and shop front

- 1.x: blocks added through `sylius_ui.events` (template events, with priorities); Semantic UI markup; JS in the project's Encore entries.
- 2.x: blocks added through `sylius_twig_hooks.hooks` (hookables with priorities, components as Twig/Live Components); Bootstrap/Tabler markup; Stimulus controllers.
- Admin listings through **grids** (fields, filters, actions) rather than custom controllers; admin menus through the menu builder event.
- Every new visible string in the right translation domain (`messages`, `flashes`, `validators`) for each locale the shop ships.

## API

- Sylius exposes its API through API Platform (`/api/v2` shop and admin contexts): extend it through the resource configuration and serialization groups of the version in use, with the security of `stack/symfony/dev.md` applied per operation. Check `composer.lock` for the API Platform major before writing configuration.

## Plugins

- A reusable feature across shops → a **Sylius plugin** (`type: sylius-plugin`, plugin skeleton layout, its own test application): configuration prefixed by the plugin, migrations shipped by the plugin, no assumption on the host shop's overrides.
- In a shop project, read the installed plugins' docs before extending them; customize them like Sylius itself (configuration, decoration), never by editing `vendor/`.

## Testing

- Unit tests for processors, calculators, rule checkers and resolvers (pure logic, mocked contexts); kernel/functional tests for overrides and wiring; Behat scenarios when the project has a Behat suite (Sylius's own convention for checkout and admin flows).
- Load data through the project's fixtures suite or factories; mind channel, locale and currency in every test setup.

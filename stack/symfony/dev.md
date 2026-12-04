# Symfony — dev

Development knowledge for Symfony 6.4 / 7.x / 8.x, back and front, API Platform included. Assumes `core.md` is already loaded (version line, quality toolchain, translation, cache vocabulary). Consumed by `/gm:symfony` (and by `/gm:sylius` through its dispatcher).

## Architecture mindset

- Business logic lives in **services**, never in controllers, commands, message handlers or Twig.
- Controllers **orchestrate**: map the input, call a service, return a response. Same for console commands (`#[AsCommand]`) and message handlers (`#[AsMessageHandler]`).
- **Autowiring + autoconfigure**: inject by constructor (`readonly` promoted properties), depend on interfaces, never fetch from the container. Bind scalar parameters with `#[Autowire]` or `bind`, not by reading `$_ENV`.
- Input enters through a **typed DTO** validated by the Validator (`#[MapRequestPayload]`, `#[MapQueryString]` where the version has them, or a Form) — never raw `$request->request->all()` into an entity.
- Keep the domain free of HTTP concerns; extract pure logic when it makes testing simpler.

## Doctrine discipline

- Queries live in **repositories** (QueryBuilder or DQL with parameters), not in controllers or templates.
- Avoid **N+1**: select scalars or DTOs (`NEW App\Dto\...`) when entities aren't needed; otherwise load relations with the eager-loading strategy below.
- Large datasets: `toIterable()` + periodic `flush()`/`clear()`, or a Messenger message per chunk — never load everything in one request. No `flush()` inside a loop over many entities.
- Schema changes through **Doctrine Migrations** (`make:migration` / `doctrine:migrations:diff`), each migration read and corrected by hand (data migration, defaults on existing rows, down()). Never edit a migration that has already run somewhere; check `doctrine:schema:validate`.
- Index the columns used in filters, sorts and joins; mind cascade and orphan-removal semantics on relations.

## Eager loading

Relations stay **lazy in the mapping**; eager loading is decided **per use case, in the query**, from what the page, the export or the serialization will actually walk.

- **Fetch joins in the repository**: one method per use case (`findForListing()`, `findOneForDetail()`) that `leftJoin()` + `addSelect()` exactly the relations used — not a generic `findAll()` followed by lazy loads in Twig or the serializer.
- **No `fetch: 'EAGER'` in the mapping** as a fix for an N+1: it loads the relation everywhere, for every query, including where it isn't needed. Accept it only for a small to-one relation that is read on every use of the entity, with a comment saying why.
- **Fetch-join a collection with care**: one collection per query (joining two to-many relations multiplies rows); for a second collection, run a second query on the ids already loaded (`WHERE x.parent IN (:ids)` with `addSelect`) so Doctrine hydrates it into the same identity map.
- **Pagination + fetch-joined collection**: use Doctrine's `Paginator` (`fetchJoinCollection: true`) — a plain `setMaxResults()` cuts the joined rows, not the root entities.
- **Large collections** only counted or tested for membership: `fetch: 'EXTRA_LAZY'` so `count()` / `contains()` don't load them.
- **Read-only screens**: `HINT_READ_ONLY` or array/DTO hydration to skip change tracking.
- **API Platform**: its eager-loading extension joins the relations the serialization groups expose (`force_eager` is on by default, bounded by `max_joins`). Keep groups tight so it doesn't join half the schema; for a heavy operation, turn `force_eager` off on that operation and load explicitly in a state provider.
- **Check it**: the Doctrine panel of the profiler (query count per page/request) before and after the change; in tests, assert the query count on the critical listing when the project has the tooling for it.

## Configuration discipline

- Never hardcode configuration: parameters, env vars (`%env(...)%` with processors), and the **secrets vault** for credentials.
- `.env` holds non-secret defaults only; real values go to `.env.local` (not versioned), the server's environment, or the vault.
- Environment-specific behaviour through `config/packages/<env>/` or `when@<env>`, not `if ($env === 'prod')` in code.

## Security (dev-side)

- Authorization through **Voters** and `#[IsGranted]` / `denyAccessUnlessGranted()` — never an inline role check scattered in code; `access_control` only for coarse path rules.
- CSRF on every state-changing form or action (Forms do it; hand-written actions use `isCsrfTokenValid()`).
- Twig autoescape stays on: no `|raw` on data that a user can influence.
- Never expose entities directly: serialization groups or DTOs decide what leaves the application.

## Extensibility: tagged services (Symfony's plugin system)

When behaviour must vary by type, configuration or third-party extension:

- **Prefer tagged services** over `switch`/`match` on a type, or hardcoded registries: an interface, one service per implementation tagged with `#[AutoconfigureTag]` (or `#[AsTaggedItem]` with an index/priority), collected with `#[AutowireIterator]` / `#[AutowireLocator]` (`tagged_iterator` / `tagged_locator` in YAML).
- The consumer orchestrates; implementations execute. Use a locator when only one implementation is needed per call (lazy), an iterator when all of them run (with explicit priorities).
- When proposing one: describe what varies vs what stays stable, the interface, how implementations are discovered and selected, and the tests.

## Service decoration

When altering behaviour of an existing service (yours, a bundle's, or the framework's):

- **Prefer decoration** (`#[AsDecorator(decorates: Foo::class)]`, or `decorates:` in YAML) over extending the class, overriding the service id, or patching a vendor.
- The decorator implements the same interface, receives the inner service (`#[AutowireDecorated]` or `.inner`), stays small and single-purpose; mind `decoration_priority` when several decorators exist.
- When proposing one: show the definition, the delegation, and the tests (unit for logic, kernel for wiring).

## Events and asynchronous work

- **Event listeners / subscribers** (`#[AsEventListener]` or `EventSubscriberInterface`) for kernel events (`kernel.request`, `kernel.response`, `kernel.exception`), security events, Doctrine lifecycle (entity listeners with `#[AsEntityListener]` rather than lifecycle callbacks carrying logic), Form and Workflow events. Mind priorities and the side effects of listening on every request.
- **Messenger** for slow or side-effect work (mail, external calls, exports): small serializable messages carrying ids, not entities; idempotent handlers; a retry strategy and a failure transport; route messages to the right transport in `messenger.yaml`.
- **Scheduler** (when the version has it) or a console command run by cron for periodic work.
- **Workflow** component for state machines rather than status strings mutated by hand.

## API Platform

- Declare resources explicitly: `#[ApiResource]` with the **operations listed** (no implicit write operations), on the entity for plain CRUD, on a **DTO with state providers / processors** as soon as the API shape differs from the storage.
- Every operation carries a `security` expression (with Voters: `is_granted('EDIT', object)`); use `securityPostDenormalize` when the check depends on submitted data.
- **Serialization groups** (or a DTO) for read and write; a writable property must be meant to be writable (mass-assignment otherwise).
- Validation on the resource; filters (`#[ApiFilter]`) only on indexed fields; pagination enabled with a bounded `itemsPerPage` / `maximumItemsPerPage`.
- Watch N+1 on relations (eager loading, explicit joins in a provider or a Doctrine extension), and HTTP cache headers / invalidation when the API is cached.
- Test with `ApiTestCase` (status, payload shape, access for each role).

## Front: Twig, assets, Symfony UX

- **Twig**: templates presentational only; data prepared by the controller, a Twig extension/runtime or a Twig Component; template inheritance and `include`/`embed` over copy-paste; translations through `|trans`.
- **Assets**: follow the project's pipeline — **AssetMapper** (importmap, `importmap:require`, `sass:build` when Sass is used, `asset-map:compile` in prod) or **Webpack Encore** (`npm run build`). Don't introduce the other one.
- **Stimulus** controllers for behaviour, not inline `<script>`; values/targets/actions in the markup. With **Turbo**, code must survive page swaps (connect/disconnect in controllers, no `DOMContentLoaded`-only init).
- **Twig Components / Live Components** for reusable, stateful UI: props validated, writable `LiveProp`s limited and checked server-side like any input.
- **Forms**: one FormType per use case, `data_class` a DTO or the entity, validation on the data class, form themes for markup.
- Accessibility basics on every new template: labels, alt texts, heading order, focus states.

## Testing

- **Unit tests** for domain logic (PHPUnit); **KernelTestCase** for wiring and repositories; **WebTestCase** (and `ApiTestCase`) for controllers and API operations, asserting the response and access per role.
- Database tests isolated by transaction (`dama/doctrine-test-bundle`) when the project has it; data through the project's fixtures or factories.
- Run through the runner (`make phpunit`, `make qa`); ensure new logic is covered and the quality toolchain of `core.md` is clean on the changed files.

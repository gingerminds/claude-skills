# Stack: Symfony — archi (C4)

Symfony specifics for `/gm:archi-c4`, API Platform included. Loaded on top of `core.md` via the `MAIN.md` dispatcher. Instructions are in English; the generated documentation is in French.

## Where custom code lives (what we detail)

- `src/**` — the application: `Controller/`, `Entity/`, `Repository/`, `Service/` (or domain folders), `EventSubscriber/` / `EventListener/`, `Message/` + `MessageHandler/`, `Command/`, `Form/`, `Security/` (Voters, authenticators), `Twig/` (extensions, components), `ApiResource/` / `State/` (API Platform DTOs, providers, processors).
- `templates/**`, `assets/**` (Stimulus controllers, styles), `translations/**`, `migrations/**`.
- `config/**` — wiring and behaviour, read as a source of truth (see below), not drawn as components.
- In-house bundles under `src/` or a local path repository (`packages/`, `lib/`): detailed like `src/`.

**Never detailed (black box, `type: external`)**: `vendor/**` (Symfony, API Platform, Doctrine, every bundle), `var/**`, `public/bundles/**`, `assets/vendor/**`. Show only the framework/bundle services **consumed** by custom code, as external nodes in the C3 rail (e.g. `EntityManagerInterface`, `MessageBusInterface`, `MailerInterface`, `HttpClientInterface`).

## Containers (C2)

- The web application (`public/index.php`), with its API (API Platform) as an interface of the same container unless it's deployed apart.
- **Messenger workers** (`messenger:consume <transport>`), the **Scheduler** worker, console commands run by cron: one container each when they run as separate processes.
- Database, cache (Redis…), message broker (Doctrine transport, RabbitMQ, Redis), mailer, external APIs: `external` containers, read from `config/packages/*.yaml` and the env var names (never their values).
- The front build (AssetMapper compile or Encore/npm) only when it's a separate step of the deployment.

## Wiring source of truth

Build the model from, in order:

1. **Constructor injection** of each service in `src/` (autowiring): each typed argument = a `uses` edge (from = this class, to = the argument's service). Framework/bundle services become `external` rail nodes.
2. **`config/services.yaml`** (and `config/services/*`): explicit arguments, `bind`, aliases (interface → implementation), `decorates` / `#[AsDecorator]` (a `decorates` edge), `tagged_iterator` / `tagged_locator` and `#[AutowireIterator]` / `#[AutowireLocator]` (a `uses` edge to the tag's family).
3. **Entry points (C3)**: controllers (routes from attributes or `config/routes/`; `bin/console debug:router` through the runner when available), console commands, message handlers, event listeners/subscribers, API Platform resources and their operations, Twig/Live Components, scheduled tasks.
4. **`config/packages/*.yaml`**: Messenger routing (message → transport → handler), security firewalls and Voters, Workflow definitions, cache pools.
5. **Doctrine entities**: `component` nodes in C3 when they carry behaviour; relations (`ManyToOne`, `OneToMany`…) as `assoc` edges in C4.
6. **`src/` classes** — `extends` (`extends` edge in C3, `extend` in C4), `implements` (`realize` edge), `use <Trait>` (`use` edge).
7. **`config/bundles.php`**, `composer.json` scripts, `Makefile`, CI: external bundles at context/container level, orchestration containers (C2).

Omit `LoggerInterface` and the event dispatcher from C3 edges for readability (note it in the `META.footer`).

## C4 splitting (code level, on request)

Group classes by domain into **views** (`CODE.views`): one view per coherent family (e.g. `catalog`, `order`, `user`, `api`), not one giant view. Each view = interfaces + abstracts + concrete classes + entities linked by `realize`/`extend`/`use`/`assoc`.

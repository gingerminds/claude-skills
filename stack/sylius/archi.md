# Stack: Sylius — archi (C4)

Sylius specifics for `/gm:archi-c4`. Layered on `stack/symfony/archi.md` (all of it applies). Instructions are in English; the generated documentation is in French.

## Where custom code lives (what we detail)

- Everything `stack/symfony/archi.md` lists under `src/`, plus the **overridden models** (`src/Entity/<Domain>/`), the Sylius extension points the project implements (order processors, promotion rule checkers and actions, calculators, resolvers, state-machine callbacks/listeners, form type extensions), and the in-house plugins (local path repositories, `plugins/`).
- `templates/bundles/Sylius*Bundle/**` overrides and the project's template events (1.x) / Twig hooks (2.x): one `component` node « Surcharges de templates » per bundle overridden (French label in the output), not one node per file.

**Never detailed (black box, `type: external`)**: Sylius itself and every `sylius/*` or third-party plugin in `vendor/**`. Show the Sylius services and models **consumed or extended** by custom code as external nodes (e.g. `OrderProcessorInterface`, `ChannelContextInterface`, `Sylius\Component\Core\Model\Product`).

## Wiring source of truth (on top of Symfony's)

1. **Resource configuration** (`_sylius.yaml`, `sylius_*` keys): each `classes: model|repository|factory|form` override = an `extends` edge from the custom class to the Sylius one (`extend` in C4).
2. **Tagged extension points**: each custom service tagged `sylius.order_processor`, a promotion/shipping/tax tag… = a `realize` edge to the Sylius interface, plus a `uses` edge from the external Sylius orchestrator (e.g. the composite order processor) to it, with its priority in the edge label.
3. **State machines**: callbacks (winzou, 1.x) or Workflow listeners (2.x) as entry points (C3) labelled with the graph and transition.
4. **Grids, menus, fixtures suites**: configuration, summarised in the container description, not drawn as components.

## Containers (C2)

- Shop and admin are **one** web container (two interfaces) unless deployed apart; the API (`/api/v2`) is an interface of it.
- Payment providers, search engine (Elasticsearch/OpenSearch through a plugin), ERP/PIM connectors: `external` containers.

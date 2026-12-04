# Symfony — review

Symfony-specific review checklist, API Platform and front included. Layered on top of the generic `gm:review` dimensions. Assumes `core.md` is loaded. Consumed by `/gm:review` and `/gm:merge-review`.

## Performance & cacheability

- **N+1 Doctrine** — relations walked in a loop, a Twig template or a serialization without a fetch join (`leftJoin()` + `addSelect()`) in a dedicated repository method.
- **Eager loading done wrong** — `fetch: 'EAGER'` added to the mapping to fix one page; two to-many collections fetch-joined in one query (row explosion); `setMaxResults()` on a fetch-joined collection instead of Doctrine's `Paginator`; API Platform groups so wide that `force_eager` joins half the schema.
- **Over-hydration** — full entities loaded where ids, a count or a scalar projection suffice; `findAll()` on an unbounded table.
- **`flush()` in a loop**, or large sets processed in one request instead of `toIterable()` + `clear()` or Messenger.
- **Missing index** on a column newly used in a filter, a sort or a join (look at the migration).
- **HTTP cache** — headers set where the page is cacheable; a session started on a public page (response turns private); cached values with no invalidation path (tag, key, lifetime).
- Slow work done synchronously (mail, external API, export) that belongs in a Messenger handler.

## Standards

- Quality toolchain of `core.md` clean on the changed files: Rector (no pending change), PHP-CS-Fixer, phpcs PSR-12, **PHPStan level 8** — run them via the runner, don't eyeball.
- **Silenced findings** — a new PHPStan baseline entry, `ignoreErrors`, `@phpstan-ignore`, Rector `withSkip()` or phpcs exclusion without a comment justifying it: flag it.
- **House rule:** every function is **typed** (params + return) and carries a **docblock (HEREDOC)** — flag any function missing either.
- `declare(strict_types=1);` present; logic in a controller, command, handler or Twig template that belongs in a service.
- Container fetches (`$container->get()`), `new` of a service, static helpers instead of injection.
- Migrations: generated diff reviewed (defaults on existing rows, `down()`), no edit of an already-run migration.

## Security (app-level)

- **Access control** — new routes/actions/operations without a Voter, `#[IsGranted]`, `denyAccessUnlessGranted()` or an API Platform `security` expression; a check done on the role instead of the object.
- **Mass-assignment** — request data mapped onto an entity without a DTO/Form; Forms with `allow_extra_fields`; API Platform write groups exposing fields that shouldn't be writable; writable `LiveProp`s not validated.
- **Injection** — DQL/SQL built by concatenation instead of parameters; `|raw` on user-influenced data in Twig; untrusted input in `ExpressionLanguage`, `Process`, or file paths.
- **CSRF** on state-changing forms and actions; CORS widened (`allow_origin: '*'` with credentials).
- **Data exposure** — entities serialized without groups (password hashes, tokens, internal fields), verbose exception messages returned to the client.
- No secrets in code or in a versioned `.env`.

## Front

- Inline `<script>` or jQuery-style init instead of a Stimulus controller; code that breaks under Turbo page swaps.
- The project's asset pipeline respected (AssetMapper vs Encore, no second one introduced).
- Accessibility basics on new markup: labels, alt texts, heading order, focus.

## Language

- User-facing strings go through the **translator** (`trans()`, `|trans`, translatable messages, `validators` domain) — flag hardcoded strings, and new keys missing from a locale the project ships.
- Code (identifiers, comments, docblocks) in English.

> Dependency/advisory security (Symfony and bundle CVEs, maintained versions, prod configuration) is **not** here — that's `security.md`, consumed by `/gm:security`.

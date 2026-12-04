# Symfony — core (shared)

Baseline shared by every Symfony consumer (dev, review, security, archi). Load this first, then the caller's nature.

## Version line

- Supported lines: **6.4 LTS**, **7.x** (7.4 LTS), **8.x**. Read the real version in `composer.lock` (`symfony/framework-bundle`) and the Flex constraint `extra.symfony.require` in `composer.json` before using a feature: attributes such as `#[MapRequestPayload]`, `#[AsDecorator]`, `#[AsEventListener]` or the Scheduler component don't exist on every line.
- The PHP version is the one `composer.json` (`require.php`) and the runner's image pin — write code for that version, not the host's.
- API Platform: read `api-platform/*` in `composer.lock` (3.x or 4.x); the configuration and extension points differ between majors.

## Quality toolchain (house standard)

Four tools, each with its own job. Run them through the project runner (`${CLAUDE_PLUGIN_ROOT}/shared/runner.md`; usually `make rector`, `make php-cs-fixer`, `make phpstan`, `make phpcs`), never eyeball:

| Tool | Job | Expected configuration |
|---|---|---|
| **Rector** (`rector.php`) | Automated refactoring | PHP set of the project version (`withPhpSets()`), prepared sets `deadCode`, `codeQuality`, `typeDeclarations`; attribute sets `symfony` + `doctrine`; `SymfonySetList::SYMFONY_CODE_QUALITY`; `withImportNames(importShortClasses: false, removeUnusedImports: true)` |
| **PHP-CS-Fixer** (`.php-cs-fixer.dist.php`) | Formatting (owner of the style) | `@Symfony` + `@Symfony:risky` + the PHP migration set of the project version, risky allowed; `declare_strict_types`, `concat_space` one, `ordered_imports` alpha (class, function, const), `native_function_invocation` (compiler-optimized, namespaced), `trailing_comma_in_multiline` (arguments, arrays, match, parameters), `phpdoc_to_comment` off, `single_line_throw` off |
| **PHP_CodeSniffer** (`phpcs.xml.dist`) | PSR-12 safety net | `PSR12` + `Generic.Arrays.DisallowLongArraySyntax`; line length 180 as a **warning** only (`ignore_warnings_on_exit`), comments ignored |
| **PHPStan** (`phpstan.dist.neon`) | Static analysis | **level 8**, with `phpstan-symfony` and `phpstan-doctrine` (extension + rules) |

- Order: **Rector, then PHP-CS-Fixer** (Rector's output gets reformatted), then PHPStan and phpcs, then the tests. A typical Makefile groups them as `fix-codestyle: rector php-cs-fixer` and `qa: phpstan phpcs phpunit`.
- **Never silence a finding** to get green: no new entry in a PHPStan baseline or `ignoreErrors`, no `@phpstan-ignore`, no Rector `withSkip()`, unless the ticket justifies it — then the skip is narrowed to the file and carries a comment saying why.
- A project that lacks one of these files: say so and offer to add it with the configuration above; don't add it unasked in a feature change.

## Code conventions

- **`declare(strict_types=1);`** in every PHP file; typed signatures (params + return) and typed properties.
- **House rule:** every function is **typed** (params + return) and carries a **docblock (HEREDOC)**.
- **English** for all code: identifiers, comments, docblocks.
- **User-facing strings are translated** — `TranslatorInterface::trans()` in PHP, `|trans` / `{% trans %}` in Twig, translatable messages (`TranslatableMessage`, `t()`) for flashes and form labels, validation messages in the `validators` domain. Never hardcode a visible string.
- Configuration by **PHP attributes** (routes, Doctrine mapping, validation, services) when the project already does so; match the local idiom (YAML/XML on older code) rather than mixing styles in one area.
- **Match the local idiom** of the file and the folder; don't rewrite a working area just for style.

## Cache vocabulary

Shared vocabulary used both when building and when reviewing:

- **HTTP cache**: `Cache-Control` (`public`/`private`, `max-age`, `s-maxage`), `ETag` / `Last-Modified` with `isNotModified()`, `Vary`; `#[Cache]` attribute on controllers; ESI fragments for per-user parts of a shared page. A session started on the page makes the response private silently.
- **Application cache**: Cache component pools (`cache.app` or dedicated pools), `CacheInterface::get()` with a callback, **tags** for invalidation (`TagAwareCacheInterface`, `invalidateTags()`), explicit lifetime.
- **Doctrine**: metadata/query/result cache pools in prod; second-level cache only when the project already uses it.
- Every cached value needs a clear invalidation path (tag, key, lifetime) — say which one.

## Detection

Symfony is identified by `symfony/framework-bundle` in `composer.json` (see `${CLAUDE_PLUGIN_ROOT}/shared/stack-detect.md`); API Platform by `api-platform/core` or `api-platform/symfony`. Application code lives under `src/`, configuration under `config/`, templates under `templates/`, front assets under `assets/`, translations under `translations/`, migrations under `migrations/`.

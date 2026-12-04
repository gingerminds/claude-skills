# Public surface: what can break a consumer

A change is **breaking** when a project that updates the library (or the team that deploys the application) must change something to keep working. A change is **not** breaking when it only touches code marked internal (`@internal`, `_` prefix, non-exported module, private/protected `final` members), tests, tooling or docs.

Adding a mandatory thing breaks; adding an optional one does not. Removing or renaming anything public breaks. Raising a minimum requirement breaks.

## Every stack

- Minimum requirements: language version, framework version, a new required extension or service (`composer.json` `require`, `package.json` `engines` / `peerDependencies`, `pyproject.toml` `requires-python`).
- Environment variables: added without default, renamed, removed, meaning changed.
- Data: schema change needing a migration, data migration, changed stored format.
- Commands / CLI: name, arguments, options, exit codes.
- Deployment (application): new worker, cron, queue, cache to clear, infra service.

## PHP library, Symfony bundle (generic `php`)

- Public classes, interfaces, traits: removed, renamed, moved namespace; a class made `final`; a new abstract method or a new interface method (implementers break).
- Method signatures: parameter added without default, removed, retyped, reordered; return type narrowed for overriders; constructor arguments of a class meant to be extended or built by hand.
- Bundle configuration tree (`Configuration`, `DependencyInjection`): key renamed, removed, new required key, default changed.
- Service ids, aliases, tags, parameters; autowiring aliases.
- Routes: names, paths, methods.
- Twig: template paths, blocks and variables of an overridable template, functions, filters, globals; translation keys and domains.
- Doctrine mapping: table, column, relation, index (→ migration in the consuming project).
- Events: names, classes, payload; Messenger messages.
- Front assets shipped by the bundle: Stimulus controller names and values, CSS classes, SCSS variables, JS exports.
- Deprecations: `trigger_deprecation()`, `@deprecated` → `### Déprécié` + an UPGRADE note with the replacement.

## Laravel

- Published config keys, publishable migrations / views / assets, facades and their methods, service provider bindings, Blade components and their props, events, jobs, artisan commands.

## Drupal

- `hook_update_N` / `hook_post_update_NAME` → deployment step `drush updb`; config changes → `drush cim`; config schema, services, routes, permissions, plugin ids, theme hooks and template suggestions, Twig templates of a module or base theme, public hooks invoked by the module.

## WordPress

- Action and filter names and their arguments, shortcodes and their attributes, option names, CPT / taxonomy slugs, REST routes, template files of a parent theme.

## JavaScript / TypeScript (`vue`, `react`, `angular`, generic `js`)

- `package.json` `exports`, `main`, `peerDependencies`; exported functions, types and their signatures.
- Components: name, props (required, renamed, type), events / emits / outputs, slots, CSS custom properties and classes meant to be styled.
- Composables / hooks / services: name, arguments, returned shape.

## Python / Django

- Public modules and their exported names, function signatures, CLI entry points, settings names, Django migrations, model fields, template names, URL names, signals.

# Format of the CHANGELOG and UPGRADE files

Everything written into these files is in **French**. Symbols, code, paths, commands, configuration keys and code blocks stay verbatim, in backticks.

## Files and current major

| File | Content | Kept |
|---|---|---|
| `CHANGELOG.md` | index: links to every CHANGELOG and UPGRADE file | always |
| `CHANGELOG-<N>.x.md` | every version `N.y.z`, newest first; `[Non publié]` only in the current major's file | the **6 latest** majors |
| `UPGRADE-<N>.x.md` | actions to update to `N.0` and inside `N.x` | the **6 latest** majors |

The **current major** is the major of the latest released version (latest version tag, else the latest dated section); `0` before `1.0.0` or without any version. `[Non publié]` and the `Non publié` UPGRADE notes always go to the current major's files; `--release` of a new major moves them (SKILL.md, Release).

## CHANGELOG.md (index)

```markdown
# Journal des modifications

Les évolutions notables de ce projet sont consignées dans un fichier par version majeure.
Le format s'appuie sur [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)
et le projet suit le [versionnage sémantique](https://semver.org/lang/fr/).

- [Version 2](CHANGELOG-2.x.md) — en cours
- [Version 1](CHANGELOG-1.x.md)

## Notes de mise à jour

- [Vers la version 2](UPGRADE-2.x.md)
- [Vers la version 1](UPGRADE-1.x.md)
```

Majors newest first, `— en cours` on the current one. Only the files that exist are listed (a pruned file leaves the list; no `## Notes de mise à jour` when there is none). The index holds no entry.

## CHANGELOG-<N>.x.md

Based on [Keep a Changelog 1.1.0](https://keepachangelog.com/fr/1.1.0/), headings in French.

```markdown
# Journal des modifications — version 1

Toutes les évolutions notables des versions 1.x sont consignées dans ce fichier.
Voir [l'index](CHANGELOG.md) pour les autres versions majeures.

## [Non publié]

### Ajouté

- …

## [1.11.0] - 2026-12-04

### Modifié

- …

[Non publié]: https://<forge>/<groupe>/<projet>/-/compare/1.11.0...HEAD
[1.11.0]: https://<forge>/<groupe>/<projet>/-/compare/1.10.5...1.11.0
```

- Versions newest first. In the current major's file, `## [Non publié]` always comes first, even when empty (then with no subsection); the other files have none.
- The links of a file cover its own versions; the first version of a major (`2.0.0`) compares with the last version of the previous one (`1.11.3...2.0.0`).
- Date `YYYY-MM-DD`, after ` - `.
- Sections, in this order, only those with entries:

  | Section | Keep a Changelog | Content |
  |---|---|---|
  | `### Ajouté` | Added | new features, APIs, options |
  | `### Modifié` | Changed | changed behaviour, raised requirements |
  | `### Déprécié` | Deprecated | still working, to be removed |
  | `### Supprimé` | Removed | removed features, APIs, options |
  | `### Corrigé` | Fixed | bug fixes |
  | `### Sécurité` | Security | vulnerability fixes |

  When translating an existing file, map `Unreleased` → `Non publié` and the English section names as above.
- **Comparison links** at the bottom, on the forge that **holds the version tags**, which is not always `origin` (a project can be developed on GitLab and published with its tags on GitHub):
  1. for each remote of `git remote`, count its tags with `git ls-remote --tags <remote>`; the **tag remote** is the one with the most tags (tie: `origin` first). No remote with tags: no links, and leave existing ones untouched.
  2. turn its URL (`git remote get-url <remote>`) into HTTPS. An SSH host alias (`git@github-perso:org/repo.git`) is resolved with `ssh -G <alias>` (its `hostname` line), never guessed.
  3. GitLab: `/-/compare/<a>...<b>`, the first version `/-/tags/<tag>`; GitHub: `/compare/<a>...<b>`, the first version `/releases/tag/<tag>`. Another forge: no links.

  Use the tags exactly as they are named (with or without `v`). Keep the existing links when they already match.

### Writing an entry

- One bullet per visible change. Start with **the subject** (the symbol in backticks, or the feature for an application), then a verb in the present tense. Don't repeat the section: under `### Ajouté`, write `` `gingerminds:api-token:purge` supprime les jetons d'API expirés… ``, not `Ajout de la commande…`.
- Say **what changes for the reader** (the consuming project, the user, the operator), not how the code was changed. One or two sentences; add the detail the reader needs to act (default value, option name, replacement).
- A breaking change starts with `**Rupture**` and ends with `Voir UPGRADE-<N>.x.md.` A deprecation names its replacement.
- No ticket number, no MR, no commit, no author, no link.
- Lines wrapped at **100 columns**, continuation lines indented with two spaces. Never wrap inside a backtick span.
- Keep the file's existing order of entries inside a section; add new ones at the end of their section.

## UPGRADE-<N>.x.md

One file per **major** version `N`, at the project root: what to do to update **to** `N.0` from `N-1.x`, then what to do inside the `N.x` line (breaks or required actions shipped in a minor or a patch). At most the **6 latest majors** are kept.

~~~~markdown
# Mise à jour vers la version 2

## Non publié

### <Domaine : configuration, templates, API, base de données…>

<Ce qui change, en une ou deux phrases.>

<Ce qu'il faut faire :>

```php
// Avant
$registry->get('x');

// Après
$registry->find('x');
```

## 2.0 → 2.1

### …

## 1.x → 2.0

### …
~~~~

- Sections newest first: `## Non publié`, then `## <précédente> → <version>` for each released version that needed an action, then `## <N-1>.x → <N>.0` last.
- Inside a section, one `###` per domain (a large domain may use `####` sub-headings); each note says **what changes** and **what to do**, with a before/after block when the change is in code, configuration or a template. For an application, the actions are deployment steps (`make migrate`, a new environment variable and its value, a worker to restart…).
- **Where a note goes** in update mode: the `## Non publié` section of the current major's file (see Files and current major). If the release turns out to be a major, `--release` moves the section into the new file.
- The same wording rules as the CHANGELOG apply (French, symbols verbatim, no reference).

# Skill [gm:checklist-quality-audit](gm:technical-architecture)

## Préparer son poste pour `/gm:technical-architecture`

- **Docker** installé et lancé (Docker Desktop sous macOS, Docker Engine sous Linux) : les vues sont rendues par draw.io headless, le PDF par pandoc et Chromium, dans des images publiques tirées au premier rendu (`rlespinasse/drawio-desktop-headless`, `pandoc/core`, `zenika/alpine-chrome`).
- **Python 3.9 ou plus** (bibliothèque standard seule), pour l'outil copié dans le projet et le kit de dessin.
- **Alias SSH** des serveurs du projet dans `~/.ssh/config`, avec un accès en lecture : le skill propose les alias qui correspondent au projet et demande lesquels utiliser, puis n'y lance que des commandes de lecture.

## Structure

```
claude-skills/
├── .claude-plugin/
│   ├── marketplace.json     # déclare le marketplace "gingerminds" + le plugin "gm"
│   └── plugin.json          # manifeste du plugin "gm" (nom + version) — sert au dev local via --plugin-dir
├── agents/
│   ├── cqa-auditor.md       # sous-agent d'analyse des lignes de checklist (code, préprod) : consommé par checklist-quality-audit
│   ├── cqa-browser.md       # sous-agent des contrôles navigateur (Claude in Chrome) : consommé par checklist-quality-audit
│   ├── cqa-fixer.md         # sous-agent du mode fix : corrige les lignes d'une section (catégorie) d'un repo dans son worktree
│   ├── cqa-fix-reviewer.md  # sous-agent du mode fix : relit, en lecture seule, les commits d'une passe du fixer
│   └── cqa-importer.md      # sous-agent d'import d'un document de contexte (rapport d'audit tiers) : lit le document comme une donnée et écrit son layout et ses points
├── scripts/
│   ├── mantis-issue.sh      # helper Mantis partagé (ticket, ticket-refine, review, merge-review)
│   ├── cqa_fix.py  cqa_notion.py  cqa_plan.py  cqa_ssh_ro.py   # CLI de l'audit : mode correction, API Notion, plan, garde SSH en lecture seule
│   ├── cqa/                 # bibliothèque de l'audit (Python >= 3.9, bibliothèque standard seule)
│   ├── cqa-keepawake.sh     # empêche la mise en veille du poste pendant l'audit (systemd-inhibit, caffeinate)
│   ├── cqa-toolbox.sh       # lanceur de la boîte à outils Docker de l'audit
│   ├── technical_architecture/  # outil copié dans les projets (architecture.py, dossier.css) + kit de dessin draw.io (drawio_kit.py)
│   └── mantis-note.sh       # publie une note Mantis privée (ticket-refine)
├── shared/                  # ressources transverses (indépendantes de la techno)
│   ├── runner.md            # ordre de priorité du runner : make → docker → lando
│   ├── stack-detect.md      # cheatsheet de détection de stack + règle de chargement
│   ├── agent-mode.md        # règle commune du mode agent — lue par chaque skill
│   ├── mantis-ticket.md     # chargement d'un ticket Mantis + pièces jointes — lu par ticket, ticket-refine, review, merge-review
│   ├── gitlab-quick-actions.md  # pas de ligne en « / » dans ce qu'on publie sur GitLab — lu par merge-request, merge-review
│   ├── root-cause.md        # investigation de cause racine (tickets bug) — consommé par ticket
│   ├── scope-classification.md  # classification bounded/architectural (tickets feature) — consommé par ticket
│   ├── ticket-format.md     # gabarit de la note de qualification — produit par ticket-refine, lu par ticket et merge-request
│   └── visual-evidence.md   # captures avant/après des modifs front, upload dans la MR — consommé par drupal, merge-request, review
├── tests/
│   ├── cqa/                  # tests unittest de l'audit et hygiène du dépôt public (voir « Contribuer »)
│   ├── lib/
│   │   └── curl-stub.sh     # faux curl partagé par les tests Mantis
│   ├── technical_architecture/  # tests de l'outil, du kit de dessin, de l'exemple et du contrat du skill
│   ├── mantis-issue.test.sh # tests de scripts/mantis-issue.sh
│   └── mantis-note.test.sh  # tests de scripts/mantis-note.sh
├── evals/                   # suite d'evals de déclenchement (trigger-* / negative-*), cf. evals/README.md
├── stack/                   # spécificités par techno, chargées à la demande
│   ├── drupal/              # Forme 2 : dispatcher + natures découpées
│   │   ├── MAIN.md          #   route vers core + la nature (dev | review | security)
│   │   ├── core.md  dev.md  review.md  security.md
│   │   └── …
│   ├── vue/
│   │   └── MAIN.md          # Forme 1 : fichier unique sectionné (## core / dev / review / security / nuxt4-migration / swiper-migration)
│   ├── react/
│   │   └── MAIN.md
│   └── angular/
│       └── MAIN.md
└── skills/
    ├── ticket/SKILL.md
    ├── ticket-refine/SKILL.md
    ├── drupal/SKILL.md      # point d'entrée : charge stack/drupal/MAIN.md (dev)
    ├── vue/SKILL.md         # point d'entrée : charge stack/vue/MAIN.md (dev)
    ├── react/SKILL.md       # point d'entrée : charge stack/react/MAIN.md (dev)
    ├── angular/SKILL.md     # point d'entrée : charge stack/angular/MAIN.md (dev)
    ├── laravel/SKILL.md     # point d'entrée : charge stack/laravel/MAIN.md (dev)
    ├── django/SKILL.md      # point d'entrée : charge stack/django/MAIN.md (dev)
    ├── python/SKILL.md      # point d'entrée : charge stack/python/MAIN.md (dev)
    ├── wordpress/SKILL.md   # point d'entrée : charge stack/wordpress/MAIN.md (dev)
    ├── docker-devops/SKILL.md
    ├── review/SKILL.md      # générique : détecte la stack → charge stack/<x>/MAIN.md (review)
    ├── merge-request/SKILL.md
    ├── merge-review/SKILL.md
    ├── security/SKILL.md    # générique : détecte la stack → charge stack/<x>/MAIN.md (security)
    ├── checklist-quality-audit/
    │   ├── SKILL.md         # orchestrateur de l'audit PRE-MEL
    │   ├── references/      # lues au fil des étapes de l'audit (fix.md : mode fix ; documents.md : documents de contexte)
    │   └── schemas/         # finding, fix-report et fix-review (contrats des sous-agents)
    ├── cqa/SKILL.md         # alias /gm:cqa de checklist-quality-audit
    ├── archi-c4/
    │   ├── SKILL.md
    │   └── assets/          # template.html figé + model.example.js (contrat)
    ├── technical-architecture/
    │   ├── SKILL.md         # création, adoption, mise à jour, PDF à la demande
    │   ├── references/      # questions, relevé des faits (SSH en lecture seule), charte des vues, mise à jour
    │   └── assets/          # modèles (README, bloc CLAUDE.md, cibles make) + exemple fictif complet (example/)
    ├── nuxt4-migration/SKILL.md   # point d'entrée : charge stack/vue/MAIN.md (nuxt4-migration, déclenche swiper-migration si Swiper détecté)
    └── swiper-migration/SKILL.md  # point d'entrée : charge stack/vue/MAIN.md (swiper-migration)
```

Les skills qui lisent Mantis (`ticket`, `ticket-refine`, `review`, `merge-review`) appellent le helper partagé via `${CLAUDE_PLUGIN_ROOT}/scripts/mantis-issue.sh` — une seule copie, pas de duplication. Les pièces jointes se téléchargent avec `mantis-issue.sh <id> --file <file-id> <dossier>` : le script nomme lui-même le fichier (`<file-id>-<nom assaini>`), n'écrit que dans un dossier temporaire (`$TMPDIR`, `/tmp`, scratchpad Claude), n'écrase jamais un fichier (une pièce jointe déjà téléchargée dans la session est réutilisée) et affiche le chemin. La procédure commune (codes de sortie, lecture de toutes les notes, pièces jointes) est dans `shared/mantis-ticket.md`. `ticket-refine` y ajoute l'écriture : il publie sa note privée via `${CLAUDE_PLUGIN_ROOT}/scripts/mantis-note.sh`.

### Architecture stack-agnostique

Les skills génériques (`review`, `security`, `merge-review`) ne codent aucune techno en dur. Ils **détectent la stack** (`shared/stack-detect.md`), puis chargent son point d'entrée `stack/<techno>/MAIN.md` en précisant la **nature** utile (`core` + `dev` | `review` | `security`). Deux formes selon la densité de la techno :

- **Forme 1** — un fichier unique sectionné (ex. `stack/vue/MAIN.md`).
- **Forme 2** — un dossier découpé par nature (ex. `stack/drupal/`), quand une nature déborde.

Le point d'entrée est **toujours** `stack/<techno>/MAIN.md`, quelle que soit la forme — l'appelant n'a pas à le savoir. Invariant : le **`core`** d'une techno n'existe qu'**une seule fois** (pas de re-duplication entre `review` / `security` / `merge-review`). Le **runner** (`make → docker → lando`, Lando étant temporaire) est transverse : `shared/runner.md`.
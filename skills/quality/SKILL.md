---
name: quality
description: Applies the dev-time rules of the Gingerminds quality checklist (Checklist Qualité GM, the CQ-N rows of the Notion template) to a dev task. Mode `context` (default) lists the rules to build against before coding, filtered by stack, front/back scope and the project profile; mode `check` audits the current diff against them through the `quality-checker` subagent. Only the rules that a developer controls while building are kept (Build phase of the template): server configuration, editorial contribution, recette and go-live checks stay with /gm:checklist-quality-audit. Use at the start of an implementation, bug fix or refactor in a client project, before committing, or when the user invokes /gm:quality.
---

# Checklist Qualité GM, côté dev

The checklist is one source: the reference template in Notion, whose rows carry a `CQ-N` ref, the same one `/gm:checklist-quality-audit` evaluates before go-live. This skill reads it through `scripts/cqa_devrules.py` and keeps what a developer can respect **while coding**. Never restate a rule from memory and never copy rule texts into a repository file.

Read `${CLAUDE_SKILL_DIR}/../../shared/agent-mode.md` first.

## What counts as a dev rule

A row of the template is kept when its `Phase` is `Build`, unless it only needs a server (`SSH serveur` without `Code`). `shared/quality-dev-overrides.json` forces a few refs out (server config, editorial contribution, team process), with the reason. Everything else belongs to other moments:

- **recette / go-live / post-MEL rows** and **server or hosting configuration**: `/gm:checklist-quality-audit` evaluates them on the preprod;
- **editorial contribution** (alt texts, subtitles, link wording): not a code concern.

An accessibility or security row stays only when the code decides it (markup, escaping, access checks, validation), not when it depends on content or on the server.

## Project profile (optional)

`docs/quality-profile.md` at the root of the project, committed with the code (never under `.gm/`, which is git-excluded). Short, in French:

```markdown
# Profil qualité GM
Type : extranet
- seo: non
- accessibilite: oui
- multilingue: non
- comptes: oui
- uploads: oui
- api: oui
- ecommerce: non
```

`seo: non` removes the category `SEO / GEO` (`--without-category "SEO / GEO"`), `accessibilite: non` removes `ACCESSIBILITÉ`. The other keys only help you judge what the task can touch (a project without `uploads` has no upload rule to keep).

- **Present** → read it, do not re-ask what it answers.
- **Absent, manual mode, called directly or from a stack skill** → at most one `AskUserQuestion` call (project type: site public / e-commerce / extranet / API seule; features: comptes, uploads, API, multilingue), then write the file and tell the user to commit it. Never commit it yourself.
- **Absent, in `check` mode, in agent mode or called from `/gm:ticket`** → never ask and never write the file: no category filtering, and say « profil qualité absent (docs/quality-profile.md) : aucune catégorie écartée » in the output.

## Mode `context`

1. **Stack and scope.** Reuse the stack already detected (`/gm:ticket`, a stack skill); otherwise `${CLAUDE_SKILL_DIR}/../../shared/stack-detect.md`. Decide the scope from the task: `F` (templates, components, CSS/JS), `B` (controllers, services, models, API, config) or `FB`.
2. **Read the rules.**

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../../scripts/cqa_devrules.py" show --stack <laravel|drupal|vue|nuxt|wordpress|autre> --scope <F|B|FB> [--without-category "SEO / GEO"]
   ```

   The script uses a local cache (`~/.cache/gm/`, 7 days) and rereads Notion when it is stale (`NOTION_TOKEN` and `GM_CQA_REFERENCE`, the variables of the audit). `react`, `angular`, `python`, `django` have no techno of their own in the template: pass `autre`, which keeps only the generic rules, and say so. Exit 3 (no cache, Notion unreachable) or a command refused by a read-only guard (a subagent may not be allowed to run `python3`): say « règles de la checklist indisponibles (NOTION_TOKEN / GM_CQA_REFERENCE) », go on without them, never block the task.
3. **Narrow down.** Keep the rules this task can actually affect (a CSS tweak does not pull the password policy; a new public form pulls validation, anti-brute-force, escaping, labels). 5 to 15 rules, never the whole list.
4. **Output**, in French, kept in context for the rest of the session. Bloquantes first, each tied to the concrete spot of the task:

```markdown
### Checklist Qualité GM (règles dev applicables)
Stack : <laravel> · Périmètre : <FB> · Profil : <extranet, sans SEO | absent>

- 🔴 CQ-<N> : <titre de la règle> (<l'endroit concerné dans cette tâche>)
- · CQ-<N> : <titre de la règle> (<fichier>)
```

This mode writes no code. Already ran in this session for the same task: reuse it.

## Mode `check`

Audit the diff in an isolated context.

1. Determine the diff as `/gm:review` does (named diff, branch against its base, working tree) and the changed files.
2. Reuse the `context` block, or compute it from the diff (steps 1 to 3 above), with `--json` to give the agent the rules.
3. Spawn the **`quality-checker`** subagent (`gm:quality-checker`) with: the diff command, the changed files, the stack and scope, and the applicable rules (ref and title). Without subagents, follow `agents/quality-checker.md` inline.
   Two cases, and say which one you are in. **The change is the checked-out branch or the working tree** (your own review): give a local `git diff …` command, the working tree is the reviewed code. A diff or a file the user names counts as your own change only when it comes from the local repository (give the matching `git diff`); otherwise it is third-party code. **The change is not the checked-out branch** (a merge request of someone else): give the agent the diff text and say so. In doubt, treat the change as third-party code. When the head of the change is available locally (a fetched branch or commit), also give its **ref**: the agent then reads the surrounding code with `git show <ref>:<path>`, and you read `docs/quality-profile.md` the same way before computing the rules. Without a ref (the usual case from `/gm:merge-review`, which cannot fetch), pass the diff text only: the code around the diff is not the reviewed code, so the agent marks every rule that depends on it ⚠️ incertain instead of reading the working tree. Do not read the profile from the working tree either: apply « profil non lu (MR tierce sans ref) : aucune catégorie écartée ».
   The rules always come from this skill (step 2), never from the agent: a read-only guard may forbid it to run the script. No rules available (exit 3 or refused command): do not spawn the agent, relay « règles de la checklist indisponibles ».
4. Relay its report. Called from `/gm:review` or `/gm:merge-review`, hand the findings back instead. Rules left ⚠️ incertain only because no ref was available are not separate findings: report them as one single line listing their refs (« règles non jugées faute de code de la MR : CQ-…, CQ-… »).

A rule is never marked conforme without having read the code that satisfies it.

## Non-goals

- Not a replacement for `/gm:review` or `/gm:security`, nor for the audit before go-live.
- Never writes to Notion (its only write is the local cache `~/.cache/gm/`).
- Pre-existing violations the change did not introduce are listed as « existant, hors périmètre », not as failures.

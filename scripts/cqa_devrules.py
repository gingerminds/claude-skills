#!/usr/bin/env python3
"""Checklist rules to keep in mind while coding, read from Notion and cached locally.

Commands: `refresh` rereads the reference template and rewrites the local cache, `show` prints
the rules of a techno and a scope (refreshing a missing or stale cache when NOTION_TOKEN and
GM_CQA_REFERENCE are set). The cache lives outside any repository.

Exit codes: 0 success, 2 environment or usage, 3 rules unavailable (no cache, Notion unreachable).
"""
import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

from cqa import devrules
from cqa.notion_api import NotionClient, NotionError
from cqa.notion_read import load_rows, resolve

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_UNAVAILABLE = 3

OVERRIDES = Path(__file__).resolve().parent.parent / "shared" / "quality-dev-overrides.json"
DEFAULT_MAX_AGE_DAYS = 7


def cache_path() -> Path:
    """Return the cache file: ${XDG_CACHE_HOME:-~/.cache}/gm/quality-dev-rules.json."""
    base = os.environ.get("XDG_CACHE_HOME", "").strip() or str(Path.home() / ".cache")
    return Path(base) / "gm" / "quality-dev-rules.json"


def read_cache(path: Path) -> Optional[dict]:
    """Return the cache document, or None when it is absent or unreadable."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def refresh(path: Path, client=None) -> dict:
    """Read the reference template, write the cache and return it.

    Raises RuntimeError with a message for the lead when the environment is incomplete, and
    NotionError when Notion fails.
    """
    token = os.environ.get("NOTION_TOKEN", "").strip()
    reference = os.environ.get("GM_CQA_REFERENCE", "").strip()
    if client is None and not (token and reference):
        raise RuntimeError("NOTION_TOKEN ou GM_CQA_REFERENCE absent de l'environnement.")
    client = client or NotionClient(token)
    source = resolve(client, reference)
    rows = load_rows(client, source["data_source_id"], "")
    overrides = devrules.load_overrides(OVERRIDES)
    cache = devrules.build_cache(rows, overrides, key=devrules.cache_key(overrides, reference))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    except OSError as error:
        print(f"Cache non écrit ({error}) : règles lues sans cache.", file=sys.stderr)
    return cache


def current_key() -> Optional[str]:
    """Return the cache key of the current plugin overrides and template.

    None when GM_CQA_REFERENCE is unset: the key is then not compared, the age alone decides
    (the template cannot be reread anyway).
    """
    reference = os.environ.get("GM_CQA_REFERENCE", "").strip()
    if not reference:
        return None
    return devrules.cache_key(devrules.load_overrides(OVERRIDES), reference)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cqa_devrules.py", description="Règles de la checklist à garder en tête en dev."
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="commande")
    sub = commands.add_parser("refresh", help="relit le modèle Notion et réécrit le cache local")
    sub.set_defaults(handler=_cmd_refresh)
    sub = commands.add_parser("show", help="affiche les règles d'une techno et d'un périmètre")
    sub.add_argument("--stack", default="", help="laravel, drupal, vue, nuxt, wordpress ; autre = règles génériques")
    sub.add_argument("--scope", default="FB", help="F (front), B (back) ou FB (défaut)")
    sub.add_argument(
        "--without-category",
        action="append",
        default=[],
        metavar="NOM",
        help="catégorie Notion à écarter (ex. « SEO / GEO »), répétable",
    )
    sub.add_argument("--max-age-days", type=float, default=DEFAULT_MAX_AGE_DAYS)
    sub.add_argument("--json", action="store_true", help="sortie JSON au lieu de Markdown")
    sub.set_defaults(handler=_cmd_show)
    return parser


def _cmd_refresh(args, client) -> int:
    cache = refresh(cache_path(), client)
    print(json.dumps({"rules": len(cache["rules"]), "cache": str(cache_path())}, ensure_ascii=False))
    return EXIT_OK


def _cmd_show(args, client) -> int:
    path = cache_path()
    cache = read_cache(path)
    if not devrules.is_fresh(cache, args.max_age_days, key=current_key()):
        try:
            cache = refresh(path, client)
        except (RuntimeError, NotionError, ValueError) as error:
            if not devrules.is_fresh(cache, float("inf")):
                print(f"Règles indisponibles : {error}", file=sys.stderr)
                return EXIT_UNAVAILABLE
            print(f"Cache périmé gardé, relecture impossible : {error}", file=sys.stderr)
    techno = devrules.techno_for(args.stack)
    rules = devrules.select(cache["rules"], techno, args.scope, args.without_category)
    if args.json:
        print(json.dumps(rules, ensure_ascii=False, indent=2))
    else:
        print(devrules.render(rules, techno, args.scope))
    return EXIT_OK


def main(argv, *, client=None) -> int:
    """Run one command and return its exit code."""
    try:
        args = _build_parser().parse_args(argv)
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else EXIT_USAGE
    try:
        return args.handler(args, client)
    except (RuntimeError, NotionError, ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return EXIT_UNAVAILABLE


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

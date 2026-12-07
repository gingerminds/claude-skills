"""Selection of the checklist rules a developer keeps in mind while coding.

The checklist lives in Notion (the reference template of the audit). This module keeps the rows
that matter at build time and drops what belongs to the server, to the editorial contribution
or to the later phases (recette, go-live). Nothing of the checklist is stored in the repository:
only the refs of the manual overrides are (shared/quality-dev-overrides.json).
"""
import hashlib
import json
import time
from pathlib import Path
from typing import Optional

from cqa.categories import fold
from cqa.checklist import ref_label

BUILD_PHASE = "Build"
SERVER_TOOL = "SSH serveur"
CODE_TOOL = "Code"
KNOWN_TECHNOS = ("Laravel", "Drupal", "Nuxt", "Wordpress")
STACK_TECHNO = {
    "laravel": "Laravel",
    "drupal": "Drupal",
    "vue": "Nuxt",
    "nuxt": "Nuxt",
    "wordpress": "Wordpress",
}
SECTIONS = {"F": "Front", "B": "Back"}
CACHE_VERSION = 1
KEPT_FIELDS = ("ref", "title", "category", "subcategory", "blocking", "sections", "technos")


def load_overrides(path: Path) -> dict:
    """Return {"include": {ref: reason}, "exclude": {ref: reason}} read from the JSON file.

    A missing or malformed file gives no override: the base selection then applies alone.
    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"include": {}, "exclude": {}}
    result = {"include": {}, "exclude": {}}
    for kind in result:
        entries = data.get(kind) if isinstance(data, dict) else None
        if isinstance(entries, dict):
            result[kind] = {int(ref): str(why) for ref, why in entries.items() if str(ref).isascii() and str(ref).isdecimal()}
    return result


def is_dev_rule(row: dict, overrides: Optional[dict] = None) -> bool:
    """Return True when the row is a rule to build against.

    Base rule: the row belongs to the Build phase, and is not a server-only check (it needs
    "SSH serveur" without "Code"). The overrides then force a ref in or out.
    """
    overrides = overrides or {}
    ref = row.get("ref")
    if ref in (overrides.get("exclude") or {}):
        return False
    if ref in (overrides.get("include") or {}):
        return True
    if BUILD_PHASE not in (row.get("phases") or []):
        return False
    tools = row.get("tools") or []
    return not (SERVER_TOOL in tools and CODE_TOOL not in tools)


def slim(row: dict) -> dict:
    """Return the row reduced to the fields kept in the local cache."""
    return {key: row.get(key) for key in KEPT_FIELDS}


def cache_key(overrides: Optional[dict], reference: str) -> str:
    """Return a short digest of what the selection depends on: the overrides and the template.

    The reference is hashed, never stored. A cache built with another key is stale.
    """
    payload = json.dumps(overrides or {}, sort_keys=True) + "|" + (reference or "")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def build_cache(
    rows: list, overrides: Optional[dict], now: Optional[float] = None, key: str = ""
) -> dict:
    """Return the cache document: the dev rules with a ref, in the order of the template."""
    kept = [slim(row) for row in rows if row.get("ref") is not None and is_dev_rule(row, overrides)]
    return {
        "version": CACHE_VERSION,
        "key": key,
        "fetched_at": int(time.time() if now is None else now),
        "rules": kept,
    }


def is_fresh(
    cache: Optional[dict],
    max_age_days: float,
    now: Optional[float] = None,
    key: Optional[str] = None,
) -> bool:
    """Return True when the cache is readable, younger than max_age_days and, when key is
    given, built with that key."""
    if not isinstance(cache, dict) or cache.get("version") != CACHE_VERSION:
        return False
    if key is not None and cache.get("key") != key:
        return False
    fetched = cache.get("fetched_at")
    if not isinstance(fetched, (int, float)) or not isinstance(cache.get("rules"), list):
        return False
    age = (time.time() if now is None else now) - fetched
    return 0 <= age <= max_age_days * 86400


def techno_for(stack: Optional[str]) -> Optional[str]:
    """Return the checklist techno of a stack name (vue, laravel...), None for the others."""
    return STACK_TECHNO.get((stack or "").strip().lower())


def select(
    rules: list,
    techno: Optional[str],
    scope: str = "FB",
    without_categories: Optional[list] = None,
) -> list:
    """Return the rules that apply to a techno, a scope and the categories the project keeps.

    techno None (react, angular, python, django...) keeps the generic rules, those listed for
    every known techno. scope is "F", "B" or "FB". without_categories holds the Notion names of
    the categories the project profile removes.
    """
    wanted = {SECTIONS[letter] for letter in scope.upper() if letter in SECTIONS} or set(
        SECTIONS.values()
    )
    dropped = {fold(name) for name in (without_categories or [])}
    kept = []
    for rule in rules:
        technos = set(rule.get("technos") or [])
        # No techno listed means the rule applies to every stack, as in the audit.
        if technos:
            if techno is None:
                if not {fold(name) for name in KNOWN_TECHNOS} <= {fold(name) for name in technos}:
                    continue
            elif fold(techno) not in {fold(name) for name in technos}:
                continue
        if not wanted & set(rule.get("sections") or []):
            continue
        if fold(rule.get("category")) in dropped:
            continue
        kept.append(rule)
    return kept


def render(rules: list, techno: Optional[str], scope: str) -> str:
    """Return the rules as a compact Markdown list, blocking ones first, grouped by category."""
    lines = [
        f"Règles Build de la Checklist Qualité GM · techno : {techno or 'générique'} · "
        f"périmètre : {scope.upper()} · {len(rules)} règles"
    ]
    for blocking in (True, False):
        subset = [rule for rule in rules if bool(rule.get("blocking")) is blocking]
        if not subset:
            continue
        lines.append("")
        lines.append("Bloquantes à la mise en ligne" if blocking else "Non bloquantes")
        by_category: dict = {}
        for rule in subset:
            by_category.setdefault(rule.get("category") or "Autre", []).append(rule)
        for category, members in by_category.items():
            lines.append(f"### {category}")
            for rule in members:
                lines.append(f"- {ref_label(rule['ref'])} {rule.get('title') or ''}".rstrip())
    return "\n".join(lines)

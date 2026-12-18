from collections import defaultdict
from hashlib import sha256
import json
import re
from dataclasses import dataclass
from pathlib import Path

from src.ingestion.clean import normalize_name


INFOBOX_PATTERN = re.compile(r"\{\{\s*(infobox[ _][^|{}\n]+)", re.I)
CATEGORY_PATTERN = re.compile(r"\[\[\s*category\s*:\s*([^|\]\n]+)", re.I)

EXCLUDED_SOURCES = (
    "netflix", "the hexer", "in the comics", "the witcher adventure game",
    "the witcher battle arena", "monster slayer", "gra wyobraźni", "ronin",
)
LORE_SOURCES = (
    "the witcher ", "the witcher 2 ", "the witcher 3 ", "thronebreaker ",
    "gwent characters", "hearts of stone ", "blood and wine ",
    "the price of neutrality ", "the last wish ", "sword of destiny ",
    "blood of elves ", "time of contempt ", "baptism of fire ",
    "the tower of the swallow ", "the lady of the lake ",
    "season of storms ", "crossroads of ravens ",
    "something ends, something begins ",
)

TEMPLATE_GROUPS = {
    "quest": {"infobox quest1", "infobox quest2", "infobox quest3"},
    "character": {"infobox character"},
    "region": {"infobox kingdom"},
    "location": {"infobox location"},
    "organization": {"infobox organization", "infobox family"},
    "creature": {"infobox bestiary", "infobox race", "infobox animal"},
    "event": {"infobox conflict"},
    "concept": {"infobox magic", "infobox religion", "infobox occupation"},
}

@dataclass(frozen=True)
class ArticleMetadata:
    templates: frozenset[str]
    categories: frozenset[str]


def load_selection_config(path: Path) -> dict:
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    if any(n < 0 for n in config["quotas"].values()):
        raise ValueError("Invalid quota")
    return config


def extract_templates(text: str) -> frozenset[str]:
    return frozenset(normalize_name(x) for x in INFOBOX_PATTERN.findall(text))


def extract_categories(text: str) -> frozenset[str]:
    return frozenset(normalize_name(x) for x in CATEGORY_PATTERN.findall(text))


def extract_metadata(text: str) -> ArticleMetadata:
    return ArticleMetadata(extract_templates(text), extract_categories(text))


def is_excluded_article(title: str, metadata: ArticleMetadata, config: dict) -> bool:
    name = normalize_name(title)
    suffixes = tuple(normalize_name(s) for s in config["excluded_title_suffixes"])
    if title in config["excluded_titles"] or name.endswith(suffixes):
        return True
    if any(x.lower() in name for x in config["excluded_title_fragments"]):
        return True
    if any(c == "yrrhedes" or c.startswith("yrrhedes ") for c in metadata.categories):
        return True
    if title in config["title_classes"]:
        return False

    if metadata.templates.intersection(config["excluded_templates"]):
        return True

    if any(c.endswith("crafting components") for c in metadata.categories):
        return True

    # Mixed pages can describe both the original character and an adaptation.
    outside = {
        c for c in metadata.categories if any(s in c for s in EXCLUDED_SOURCES)
    }
    supported = any(
        c.startswith(LORE_SOURCES) for c in metadata.categories - outside
    )
    return bool(outside) and not supported


def classify_article(title: str, metadata: ArticleMetadata, config: dict) -> str | None:
    if title in config["artifacts"] or title in config["reserve_artifacts"]:
        return "artifact"
    if title in config["title_classes"]:
        return config["title_classes"][title]

    for group, templates in TEMPLATE_GROUPS.items():
        if metadata.templates & templates:
            return group

    # Ordinary equipment requires a separate review for narrative value.
    if any(t.startswith("infobox item") for t in metadata.templates):
        return None

    categories = metadata.categories
    if "witcher schools" in categories:
        return "organization"
    if "magic" in categories or "witcher culture" in categories:
        return "concept"
    if categories & {"creatures", "vampires"}:
        return "creature"
    if categories & {"kingdoms", "regions"}:
        return "region"
    if any(c.endswith(("battles", "wars", "pogroms")) for c in categories):
        if "thronebreaker battles" not in categories:
            return "event"
    return None


@dataclass(frozen=True)
class Candidate:
    page_id: int
    title: str
    category: str
    length: int


def calculate_priority(item: Candidate, config: dict) -> int:
    if item.title in config["priority_titles"]:
        return 100
    if item.title in config["artifacts"] or item.title in config["title_classes"]:
        return 90
    if item.title in config["reserve_artifacts"]:
        return 0
    # Cap the length bonus so the longest articles do not dominate.
    return min(item.length // 500, 5)


def select_candidates(items: list[Candidate], config: dict) -> list[Candidate]:
    quotas = config["quotas"]
    if len({x.page_id for x in items}) != len(items):
        raise ValueError("Duplicate page IDs")

    def rank(item: Candidate) -> tuple[int, str, int]:
        key = f"{config['seed']}:{item.page_id}".encode()
        return -calculate_priority(item, config), sha256(key).hexdigest(), item.page_id

    groups = defaultdict(list)
    for item in sorted(items, key=rank):
        groups[item.category].append(item)

    selected = []
    overflow = []
    for category, quota in quotas.items():
        group = groups[category]
        selected.extend(group[:quota])
        if category != "artifact":
            overflow.extend(group[quota:])

    missing = sum(quotas.values()) - len(selected)
    if missing > len(overflow):
        raise ValueError("Insufficient candidates for the requested corpus size")
    selected.extend(sorted(overflow, key=rank)[:missing])
    return selected

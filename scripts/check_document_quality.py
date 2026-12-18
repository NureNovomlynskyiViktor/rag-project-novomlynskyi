"""Check exported documents and flag possible quotations for human review."""

import json
import re
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.ingestion.clean import QUOTED_TEXT, clean_text
from src.ingestion.extract import extract_archive, iter_articles
from src.ingestion.select import extract_metadata, is_excluded_article, load_selection_config


ROOT = Path(__file__).resolve().parents[1]
FLAGS = {
    "source sections": re.compile(
        r"^(?:Map description|[^\n]*(?:Digital Artbook description|cut content|leaked materials))$",
        re.I | re.M,
    ),
    "scene paths": re.compile(r"\.w2scene\b", re.I),
    "heading markers": re.compile("\ue000"),
    "Iorweth dialogue": re.compile("Have you heard the latest rumors about Iorveth"),
    "quotation markers": re.compile(r"\[quotation omitted\]", re.I),
    "language links": re.compile(r"^[a-z]{2,3}(?:-[a-z0-9]+)*:\S", re.M),
    "markup": re.compile(r"\[\[|\{\{|<ref\b|<table\b", re.I),
    "unwanted headings": re.compile(r"^(?:Combat tactics|Tips|Quotes|Journal entr(?:y|ies)|Objectives)$", re.M | re.I),
    "adaptation markers": re.compile(r"\b(?:Netflix|The Hexer|TV series)\b", re.I),
}
# Recheck the original cases even if the new sample no longer contains them.
CASES = {
    "Yew Trees": (["Tukaj Hills"], []),
    "Alzur": (["Cosimo Malaspina"], []),
    "Ifrit": (["Plane of Fire"], ["leaked materials", "Stone cage"]),
    "Iorweth": (["Marcin Momot later confirmed"], ["latest rumors about Iorveth", ".w2scene", "worm food for years"]),
    "Marti Södergren": (["Battle of Brenna"], []),
    "Aretuza": (["Thanedd coup"], ["\nStaff\n", "\nAlumni\n"]),
    "Aedd Gynvael": (["Winter Queen"], []),
    "Ebbing": (["Nilfgaardian Empire"], ["\nSettlements"]),
    "Loc Muinne forest": (["Crown Witness"], ["Digital Artbook", "our artists"]),
    "Sansretour Valley": (["Toussaint"], ["Map description", "Book locations"]),
    "Tomira's hut": (["If Radovid wins the war:"], ["\nar:", "\nru:"]),
    "Iola": (["Melitele"], ["TV series", "following episodes"]),
    "Drowner": (["The Last Wish"], ["tight-lipped", "Combat tactics"]),
    "Carthia van Canten": (["If Geralt takes part in the tournament:"], ["fixed in."]),
    "Green dragon": (["Myrgtabrakke"], ["described in,"]),
    "Kaer Trolde": (["Clan an Craite"], []),
    "Cemetery Island": (["The Cemetaur Contract"], ["\ncs:", "\nhu:"]),
    "Aerondight": (["Lady of the Lake"], ["Take this sword", "damage boost", "Tips"]),
    "Travik": (["If Geralt freed the Ghost in the Tree:",
                "If Geralt killed the Ghost in the Tree:"], ["es:Travik", "\nru:"]),
}


def main():
    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    config = load_selection_config(ROOT / "config/selection.json")
    paths = settings["paths"]
    with (ROOT / paths["documents"]).open(encoding="utf-8") as source:
        docs = [json.loads(line) for line in source]
    exported = {d["page_id"]: d for d in docs}
    if len(exported) != len(docs) or len(docs) != settings["corpus"]["target_documents"]:
        raise ValueError("Check document count and IDs")

    seen = set()
    checked = set()
    excluded = []
    xml = extract_archive(ROOT / paths["raw_data"])
    for article in iter_articles(xml):
        title = article.title
        if article.page_id in exported:
            seen.add(article.page_id)
            if is_excluded_article(title, extract_metadata(article.text), config):
                excluded.append(title)
        if title == "Kreza":
            if not is_excluded_article(title, extract_metadata(article.text), config):
                raise ValueError("Kreza must be excluded")
            checked.add(title)
        if title in CASES:
            text = clean_text(article.text)
            required, forbidden = CASES[title]
            if any(x not in text for x in required) or any(x in text for x in forbidden):
                raise ValueError(f"Review cleaning for {title}")
            if article.page_id in exported and exported[article.page_id]["text"] != text:
                raise ValueError(f"Rebuild documents.jsonl: {title}")
            checked.add(title)
    if seen != set(exported) or len(checked) != len(CASES) + 1 or excluded:
        raise ValueError(f"Check XML and exclusions: {excluded}")

    print("Review cases passed:", len(checked))
    print("Documents checked:", len(docs))
    counts = Counter()
    with NamedTemporaryFile("w", encoding="utf-8", suffix=".txt",
                            prefix="witcher-quotes-", delete=False) as report:
        for doc in docs:
            text = doc["text"]
            for label, pattern in FLAGS.items():
                if pattern.search(text):
                    counts[label] += 1
                    report.write(f"{label}: {doc['title']}\n")
            for match in QUOTED_TEXT.finditer(text):
                phrase = match[1] or match[2]
                if len(phrase.split()) >= 5 or phrase.endswith(("?", "!")):
                    counts["quote candidates"] += 1
                    report.write(f"{doc['title']} | {doc['doc_id']} | {phrase}\n")
    for label in FLAGS:
        print(f"Documents with {label}: {counts[label]}")
    print("Possible quotes for review:", counts["quote candidates"])
    if counts["quotation markers"]:
        raise ValueError("Quotation markers remain in the export")
    print(f'Open in VS Code: code "{report.name}"')


if __name__ == "__main__":
    main()

"""Offline checks for the Witcher Codex ingestion pipeline."""

import json
from pathlib import Path

import pytest

from src.ingestion.clean import clean_text
from src.ingestion.deduplicate import content_key, deduplicate_candidates
from src.ingestion.extract import iter_articles
from src.ingestion.select import (
    Candidate,
    classify_article,
    extract_metadata,
    is_excluded_article,
    load_selection_config,
    select_candidates,
)


CONFIG = Path(__file__).resolve().parents[1] / "config"


@pytest.fixture
def config():
    return load_selection_config(CONFIG / "selection.json")


def test_xml_filters_redirects_and_other_namespaces(tmp_path):
    xml = tmp_path / "sample.xml"
    xml.write_text(
        """<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.11/">
        <page><title>Ciri</title><ns>0</ns><id>1</id>
          <revision><id>10</id><timestamp>2026-01-01T00:00:00Z</timestamp>
          <text>Child of the Elder Blood.</text></revision></page>
        <page><title>Cirilla</title><ns>0</ns><id>2</id><redirect title="Ciri"/>
          <revision><id>11</id><text>#REDIRECT [[Ciri]]</text></revision></page>
        <page><title>Talk:Ciri</title><ns>1</ns><id>3</id>
          <revision><id>12</id><text>Discussion</text></revision></page>
        </mediawiki>""",
        encoding="utf-8",
    )
    article, = iter_articles(xml)
    assert int(article.page_id) == 1
    assert article.title == "Ciri"
    assert article.text == "Child of the Elder Blood."


@pytest.mark.parametrize(("source", "expected"), [
    ("Plain text", "Plain text"),
    ("[[Cirilla|Ciri]] and [[Geralt]]", "Ciri and Geralt"),
    ("<b>Geralt</b> and <i>Ciri</i>.", "Geralt and Ciri."),
    ("A<ref>Source</ref> &amp; B", "A & B"),
    ("{{Infobox Character|name=Ciri}}Ciri[[Category:Humans]]", "Ciri"),
    ("{{Tw3}}", "The Witcher 3: Wild Hunt"),
    ("Born in {{Year|year=1253}}.", "Born in 1253."),
    ("<blockquote>Quote</blockquote>Summary", "Summary"),
    ("<dpl>category=Characters</dpl>", ""),
    ("  Cafe\u0301\t  au\u00a0lait .\n\n\nNext ", "Café au lait.\n\nNext"),
    ("", ""),
])
def test_clean_text(source, expected):
    assert clean_text(source) == expected


def test_excluded_subsections_and_next_heading():
    text = clean_text(
        "Intro\n==Gallery==\nImage\n===Details===\nCaption\n"
        "=={{Tw3}}==\nStory\n==Journal entry==\nQuote"
    )
    assert text.splitlines()[0] == "Intro"
    assert "The Witcher 3: Wild Hunt" in text and "Story" in text
    for unwanted in ("Gallery", "Image", "Details", "Caption", "Journal", "Quote"):
        assert unwanted not in text


def test_metadata_normalization():
    meta = extract_metadata(
        "{{Infobox_Character}}{{Infobox Character}}"
        "[[Category:Witchers|Geralt]][[Category:Witchers]]"
    )
    assert meta.templates == {"infobox character"}
    assert meta.categories == {"witchers"}


@pytest.mark.parametrize(("title", "source", "expected"), [
    ("Geralt of Rivia/Netflix series", "{{Infobox Character}}", "excluded"),
    ("Ruby dust", "[[Category:The Witcher 3 crafting components]]", "excluded"),
    ("Geralt of Rivia", "{{Infobox Character}}[[Category:The Hexer characters]]"
     "[[Category:The Witcher 3 characters]]", "character"),
    ("Family Matters", "{{Infobox Quest3}}", "quest"),
    ("Aerondight", "{{Infobox Item3}}", "artifact"),
    ("Ordinary sword", "{{Infobox Item3}}", None),
    ("Timeline", "", "event"),
])
def test_classification(config, title, source, expected):
    meta = extract_metadata(source)
    if is_excluded_article(title, meta, config):
        result = "excluded"
    else:
        result = classify_article(title, meta, config)
    assert result == expected


def test_quota_total(config):
    settings = json.loads((CONFIG / "settings.json").read_text(encoding="utf-8-sig"))
    assert sum(config["quotas"].values()) == settings["corpus"]["target_documents"]


def test_content_key():
    assert content_key("CAFE\u0301   test") == content_key("Café\ntest")
    assert content_key("Ciri") != content_key("Ciri!")


def test_deduplicate_before_selection(config):
    config["quotas"] = {"character": 2, "quest": 1}
    copy = Candidate(1, "Copy", "character", 5)
    ciri = Candidate(2, "Ciri", "character", 4)
    other = Candidate(3, "Other", "character", 5)
    quest = Candidate(4, "Family Matters", "quest", 5)
    items = [copy, ciri, other, quest]
    texts = {1: "CIRI ", 2: "Ciri", 3: "Other", 4: "Quest"}
    unique, pairs = deduplicate_candidates(items, texts, config)
    assert pairs == [(copy, ciri)]
    assert deduplicate_candidates(items[::-1], texts, config) == (unique, pairs)
    assert deduplicate_candidates(unique, texts, config) == (unique, [])
    assert set(select_candidates(unique, config)) == {ciri, other, quest}


def test_equal_priority_uses_lower_id(config):
    first = Candidate(1, "First", "location", 4)
    last = Candidate(2, "Last", "location", 4)
    result = deduplicate_candidates([last, first], {1: "Keep", 2: "keep"}, config)
    assert result == ([first], [(last, first)])


def test_empty_document(config):
    with pytest.raises(ValueError, match="Empty document"):
        deduplicate_candidates([Candidate(1, "Empty", "quest", 1)], {1: " "}, config)


def test_duplicate_ids(config):
    item = Candidate(1, "Ciri", "character", 4)
    with pytest.raises(ValueError, match="Duplicate page IDs"):
        deduplicate_candidates([item, item], {1: "Ciri"}, config)
    with pytest.raises(ValueError, match="Duplicate page IDs"):
        select_candidates([item, item], config)


def test_repeatable_quota_selection(config):
    config["quotas"] = {"character": 2}
    items = [Candidate(i, f"Name {i}", "character", 500) for i in range(1, 10)]
    ciri = Candidate(10, "Ciri", "character", 100)
    items.append(ciri)
    result = select_candidates(items, config)
    assert len(result) == 2 and ciri in result
    assert result == select_candidates(items[::-1], config)


def test_insufficient_candidates(config):
    with pytest.raises(ValueError, match="Insufficient candidates"):
        select_candidates([], config)

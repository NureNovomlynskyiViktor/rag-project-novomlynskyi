from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote
import xml.etree.ElementTree as ET

import py7zr


ARCHIVE_NAME = "witcher_pages_current.xml.7z"
XML_NAME = "witcher_pages_current.xml"
WIKI_URL = "https://witcher.fandom.com/wiki/"


@dataclass(frozen=True)
class WikiArticle:
    page_id: int
    revision_id: int
    title: str
    source_url: str
    text: str


def extract_archive(raw_dir: Path) -> Path:
    archive_path = raw_dir / ARCHIVE_NAME
    xml_path = raw_dir / XML_NAME

    if xml_path.is_file():
        return xml_path

    if not archive_path.is_file():
        raise FileNotFoundError(f"Archive not found: {archive_path}")

    with py7zr.SevenZipFile(archive_path, mode="r") as archive:
        archive.extract(path=raw_dir, targets=[XML_NAME])

    if not xml_path.is_file():
        raise FileNotFoundError(f"XML file not found: {xml_path}")

    return xml_path


def build_source_url(title: str) -> str:
    article_name = title.replace(" ", "_")
    return WIKI_URL + quote(article_name, safe="/()")


def parse_article(page: ET.Element) -> WikiArticle | None:
    if page.findtext("{*}ns") != "0":
        return None

    if page.find("{*}redirect") is not None:
        return None

    page_id = page.findtext("{*}id")
    revision_id = page.findtext("{*}revision/{*}id")
    title = page.findtext("{*}title")
    text = page.findtext("{*}revision/{*}text")

    if not all([page_id, revision_id, title, text]):
        return None

    return WikiArticle(
        page_id=int(page_id),
        revision_id=int(revision_id),
        title=title,
        source_url=build_source_url(title),
        text=text,
    )


def iter_articles(xml_path: Path) -> Iterator[WikiArticle]:
    context = ET.iterparse(xml_path, events=("start", "end"))
    _, root = next(context)

    for event, element in context:
        if event == "end" and element.tag.endswith("}page"):
            article = parse_article(element)

            # Release processed XML elements to limit memory usage.
            element.clear()
            root.clear()

            if article is not None:
                yield article
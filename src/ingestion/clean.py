import re
import unicodedata

import mwparserfromhell
from mwparserfromhell.nodes import (
    Comment,
    ExternalLink,
    Heading,
    HTMLEntity,
    Tag,
    Template,
    Text,
    Wikilink,
)
from mwparserfromhell.wikicode import Wikicode


EXCLUDED_SECTIONS = {
    "gallery",
    "videos",
    "video",
    "maps",
    "references",
    "footnotes",
    "external links",
    "in other languages",
    "other languages",
    "bugs",
    "objectives",
    "journal entry",
    "journal entries",
    "appearances",
    "bestiary entry",
    "bestiary entries",
    "journal bestiary entry",
    "monsterbook",
    "developer comments",
    "developer commentary",
    "behind the scenes",
    "see also",
    "sources",
}


GAME_HEADINGS = {
    "tw1": "The Witcher",
    "tw2": "The Witcher 2: Assassins of Kings",
    "tw3": "The Witcher 3: Wild Hunt",
    "hos": "Hearts of Stone",
    "baw": "Blood and Wine",
    "twag": "The Witcher Adventure Game",
    "twba": "The Witcher Battle Arena",
    "pn": "The Price of Neutrality",
}


EXCLUDED_LINK_PREFIXES = (
    "file:",
    "image:",
    "category:",
    "template:",
    "help:",
    "user:",
    "special:",
)


EXCLUDED_TAGS = {
    "ref",
    "references",
    "gallery",
    "table",
    "script",
    "style",
    "math",
    "source",
    "syntaxhighlight",
    "video",
    "audio",
    "blockquote",
    "imagemap",
    "dpl",
    "table-progress-tracking",
    "mainpage-leftcolumn-start",
    "mainpage-rightcolumn-start",
    "mainpage-endcolumn",
}


BLOCK_TAGS = {
    "br",
    "p",
    "div",
    "hr",
    "li",
    "ul",
    "ol",
}


SPECIAL_TAG_PATTERN = re.compile(
    r"<(imagemap|dpl|table-progress-tracking)\b[^>]*>"
    r".*?</\1\s*>",
    flags=re.IGNORECASE | re.DOTALL,
)

MAINPAGE_TAG_PATTERN = re.compile(
    r"<mainpage-[\w-]+\s*/?>",
    flags=re.IGNORECASE,
)

RESIDUAL_INFOBOX_PATTERN = re.compile(
    r"^[ \t]*\{\{infobox[ _][^{}\n]*\n"
    r"(?:[^{}\n]*\n)*?"
    r"^[ \t]*\}\}[ \t]*$",
    flags=re.IGNORECASE | re.MULTILINE,
)


def normalize_name(name: str) -> str:
    return " ".join(name.replace("_", " ").lower().split())


def resolve_heading(title: str) -> str:
    title = title.strip()
    match = re.fullmatch(r"\{\{\s*([^{}|]+?)\s*\}\}", title)

    if match:
        name = normalize_name(match.group(1))
        return GAME_HEADINGS.get(name, title)

    return mwparserfromhell.parse(title).strip_code().strip()


def preprocess_markup(text: str) -> str:
    text = SPECIAL_TAG_PATTERN.sub("\n", text)
    text = MAINPAGE_TAG_PATTERN.sub("\n", text)

    return text


def remove_excluded_sections(text: str) -> str:
    code = mwparserfromhell.parse(text)
    result = []
    excluded_level = None

    for node in code.nodes:
        if isinstance(node, Heading):
            level = node.level

            if excluded_level is not None:
                if level > excluded_level:
                    continue

                excluded_level = None

            title = resolve_heading(str(node.title))

            if normalize_name(title) in EXCLUDED_SECTIONS:
                excluded_level = level
                continue

            node.title = title

        if excluded_level is None:
            result.append(str(node))    
    
    return "".join(result)


def render_wikicode(code: Wikicode) -> str:
    result: list[str] = []

    for node in code.nodes:
        if isinstance(node, Text):
            result.append(str(node))

        elif isinstance(node, Comment):
            continue

        elif isinstance(node, Wikilink):
            title = str(node.title).strip()

            if title.lstrip(":").lower().startswith(EXCLUDED_LINK_PREFIXES):
                continue

            label = node.text if node.text is not None else node.title
            result.append(render_wikicode(label))

        elif isinstance(node, ExternalLink):
            if node.title is not None:
                result.append(render_wikicode(node.title))

        elif isinstance(node, Template):
            name = normalize_name(str(node.name))

            if name in GAME_HEADINGS:
                result.append(GAME_HEADINGS[name])

            elif name == "year" and node.has("year"):
                year = node.get("year").value
                result.append(render_wikicode(year).strip())

        elif isinstance(node, Heading):
            heading = render_wikicode(node.title).strip()

            if heading:
                result.append(f"\n\n{heading}\n")

        elif isinstance(node, HTMLEntity):
            result.append(node.normalize())

        elif isinstance(node, Tag):
            tag = str(node.tag).strip().lower()

            if tag in EXCLUDED_TAGS:
                continue

            if tag in BLOCK_TAGS:
                result.append("\n")

            if node.contents is not None:
                result.append(render_wikicode(node.contents))

            if tag in BLOCK_TAGS:
                result.append("\n")

    return "".join(result)


def remove_markup(text: str) -> str:
    code = mwparserfromhell.parse(text)
    text = render_wikicode(code)

    text = RESIDUAL_INFOBOX_PATTERN.sub("\n", text)

    return text


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" +([.,!?;:])", r"\1", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_text(text: str) -> str:
    text = preprocess_markup(text)
    text = remove_excluded_sections(text)
    text = remove_markup(text)
    text = normalize_text(text)

    return text
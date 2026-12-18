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
    "tips", "combat tactics", "combat tips", "quotes", "dialogue", "dialogues",
    "netflix", "netflix series", "the hexer", "tv series", "adaptations",
    "{{hexer}}", "{{netflix}}", "{{twag}}", "{{twba}}", "the witcher adventure game",
    "the witcher battle arena", "the witcher: monster slayer",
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


BOOKS = {
    "tlw": "The Last Wish",
    "sod": "Sword of Destiny",
    "boe": "Blood of Elves",
    "toc": "Time of Contempt",
    "bof": "Baptism of Fire",
    "ttots": "The Tower of the Swallow",
    "tlotl": "The Lady of the Lake",
    "sos": "Season of Storms",
    "cor": "Crossroads of Ravens",
    "sesb": "Something Ends, Something Begins",
}

LANGUAGE_LINK = re.compile(r"^[a-z]{2,3}(?:-[a-z0-9]+)*:(?!\s)", re.I)
UNWANTED_NOTE = re.compile(
    r"\{\{\s*(?:hexer|netflix|wgw2?|nonwitcher|interwiki|code font|patch)\s*[|}]"
    r"|\b(?:netflix|tv series|damage boost|damage silver sword|damage increase)\b",
    re.I,
)
SPEECH = re.compile(
    r'\b(?:says?|said|asks?|asking(?: her| him)?|replies|replied|shouts?|yells?|tells? him)\s*[:,]?\s*["“]',
    re.I,
)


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
        return GAME_HEADINGS.get(name, BOOKS.get(name, title))

    return mwparserfromhell.parse(title).strip_code().strip()


def preprocess_markup(text: str) -> str:
    text = SPECIAL_TAG_PATTERN.sub("\n", text)
    text = MAINPAGE_TAG_PATTERN.sub("\n", text)

    return text


def remove_excluded_sections(text: str) -> str:
    quest = re.search(r"\{\{\s*infobox[ _]+quest", text, re.I)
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

            name = normalize_name(title)
            if name.endswith(("map description", "digital artbook description",
                              "cut content", "leaked materials")):
                excluded_level = level
                continue
            if name in EXCLUDED_SECTIONS or (quest and name in {"phases", "quest phases"}):
                excluded_level = level
                continue

            node.title = title

        if excluded_level is None:
            result.append(str(node))

    return "".join(result)


def filter_notes(text: str) -> str:
    """Skip an out-of-scope bullet and its children, preserving adjacent bullets."""
    lines = []
    skip_depth = 0
    for line in text.splitlines():
        match = re.match(r"^([*#]+)", line)
        depth = len(match[1]) if match else 0
        if skip_depth and depth > skip_depth:
            continue
        skip_depth = 0
        if depth and line.count("{{") == line.count("}}") and UNWANTED_NOTE.search(line):
            skip_depth = depth
            continue
        lines.append(line)
    return "\n".join(lines)


QUOTED_TEXT = re.compile(r'"([^"\n]+)"|“([^”\n]+)”')
ADAPTATION = re.compile(r"\b(?:Netflix|The Hexer (?:movie|series)|TV series)\b", re.I)
DAMAGE = re.compile(
    r"\b(?:damage boost|damage increase|damage increases|bonus damage|damage silver sword)\b",
    re.I,
)


DIALOGUE_CONTEXT = re.compile(
    r"\b(?:dialogue (?:option|choice|line)s?|correct answers?|shout the phrases|"
    r"quest objective|fails the|will respond|will make the following comment|refusing with|saying|"
    r"old prophecy|familiar exchange|the chorus goes|chorus lines|item description for it)\b|^Ending #\d+",
    re.I,
)
FIRST_PERSON = re.compile(r"^(?:I|I'm|I've|I'll|I'd|You're|You should|Sorry but)\s", re.I)
SENTENCE_END = re.compile(r'(?:(?<=[.!?])|(?<=[.!?]["”]))\s+(?=[A-Z“"])')
ANSWER_INTRO = re.compile(
    r"(?:correct answers? (?:are|is)(?: the following)?|dialogue options?[^:]{0,90}):$", re.I
)


def is_likely_quote(match: re.Match) -> bool:
    phrase = (match[1] or match[2]).strip()
    words = phrase.split()
    if len(words) >= 10:
        return True
    if FIRST_PERSON.match(phrase) or any(c in phrase for c in "?!"):
        return True
    if phrase.endswith((",", ".", "...")) and len(words) >= 3:
        return True
    # Keep likely titles and names when no speech cue is present.
    return len(words) >= 5 and sum(w[0].isupper() for w in words) < 2


def filter_sentences(line: str) -> str:
    if '"' not in line and "“" not in line:
        return line
    condition = re.match(r"^If [^:\n\"]{1,200}:\s+", line)
    prefix = condition[0] if condition else ""
    line = line[len(prefix):]
    # Only split outside paired quotes. Removing a whole sentence avoids
    # dangling attributions and punctuation where dialogue used to be.
    spans = [m.span() for m in QUOTED_TEXT.finditer(line)]
    parts = []
    start = 0
    for boundary in SENTENCE_END.finditer(line):
        if any(a < boundary.start() < b for a, b in spans):
            continue
        parts.append(line[start:boundary.start()])
        start = boundary.end()
    parts.append(line[start:])
    kept = []
    for part in parts:
        if re.search(r'\balong with the words:\s*["“]', part, re.I):
            part = re.split(r'\s+along with the words:', part, flags=re.I)[0] + "."
        quotes = list(QUOTED_TEXT.finditer(part))
        if quotes and (
            SPEECH.search(part) or DIALOGUE_CONTEXT.search(part)
            or re.search(r'quest phase titled.*["“]', part, re.I)
            or any(
                is_likely_quote(m) and not re.search(
                    r"\b(?:book|novel|quest|chapter|story|titled|entitled|named)\s*$",
                    part[:m.start()], re.I,
                )
                for m in quotes
            )
        ):
            continue
        kept.append(part)
    return prefix + " ".join(kept) if kept else ""


def filter_prose(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if DAMAGE.search(line) or ADAPTATION.search(line):
            continue
        if "[quotation omitted]" in line:
            line = " ".join(s for s in SENTENCE_END.split(line) if "[quotation omitted]" not in s)
        line = filter_sentences(line)
        intro = ANSWER_INTRO.search(line)
        if intro:
            line = line[:line.rfind(". ", 0, intro.start()) + 1]
        lines.append(line)
    return "\n".join(lines)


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

            if LANGUAGE_LINK.match(title.lstrip(":")):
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

            elif name in BOOKS:
                result.append(BOOKS[name])

            elif name == "condition" and node.has("1"):
                condition = render_wikicode(node.get("1").value).strip()
                if condition:
                    result.append(condition.rstrip(":") + ": ")

            elif name == "year" and node.has("year"):
                year = node.get("year").value
                result.append(render_wikicode(year).strip())

        elif isinstance(node, Heading):
            heading = render_wikicode(node.title).strip()

            if heading:
                result.append(f"\n\n{chr(0xE000) * node.level}{heading}\n")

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


def remove_markup(text: str, *, mark_headings: bool = False) -> str:
    code = mwparserfromhell.parse(text)
    text = render_wikicode(code)

    if not mark_headings:
        text = text.replace("\ue000", "")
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


def prune_headings(text: str) -> str:
    # Emit headings only when their section or a child contains prose.
    pending = []
    output = []
    excluded_level = None
    for line in text.splitlines():
        title = line.lstrip("\ue000")
        depth = len(line) - len(title)
        # Formatting tags can hide headings from the top-level parser.
        if excluded_level is not None:
            if depth == 0 or depth > excluded_level:
                continue
            excluded_level = None
        if depth:
            while pending and pending[-1][0] >= depth:
                pending.pop()
            if normalize_name(title) in EXCLUDED_SECTIONS:
                excluded_level = depth
                continue
            pending.append((depth, title))
        elif line.strip():
            for _, heading in pending:
                output.extend(["", heading, ""])
            pending.clear()
            output.append(line)
        elif not pending:
            output.append("")
    return "\n".join(output)


def clean_text(text: str) -> str:
    # The unquoted Iorweth conversation is a contiguous wiki bullet list.
    text = re.sub(
        r"^\*\s*Have you heard the latest rumors about Iorveth\?[^\n]*"
        r"(?:\n\*[^\n]*)*", "", text, flags=re.M,
    )
    text = re.sub(r"(?im)^[^\n]*[\\/][^\n]*\.w2scene\b[^\n]*$", "", text)
    text = preprocess_markup(text)
    text = remove_excluded_sections(text)
    text = filter_notes(text)
    text = remove_markup(text, mark_headings=True)
    text = prune_headings(filter_prose(text))
    text = normalize_text(text)
    text = re.sub(
        r"^(?:Notes|Trivia)\n*(?=\Z|^(?:Trivia|Notes|The Witcher(?: 2: Assassins of Kings| 3: Wild Hunt)?|Blood and Wine|Hearts of Stone)$)",
        "", text, flags=re.M,
    ).strip()

    return text

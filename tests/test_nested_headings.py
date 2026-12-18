from src.ingestion.clean import clean_text, prune_headings


def test_nested_journal():
    source = "''Intro\n== Journal entry ==\n:''Hidden\n== Notes ==\nVisible"
    assert clean_text(source) == "Intro\n\nNotes\n\nVisible"


def test_excluded_child_and_sibling():
    m = "\ue000"
    text = f"{m}Parent\n{m*2}Journal entries\nHidden\n{m*3}More\nHidden\n{m*2}Keep\nVisible"
    assert prune_headings(text).split() == ["Parent", "Keep", "Visible"]


def test_objectives_at_end():
    assert prune_headings("Intro\n\ue000\ue000Objectives\nHidden") == "Intro"


def test_plain_prose():
    assert clean_text("The journal entry mentions Kaer Morhen.") == "The journal entry mentions Kaer Morhen."

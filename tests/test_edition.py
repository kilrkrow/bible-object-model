"""Ruth as a laid-out edition: the inputs build/make_edition.py writes for pgDoc. pgDoc itself is not needed here.

    python -m pytest -q tests/test_edition.py
"""
import pathlib, re, sys, zipfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import make_edition as ed  # noqa: E402


@pytest.fixture(scope="module")
def book():
    return ed.read_osis()


@pytest.fixture(scope="module")
def names(book):
    title, paras = book
    found = ed.locate(paras, ed.mentions())
    tail, words, anchored = ed.name_rules(paras, found)
    return found, tail, words, anchored


def test_source_is_the_kjv_with_its_own_paragraphs(book):
    title, paras = book
    assert title == "The Book of Ruth"
    assert len(paras) == 15
    verses = [(c, n) for c, vs in paras for n, _ in vs]
    assert len(verses) == 85 and verses[0] == (1, 1) and verses[-1] == (4, 22)
    assert sorted({c for c, _ in paras}) == [1, 2, 3, 4]
    # the genealogy is its own paragraph, as the KJV sets it
    assert [n for n, _ in paras[-1][1]] == [18, 19, 20, 21, 22]


def test_source_text_is_the_indexed_text(book):
    """Word for word what the index was built on, except one comma the two KJV files print differently."""
    import sqlite3
    _, paras = book
    db = dict(sqlite3.connect(ROOT / "dist/acts-core.sqlite").execute(
        "SELECT ref, text FROM verses WHERE translation='KJV' AND book='Ruth'"))
    differ = [f"Ruth.{c}.{n}" for c, vs in paras for n, r in vs if ed.verse_text(r) != db[f"Ruth.{c}.{n}"]]
    assert differ == ["Ruth.2.4"]  # "And behold," (OSIS) and "And, behold," (KJV JSON)


def test_supplied_words_are_italic_and_spacing_is_single(book):
    _, paras = book
    italic = [t for _, vs in paras for _, runs in vs for t, i in runs if i]
    assert len(italic) == 75  # every <transChange type="added"> in Ruth
    assert all("  " not in ed.paragraph_text(vs) for _, vs in paras)
    assert any("this was a testimony" in ed.paragraph_text(vs) for _, vs in paras)  # Ruth 4:7: "was" is supplied


def test_name_rules_style_exactly_the_indexed_names(book, names):
    _, paras = book
    found, _, words, anchored = names
    assert ed.check_names(paras, found, words, anchored) == len(found) == 123
    # one word, two things: Judah the land (1:7) and Judah the patriarch (4:12) each get their own rule
    assert sorted((s, n) for s, n, _ in anchored) == [("PersonName", "Judah"), ("PlaceName", "Judah")]
    assert all("Judah" not in w for w in words.values())
    # the divine names are not painted as names
    assert not {"LORD", "Almighty"} & {w for ws in words.values() for w in ws}


def test_rules_name_only_styles_the_template_has(names, tmp_path):
    _, tail, _, _ = names
    rules = ed.BASE_RULES.read_text(encoding="utf-8") + tail
    named = set(re.findall(r"then: ([A-Z]\w+)\s*$", rules, re.M)) | set(re.findall(r"style: ([A-Z]\w+)", rules))
    ed.template_docx(tmp_path / "t.docx", "Ruth")
    styles = zipfile.ZipFile(tmp_path / "t.docx").read("word/styles.xml").decode()
    have = set(re.findall(r'w:styleId="(\w+)"', styles))
    assert named and named <= have, named - have
    assert "Heading1" in have  # pgDoc writes every section name as Heading1


def test_split_variant_swaps_only_the_genealogy_rule():
    base = ed.BASE_RULES.read_text(encoding="utf-8")
    split = ed.with_split(base)
    assert "then: GenealogyList\n" in base and "then: GenealogyList\n" not in split
    assert "split: { before: " in split and "# split:" not in split
    assert len(split.splitlines()) == len(base.splitlines()) - 1


def test_docx_files_are_well_formed_and_repeatable(book, tmp_path):
    title, paras = book
    for n in (1, 2):
        ed.source_docx(tmp_path / f"s{n}.docx", title, paras)
        ed.template_docx(tmp_path / f"t{n}.docx", "Ruth")
    assert (tmp_path / "s1.docx").read_bytes() == (tmp_path / "s2.docx").read_bytes()
    assert (tmp_path / "t1.docx").read_bytes() == (tmp_path / "t2.docx").read_bytes()
    from xml.dom import minidom
    for f in ("s1.docx", "t1.docx"):
        z = zipfile.ZipFile(tmp_path / f)
        for name in z.namelist():
            minidom.parseString(z.read(name))  # raises on malformed XML
    doc = zipfile.ZipFile(tmp_path / "s1.docx").read("word/document.xml").decode()
    assert doc.count('<w:pStyle w:val="Heading1"/>') == 5  # four chapters and the credits
    assert doc.count('<w:vertAlign w:val="superscript"/>') == 85

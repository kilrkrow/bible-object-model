"""Make the inputs for a laid-out edition of Ruth, built by pgDoc (kilrkrow/programmatic-document-creation).

This project does not lay out the page. It writes what pgDoc reads, and pgDoc's own ingest does the layout:

  dist/edition/ruth/ruth-kjv-source.docx   the KJV as plainly published: book title, one heading per chapter, the
                                            KJV's own paragraphs (open-bibles OSIS), verse numbers in superscript,
                                            the translators' supplied words in italic. No layout decisions in it.
  dist/edition/ruth/ruth-template.docx     this edition's look: a 6x9in page, running head, page numbers, and
                                            the paragraph and character styles the rules assign. Our own design.
  dist/edition/ruth/ruth.pgrules.yaml      the layout as pgDoc rules: edition/ruth-base.pgrules.yaml (written by
                                            hand) plus name rules generated from this project's index of Ruth.

With --pgdoc <path to a pgDoc checkout>, it also runs pgDoc (needs the .NET SDK). Add --split for one generation
per line in 4:18-22, which needs pgDoc's split action (a prototype, not in pgDoc yet); that build goes to
dist/edition/ruth-split/ so the two can be compared:

  ruth.pgdoc, ruth-edition.docx, ingest-report.json   pgDoc ingest + generate
  ruth.pgproj                                         a pgDoc project for the desktop editor (source linked live)

Names: pgDoc's rules can only look at a paragraph's text (annotation sources, which would join this project's
mentions by verse and character span, are designed but not built: INGEST-RULES slice 10). So the index is turned
into span rules. A name gets a plain word rule only when every whole-word occurrence of it in Ruth is a mention of
one kind; otherwise each mention gets a rule anchored on the words just before it (Judah the land in 1:7, Judah the
patriarch in 4:12). check_names() replays the rules the way pgDoc applies them and fails the build unless they
style exactly the indexed mentions. LORD and Almighty are not painted as names; LORD gets the KJV's small capitals.

Usage: python build/make_edition.py [--pgdoc D:/_dev/programmatic-document-creation] [--split]
"""
import argparse
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OSIS = ROOT / "sources" / "kjv-redletter" / "eng-kjv.osis.xml"
DB = ROOT / "dist" / "acts-core.sqlite"
BASE_RULES = ROOT / "edition" / "ruth-base.pgrules.yaml"
OUT = ROOT / "dist" / "edition" / "ruth"

BOOK = "Ruth"
NAME_STYLE = {"person": "PersonName", "place": "PlaceName", "group": "GroupName"}
COLOPHON_HEADING = "About this edition"
COLOPHON = [
    "Text: the King James Version, public domain; Crown rights apply in the United Kingdom. "
    "Paragraphs and the italic supplied words are those of the KJV OSIS file in the open-bibles collection "
    "(github.com/seven1m/open-bibles).",
    "Names: people, places and groups from the bible-object-model index of Ruth. Proper-name data from "
    "STEPBible.org, Tyndale House, Cambridge (TIPNR), CC BY 4.0. Changed: see the corrections table. "
    "Every name in Ruth was checked by Claude (Claude Code), not by a person.",
    "Layout: the rules and template of this edition, applied by pgDoc. Our own design; not affiliated with any "
    "other edition.",
]


# --- the KJV as published -------------------------------------------------------------------------------------

def read_osis(book=BOOK):
    """Title and paragraphs of one book: [(chapter, [(verse, [(text, italic)])])] per paragraph, in order."""
    s = OSIS.read_text(encoding="utf-8")
    a = s.index(f'<div type="book" osisID="{book}"')
    b = s.index('<div type="book"', a + 10)
    body = s[a:b]
    title = re.search(r'<title type="main"[^>]*>(.*?)</title>', body).group(1)
    paras = []
    for p in re.finditer(r"<p>(.*?)</p>", body, re.S):
        verses = []
        for v in re.finditer(r'<verse osisID="[^.]+\.(\d+)\.(\d+)"[^>]*/>(.*?)<verse eID', p.group(1), re.S):
            runs = []
            for part in re.split(r"(<transChange[^>]*>.*?</transChange>)", v.group(3), flags=re.S):
                italic = part.startswith("<transChange")
                text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", part))
                if runs and runs[-1][0].endswith(" ") and text.startswith(" "):
                    text = text.lstrip()  # "this <it>was\n</it> a": one space, not two
                if text:
                    runs.append([text, italic])
            # one space between words, none at the ends
            if runs:
                runs[0][0] = runs[0][0].lstrip()
                runs[-1][0] = runs[-1][0].rstrip()
            runs = [(t, i) for t, i in runs if t]
            verses.append((int(v.group(1)), int(v.group(2)), runs))
        chapters = {c for c, _, _ in verses}
        assert len(chapters) == 1, f"a paragraph crosses chapters: {chapters}"
        paras.append((chapters.pop(), [(n, runs) for _, n, runs in verses]))
    return title, paras


def verse_text(runs):
    return "".join(t for t, _ in runs)


def paragraph_text(verses):
    """The paragraph's text as pgDoc's block reader sees it: '1 Now it came ... 2 And the name ...'."""
    return " ".join(f"{n} {verse_text(runs)}" for n, runs in verses)


# --- names: from the index to span rules ----------------------------------------------------------------------

def word_spans(text, word):
    """Whole-word occurrences, as pgDoc's span 'words' finds them (not inside a longer word)."""
    out, at = [], text.find(word)
    while at >= 0:
        before = at == 0 or not text[at - 1].isalnum()
        end = at + len(word)
        after = end >= len(text) or not text[end].isalnum()
        if before and after:
            out.append(at)
        at = text.find(word, end)
    return out


def bare(surface):
    return re.sub(r"[’']s$", "", surface)


def mentions(db=DB, book=BOOK):
    """Indexed name mentions in the book, by verse: (chapter, verse, n-th whole-word occurrence, name, kind, id)."""
    con = sqlite3.connect(db)
    texts = {r: t for r, t in con.execute("SELECT ref, text FROM verses WHERE translation='KJV' AND book=?", (book,))}
    rows = con.execute(
        "SELECT m.ref, m.pos, m.surface, e.kind, e.id FROM mentions m JOIN entities e ON e.id = m.entity_id "
        "WHERE m.ref LIKE ? AND e.kind IN ('person','place','group') ORDER BY m.ref, m.pos", (book + ".%",)).fetchall()
    out = []
    for ref, pos, surface, kind, eid in rows:
        name = bare(surface)
        nth = word_spans(texts[ref], name).index(pos)  # the index's text (KJV JSON) may differ in punctuation
        _, c, v = ref.split(".")
        out.append((int(c), int(v), nth, name, kind, eid))
    return out


def locate(paras, ments):
    """Each mention's place in the source: (paragraph index, start, length, style)."""
    where = {}
    for pi, (c, verses) in enumerate(paras):
        text, at = paragraph_text(verses), 0
        for n, runs in verses:
            at += len(str(n)) + 1
            where[(c, n)] = (pi, at, verse_text(runs))
            at += len(verse_text(runs)) + 1
    found = []
    for c, v, nth, name, kind, eid in ments:
        pi, start, vt = where[(c, v)]
        offs = word_spans(vt, name)
        assert nth < len(offs), f"{BOOK} {c}:{v}: '{name}' occurrence {nth + 1} is not in the OSIS text"
        found.append((pi, start + offs[nth], len(name), NAME_STYLE[kind], name, f"{c}:{v}", eid))
    return found


def yq(s):
    """A YAML single-quoted scalar."""
    return "'" + s.replace("'", "''") + "'"


def name_rules(paras, found):
    """Span rules that style exactly the indexed mentions. Anchored rules come first: earlier span rules win."""
    texts = [paragraph_text(v) for _, v in paras]
    want = {(pi, s): (style, name) for pi, s, _, style, name, _, _ in found}
    words, anchored = {}, []
    for name in sorted({f[4] for f in found}):
        occ = [(pi, s) for pi, t in enumerate(texts) for s in word_spans(t, name)]
        styles = {want[o][0] for o in occ if o in want}
        if all(o in want for o in occ) and len(styles) == 1:
            words.setdefault(styles.pop(), []).append(name)
            continue
        for pi, s in occ:
            if (pi, s) not in want:
                continue
            style = want[(pi, s)][0]
            t = texts[pi]
            for k in range(1, 8):  # fewest words before the name that pick out this one occurrence
                ctx = " ".join(t[:s].split(" ")[-k - 1:])
                rx = re.escape(ctx) + "(?<span>" + re.escape(name) + r")\b"
                hits = [(i, m.start("span")) for i, tt in enumerate(texts) for m in re.finditer(rx.replace("?<span>", "?P<span>"), tt)]
                if hits == [(pi, s)]:
                    break
            else:
                raise SystemExit(f"no unique anchor for '{name}' in paragraph {pi}")
            anchored.append((style, name, rx))
    lines = ["", "  # --- names, generated by build/make_edition.py from the index of Ruth (do not edit here) ---"]
    for i, (style, name, rx) in enumerate(anchored, 1):
        lines += [f"  - id: name-{name.lower()}-{i}",
                  f"    note: {yq(name + ' here is a ' + style[:-4].lower() + '; the same word elsewhere in Ruth is not.')}",
                  f"    when: {{ headingPathContains: {yq('Chapter')} }}",
                  f"    then: {{ span: {{ style: {style}, regex: {yq(rx)} }} }}"]
    for style in ("PersonName", "PlaceName", "GroupName"):
        if style in words:
            lines += [f"  - id: names-{style[:-4].lower()}",
                      f"    when: {{ headingPathContains: {yq('Chapter')} }}",
                      f"    then: {{ span: {{ style: {style}, words: [{', '.join(words[style])}] }} }}"]
    return "\n".join(lines) + "\n", words, anchored


def check_names(paras, found, words, anchored):
    """Replay the name rules as pgDoc applies them (in order, earlier wins) and compare with the index."""
    texts = [paragraph_text(v) for _, v in paras]
    got = {}
    for pi, t in enumerate(texts):
        taken = set()
        def add(s, n, style):
            span = set(range(s, s + n))
            if not span & taken:
                taken.update(span)
                got[(pi, s)] = (n, style)
        for style, name, rx in anchored:
            for m in re.finditer(rx.replace("?<span>", "?P<span>"), t):
                add(m.start("span"), len(name), style)
        for style in ("PersonName", "PlaceName", "GroupName"):
            for w in words.get(style, []):
                for s in word_spans(t, w):
                    add(s, len(w), style)
    want = {(pi, s): (n, style) for pi, s, n, style, _, _, _ in found}
    missing = {k: v for k, v in want.items() if got.get(k) != v}
    extra = {k: v for k, v in got.items() if k not in want}
    if missing or extra:
        raise SystemExit(f"name rules do not match the index: missing {missing}, extra {extra}")
    return len(got)


# --- DOCX writing (standard library only) ---------------------------------------------------------------------

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" ' \
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
CT_MAIN = "application/vnd.openxmlformats-officedocument.wordprocessingml"


def write_docx(path, document, styles, parts=None):
    """A minimal, valid DOCX. Fixed timestamps, so the same input gives the same bytes."""
    parts = parts or {}
    overrides = [f'<Override PartName="/word/document.xml" ContentType="{CT_MAIN}.document.main+xml"/>',
                 f'<Override PartName="/word/styles.xml" ContentType="{CT_MAIN}.styles+xml"/>']
    rels = ['<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>']
    for name, (rid, kind, _) in parts.items():
        overrides.append(f'<Override PartName="/word/{name}" ContentType="{CT_MAIN}.{kind}+xml"/>')
        rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{kind}" Target="{name}"/>')
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>' + "".join(overrides) + "</Types>",
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            "</Relationships>",
        "word/_rels/document.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rels) + "</Relationships>",
        "word/document.xml": f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W}><w:body>{document}</w:body></w:document>',
        "word/styles.xml": f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {W}>{styles}</w:styles>',
    }
    for name, (_, _, xml) in parts.items():
        files["word/" + name] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>{xml}'
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0)), text.encode("utf-8"), zipfile.ZIP_DEFLATED)


def run(text, rpr=""):
    space = ' xml:space="preserve"' if text != text.strip() else ""
    return f"<w:r>{'<w:rPr>' + rpr + '</w:rPr>' if rpr else ''}<w:t{space}>{escape(text)}</w:t></w:r>"


def para(style, runs_xml):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{runs_xml}</w:p>'


def pstyle(sid, name, ppr="", rpr="", based="Normal", nxt=None, extra=""):
    b = f'<w:basedOn w:val="{based}"/>' if based else ""
    n = f'<w:next w:val="{nxt}"/>' if nxt else ""
    return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>{b}{n}{extra}'
            f'<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


def cstyle(sid, name, rpr):
    return (f'<w:style w:type="character" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>'
            f'<w:basedOn w:val="DefaultParagraphFont"/><w:rPr>{rpr}</w:rPr></w:style>')


DEFAULT_CHAR = ('<w:style w:type="character" w:default="1" w:styleId="DefaultParagraphFont">'
                '<w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/></w:style>')


def source_docx(path, title, paras):
    """The KJV as a plain document would carry it: Title, Heading 1 per chapter, Normal paragraphs."""
    body, chapter = [para("Title", run(title))], None
    for c, verses in paras:
        if c != chapter:
            body.append(para("Heading1", run(f"Chapter {c}")))
            chapter = c
        xml = []
        for i, (n, runs) in enumerate(verses):
            if i:
                xml.append(run(" "))
            xml.append(run(str(n), '<w:vertAlign w:val="superscript"/>'))
            xml.append(run(" "))
            xml += [run(t, "<w:i/>" if italic else "") for t, italic in runs]
        body.append(para("Normal", "".join(xml)))
    body.append(para("Heading1", run(COLOPHON_HEADING)))
    body += [para("Normal", run(t)) for t in COLOPHON]
    body.append('<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
                'w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
    styles = (
        '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/>'
        '<w:sz w:val="24"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="160"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
        + DEFAULT_CHAR
        + '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>'
          '<w:pPr><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:sz w:val="36"/></w:rPr></w:style>'
        + '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:qFormat/>'
          '<w:pPr><w:keepNext/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/></w:rPr></w:style>')
    write_docx(path, "".join(body), styles)


# --- the edition's template: our own design -------------------------------------------------------------------

SERIF = '<w:rFonts w:ascii="Georgia" w:hAnsi="Georgia" w:cs="Georgia"/>'
INK, MUTED, RULE = "262626", "7A7A7A", "B8A98A"


def template_docx(path, running_head):
    styles = (
        f'<w:docDefaults><w:rPrDefault><w:rPr>{SERIF}<w:color w:val="{INK}"/><w:sz w:val="21"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="300" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
        + DEFAULT_CHAR
        + pstyle("BookTitle", "Book Title",
                 '<w:spacing w:before="720" w:after="120"/><w:jc w:val="center"/>',
                 '<w:caps/><w:spacing w:val="60"/><w:sz w:val="44"/>', nxt="Prose")
        # sections come out of pgDoc as Heading1: here that is the chapter opening
        + '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>'
          '<w:next w:val="ProseOpening"/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/>'
          f'<w:spacing w:before="480" w:after="200"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>'
          f'<w:rPr><w:smallCaps/><w:color w:val="{MUTED}"/><w:spacing w:val="40"/><w:sz w:val="24"/></w:rPr></w:style>'
        + pstyle("Prose", "Prose", '<w:ind w:firstLine="300"/><w:jc w:val="both"/>')
        + pstyle("ProseOpening", "Prose Opening", '<w:jc w:val="both"/>', nxt="Prose")
        # a list set off from the story, with a thin rule at its left, kept on one page
        + pstyle("GenealogyList", "Genealogy List",
                 f'<w:keepNext/><w:pBdr><w:left w:val="single" w:sz="12" w:space="10" w:color="{RULE}"/></w:pBdr>'
                 '<w:spacing w:before="240" w:after="80" w:line="340" w:lineRule="auto"/>'
                 '<w:ind w:left="720" w:hanging="0"/>')
        + pstyle("GenealogyItem", "Genealogy Item",
                 f'<w:keepNext/><w:pBdr><w:left w:val="single" w:sz="12" w:space="10" w:color="{RULE}"/></w:pBdr>'
                 '<w:spacing w:line="320" w:lineRule="auto"/><w:ind w:left="1080" w:hanging="360"/>')
        + pstyle("Colophon", "Colophon", '<w:spacing w:after="120"/>', f'<w:color w:val="{MUTED}"/><w:sz w:val="16"/>')
        + cstyle("VerseNum", "Verse Number", f'<w:color w:val="{MUTED}"/><w:vertAlign w:val="superscript"/>')
        + cstyle("DivineNameSmall", "Divine Name Small Capitals", '<w:sz w:val="16"/>')
        + cstyle("PersonName", "Person Name", '<w:color w:val="1D5B79"/>')
        + cstyle("PlaceName", "Place Name", '<w:color w:val="7A4B12"/><w:u w:val="dotted" w:color="7A4B12"/>')
        + cstyle("GroupName", "Group Name", '<w:color w:val="4F4A6B"/>')
    )
    header = (f'<w:hdr {W}><w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
              f'<w:r><w:rPr><w:smallCaps/><w:color w:val="{MUTED}"/><w:spacing w:val="40"/><w:sz w:val="16"/></w:rPr>'
              f'<w:t>{escape(running_head)}</w:t></w:r></w:p></w:hdr>')
    footer = (f'<w:ftr {W}><w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
              f'<w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
              f'<w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="16"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
              f'<w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
              f'<w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="16"/></w:rPr><w:t>1</w:t></w:r>'
              f'<w:r><w:rPr><w:color w:val="{MUTED}"/><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
    # 6 x 9 in trim, the usual print-on-demand size
    sect = ('<w:p/><w:sectPr><w:headerReference w:type="default" r:id="rIdHeader"/>'
            '<w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="8640" w:h="12960"/><w:pgMar w:top="1080" w:right="936" w:bottom="1080" w:left="1080" '
            'w:header="576" w:footer="576" w:gutter="0"/></w:sectPr>')
    write_docx(path, sect, styles, {"header1.xml": ("rIdHeader", "header", header),
                                    "footer1.xml": ("rIdFooter", "footer", footer)})


# --- pgDoc ----------------------------------------------------------------------------------------------------

def pgdoc_cli(repo):
    """The built pgDoc CLI (building it once if needed)."""
    proj = Path(repo) / "src" / "PgDoc.Cli" / "PgDoc.Cli.csproj"
    if not proj.exists():
        raise SystemExit(f"--pgdoc: no {proj}")
    subprocess.run(["dotnet", "build", str(proj), "-c", "Release", "-v", "q", "-nologo"], check=True, stdout=subprocess.DEVNULL)
    dll = next((Path(repo) / "src" / "PgDoc.Cli" / "bin" / "Release").glob("*/pgdoc.dll"), None) \
        or next((Path(repo) / "src" / "PgDoc.Cli" / "bin" / "Release").glob("*/PgDoc.Cli.dll"))
    return ["dotnet", str(dll)]


def run_pgdoc(cli, out):
    src, rules = out / "ruth-kjv-source.docx", out / "ruth.pgrules.yaml"
    subprocess.run(cli + ["blocks", "-s", str(src), "-o", str(out / "blocks.json")], check=True, stdout=subprocess.DEVNULL)
    r = subprocess.run(cli + ["ingest", "-s", str(src), "-r", str(rules), "-o", str(out / "ruth.pgdoc"),
                              "--generate", str(out / "ruth-edition.docx"), "--report", str(out / "ingest-report.json"),
                              "--strict"], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr.strip())
        raise SystemExit(f"pgDoc ingest exited with {r.returncode} (--strict: gaps or unknown styles)")
    # A project for the desktop editor: the same parts its own Save writes (project.yaml, rules, blocks, template).
    settings = ("# pgDoc project\npgproj: 1\nname: Ruth (KJV)\nsource:\n  path: ruth-kjv-source.docx\n  mode: Live\n"
                "  type: docx\ntemplate:\n  file: template/ruth-template.docx\n  importedFrom: ruth-template.docx\n")
    with zipfile.ZipFile(out / "ruth.pgproj", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.yaml", settings)
        z.writestr("rules.pgrules.yaml", rules.read_text(encoding="utf-8"))
        z.writestr("blocks.json", (out / "blocks.json").read_text(encoding="utf-8"))
        z.write(out / "ruth-template.docx", "template/ruth-template.docx")
    (out / "blocks.json").unlink()


def with_split(rules):
    """Swap the genealogy rule's 'then' for the commented split variant beneath it."""
    lines = rules.split("\n")
    i = next(i for i, l in enumerate(lines) if l.strip().startswith("# split: then:"))
    assert lines[i - 1].strip() == "then: GenealogyList", "the split variant must follow the genealogy rule's then"
    lines[i - 1] = lines[i].replace("# split: ", "")
    del lines[i]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pgdoc", help="path to a pgDoc checkout; also run ingest and generate")
    ap.add_argument("--split", action="store_true",
                    help="one generation per line in Ruth 4:18-22 (needs pgDoc's split action, a prototype)")
    args = ap.parse_args()

    title, paras = read_osis()
    found = locate(paras, mentions())
    rules_tail, words, anchored = name_rules(paras, found)
    styled = check_names(paras, found, words, anchored)

    out = OUT.with_name(OUT.name + "-split") if args.split else OUT
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():  # empty it, but keep the folder (Windows will not remove a folder that is in use)
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    source_docx(out / "ruth-kjv-source.docx", title, paras)
    template_docx(out / "ruth-template.docx", "Ruth")
    base = BASE_RULES.read_text(encoding="utf-8")
    if args.split:
        base = with_split(base)
    (out / "ruth.pgrules.yaml").write_text(base.rstrip("\n") + "\n" + rules_tail, encoding="utf-8", newline="\n")
    (out / "names.json").write_text(json.dumps(
        [{"ref": ref, "name": name, "style": style, "entity": eid} for _, _, _, style, name, ref, eid in found],
        ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"edition: {len(paras)} paragraphs, {sum(len(v) for _, v in paras)} verses, "
          f"{styled} names styled ({len(anchored)} by anchored rules) -> {out.relative_to(ROOT)}")

    if args.pgdoc:
        run_pgdoc(pgdoc_cli(args.pgdoc), out)


if __name__ == "__main__":
    sys.exit(main())

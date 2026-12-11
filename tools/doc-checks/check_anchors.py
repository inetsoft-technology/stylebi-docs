"""Check that every section heading has an explicit anchor id.

The AI assistant splits pages into chunks by heading and links each chunk to
its section, and the product's Help buttons deep-link into sections. Both need
a stable id on every section, so each `==` to `======` heading should have an
explicit id:

    [#_where_to_group_and_aggregate]
    == Where to Group and Aggregate

An `[[id]]` block anchor, an `[[id]]` at the start of the title, or an id in a
block attribute line (`[#id]`, `[discrete#id]`, `[id=...]`) also counts, even
when blank or comment lines separate it from the heading.

When you add an id to an existing heading, use the id Asciidoctor already
generates for it (`_` + the lowercased title with spaces and punctuation
replaced by `_`, plus `_2`, `_3`, ... for repeated titles on the same page).
Any other id replaces the generated one and breaks existing links to it.
A new heading may use any unique id.

Headings inside delimited blocks (listings, literal and passthrough blocks,
comments, tables, examples, sidebars) are not sections and are skipped.
Needs no product source.
"""
import re

from common import CheckResult, Finding, iter_adoc

HEADING_RX = re.compile(r"^(={2,6})\s+(\S.*)$")
DELIM_RX = re.compile(r"^(-{4,}|\.{4,}|\+{4,}|/{4,}|\*{4,}|={4,}|_{4,}|\|={3,}|!={3,}|```.*|--)\s*$")
ATTR_LINE_RX = re.compile(r"^\[.*\]$")
ID_IN_ATTRS_RX = re.compile(r"^\[\[[^\]]+\]\]$|^\[[^\],]*#[^\],.%]+|(^\[|,)\s*id=")


def _delimiter_key(line):
    m = DELIM_RX.match(line)
    if not m:
        return None
    tok = m.group(1)
    return "```" if tok.startswith("```") else tok


def _has_id_above(lines, i):
    j = i - 1
    while j >= 0:
        prev = lines[j].strip()
        if ATTR_LINE_RX.match(prev):
            if ID_IN_ATTRS_RX.search(prev):
                return True
            j -= 1
            continue
        # Asciidoctor carries block attributes across comment and blank lines.
        if not prev or (prev.startswith("//") and not prev.startswith("////")):
            j -= 1
            continue
        return False
    return False


def missing_anchors(text):
    """Yield (line number, heading) for headings without an explicit id."""
    lines = text.split("\n")
    open_block = None
    for i, raw in enumerate(lines):
        line = raw.rstrip()
        key = _delimiter_key(line)
        if open_block is not None:
            if key == open_block:
                open_block = None
            continue
        if key is not None:
            open_block = key
            continue
        m = HEADING_RX.match(line)
        if not m:
            continue
        if m.group(2).startswith("[["):
            continue
        if not _has_id_above(lines, i):
            yield i + 1, line


def run(docs_root, product_root=None):
    result = CheckResult("anchors", "Section anchors")
    result.notes.append("Every `==` to `======` heading should have an explicit id; "
                        "for an existing heading, use the id Asciidoctor generates for it.")
    for rel, text in iter_adoc(docs_root):
        for lineno, heading in missing_anchors(text):
            result.findings.append(Finding(
                check="anchors",
                key=f"{rel}:{heading}",
                where=f"{rel}:{lineno}",
                message=f"heading has no explicit id: `{heading}`",
                category="heading without an id",
            ))
        result.checked += 1
    return result

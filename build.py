#!/usr/bin/env python3
"""Builds index.html (the notice page of Hérin) from NOTICE_HERIN.md.

Usage: python build.py NOTICE_HERIN.md index.html
Needs: pip install markdown
"""
import html
import re
import sys
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent


def build(md_text: str) -> str:
    # The header of the page (title, intro, warning) is in the template: the title and the intro of the notice
    # are left out, the text starts at the first rule.
    m = re.search(r"^Version\s+([^,\n]+),", md_text, re.M)
    version = m.group(1).strip() if m else ""
    first_rule = re.search(r"^---\s*$", md_text, re.M)
    if not first_rule:
        raise SystemExit("NOTICE_HERIN.md: no '---' rule found, the notice looks wrong")
    body_md = md_text[first_rule.start():]

    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
    body = md.convert(body_md)
    body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")

    toc = "".join(
        f'<li><a href="#{t["id"]}">{html.escape(t["name"], quote=True)}</a></li>'
        for t in md.toc_tokens
        if t["level"] == 2
    )
    if not toc:
        raise SystemExit("NOTICE_HERIN.md: no '##' heading found, the notice looks wrong")

    template = (HERE / "template.html").read_text(encoding="utf-8")
    return template.replace("{{VERSION}}", html.escape(version)).replace("{{TOC}}", toc).replace("{{BODY}}", "\n" + body)


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    text = src.read_text(encoding="utf-8")
    if len(text) < 2000:
        raise SystemExit(f"{src}: file too short ({len(text)} characters), nothing written")
    dst.write_text(build(text), encoding="utf-8")
    print(f"{dst} written")

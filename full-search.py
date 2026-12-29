import json
import os
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.skip = []
        self.sections = []
        self.parts = {"": []}

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True

        if not self.in_main:
            return

        if tag in {"script", "style", "nav", "svg",
                   "template", "noscript"}:
            self.skip.append(tag)
        elif not self.skip and tag == "section":
            self.sections.append(dict(attrs).get("id"))

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.pop()
            return

        if tag == "section" and self.sections:
            self.sections.pop()
        elif tag == "main":
            self.in_main = False

    def handle_data(self, data):
        if self.in_main and not self.skip and data.strip():
            self.parts[""].append(data)

            for section in self.sections:
                if section:
                    self.parts.setdefault(
                        section, []
                    ).append(data)

    def text(self, anchor=""):
        return escape(
            " ".join(
                " ".join(self.parts.get(anchor, [])).split()
            )
        )


output = Path(
    os.getenv("QUARTO_PROJECT_OUTPUT_DIR", "docs")
)

index = output / "search.json"
entries = json.loads(index.read_text(encoding="utf-8"))

pages = {}

for entry in entries:
    page, _, anchor = entry["href"].partition("#")
    pages.setdefault(page, []).append(
        (entry, unquote(anchor))
    )

for page, records in pages.items():
    html = output / unquote(page)

    if not html.is_file():
        continue

    parser = PageText()
    parser.feed(html.read_text(encoding="utf-8"))

    if not parser.text():
        continue

    for entry, anchor in records:
        if parser.text(anchor):
            entry["text"] = parser.text(anchor)

    if not any(not anchor for _, anchor in records):
        entries.append(
            dict(
                records[0][0],
                objectID=page,
                href=page,
                section="",
                text=parser.text()
            )
        )

index.write_text(
    json.dumps(entries, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Full-text search index updated.")

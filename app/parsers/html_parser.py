from html.parser import HTMLParser
from pathlib import Path


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current_table = []
        self.current_row = []
        self.current_cell = None
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attributes = dict(attrs)

        if tag in ("td", "th"):
            self.current_cell = {
                "text": [],
                "tag": tag,
                "colspan": int(attributes.get("colspan", 1)),
                "rowspan": int(attributes.get("rowspan", 1)),
            }
            self.in_cell = True

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell["text"].append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()

        if tag in ("td", "th") and self.in_cell:
            cell = self.current_cell
            cell["text"] = " ".join(
                " ".join(cell["text"]).split()
            )

            self.current_row.append(cell)
            self.current_cell = None
            self.in_cell = False

        elif tag == "tr":
            if self.current_row:
                self.current_table.append(self.current_row)
                self.current_row = []

        elif tag == "table":
            if self.current_table:
                self.tables.append(self.current_table)
                self.current_table = []


def parse_html_tables(file_path: Path) -> list:
    """
    Extract HTML tables with cell text and merge metadata.
    """
    html = file_path.read_text(encoding="utf-8-sig")

    parser = TableParser()
    parser.feed(html)
    parser.close()

    return parser.tables

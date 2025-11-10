import argparse
import sys
from html.parser import HTMLParser
from typing import List, Tuple

import requests


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables: List[List[List[str]]] = []
        self._in_table = False
        self._in_row = False
        self._in_cell = False
        self._current_table: List[List[str]] = []
        self._current_row: List[str] = []
        self._current_cell: List[str] = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t == "table":
            if not self._in_table:
                self._in_table = True
                self._current_table = []
        elif t == "tr" and self._in_table:
            self._in_row = True
            self._current_row = []
        elif t in ("td", "th") and self._in_row:
            self._in_cell = True
            self._current_cell = []

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("td", "th") and self._in_cell:
            cell_text = "".join(self._current_cell).strip()
            self._current_row.append(cell_text)
            self._in_cell = False
            self._current_cell = []
        elif t == "tr" and self._in_row:
            self._current_table.append(self._current_row)
            self._in_row = False
            self._current_row = []
        elif t == "table" and self._in_table:
            self.tables.append(self._current_table)
            self._in_table = False
            self._current_table = []

    def handle_data(self, data):
        if self._in_cell:
            self._current_cell.append(data)


def _norm_header(s: str) -> str:
    return " ".join(s.lower().replace("-", " ").split())


def extract_points(tables: List[List[List[str]]]) -> List[Tuple[int, int, str]]:
    points: List[Tuple[int, int, str]] = []

    for table in tables:
        header_idx = None
        x_idx = y_idx = ch_idx = None
        for i, row in enumerate(table):
            if len(row) < 3:
                continue
            headers = [_norm_header(c) for c in row]
            def find_col(pred):
                for j, h in enumerate(headers):
                    if pred(h):
                        return j
                return None
            xi = find_col(lambda h: ("x" in h and "coord" in h) or h.strip() == "x")
            yi = find_col(lambda h: ("y" in h and "coord" in h) or h.strip() == "y")
            ci = find_col(lambda h: "char" in h or h.strip() in {"ch", "c"})
            if xi is not None and yi is not None and ci is not None:
                header_idx = i
                x_idx, y_idx, ch_idx = xi, yi, ci
                break
        if header_idx is not None:
            for row in table[header_idx + 1:]:
                if max(x_idx, y_idx, ch_idx) >= len(row):
                    continue
                xs, ys, chs = row[x_idx].strip(), row[y_idx].strip(), row[ch_idx]
                try:
                    x = int(xs)
                    y = int(ys)
                except ValueError:
                    continue
                ch = chs if chs else " "
                points.append((x, y, ch))
            if points:
                return points

    if not points:
        for table in tables:
            for row in table:
                if len(row) < 3:
                    continue
                a, b, c = row[0].strip(), row[1], row[2].strip()
                try:
                    x = int(a)
                    y = int(c)
                except ValueError:
                    continue
                ch = b if b else " "
                points.append((x, y, ch))
        if points:
            return points

    return points


def render(points: List[Tuple[int, int, str]]) -> str:
    if not points:
        return ""
    grid = {}
    max_x = 0
    max_y = 0
    for x, y, ch in points:
        grid[(x, y)] = ch
        if x > max_x:
            max_x = x
        if y > max_y:
            max_y = y
    lines = []
    for y in range(max_y + 1):
        row = []
        ty = max_y - y
        for x in range(max_x + 1):
            row.append(grid.get((x, ty), " "))
        lines.append("".join(row).rstrip())
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    args = ap.parse_args()

    try:
        resp = requests.get(args.url, timeout=30)
        resp.raise_for_status()
    except Exception as e:
        print(f"Error fetching URL: {e}", file=sys.stderr)
        sys.exit(2)

    parser = TableParser()
    parser.feed(resp.text)
    points = extract_points(parser.tables)

    if not points:
        print("No ASCII art points found", file=sys.stderr)
        sys.exit(3)

    art = render(points)
    if art:
        print(art)
    else:
        print("No output", file=sys.stderr)
        sys.exit(4)


if __name__ == "__main__":
    main()

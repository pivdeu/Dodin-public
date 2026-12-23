"""Reading a menu document (references/menu-format.md). Standard library only.

The guest-card rules mirror the Dodin server's `backend/dodin/markdown_doc.py`,
so what these scripts call a course or a moment is what the menu page shows.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

GROCERIES = re.compile(r"^(groceries|grocery list|grocery|shopping( list)?|boodschappen(lijst)?|einkauf(sliste)?)\b", re.I)
TIMELINE = re.compile(r"^(timeline|schedule|planning|tijdlijn|draaiboek|zeitplan|prep( plan)?|make[- ]ahead)\b", re.I)
RESERVED = re.compile(r"^(notes?|wines?|wine (card|list|notes)|(drinks|dranken|pairings)\s*$|guests?|playlist|music|table|setup|budget|"
                      r"mise en place|shopping|sources?|about)\b", re.I)
COURSE = re.compile(r"^(\d+)[.)]\s*(.+)$")
DASH = re.compile(r"\s+[—–-]{1,2}\s+")
WINE = re.compile(r"^\s*(?:[-*]\s*)?\**\s*(?:wine|wijn|wein|vin|pairing|drinks?|drank|dranken)\s*\**\s*[:：]\s*\**\s*(.+)$", re.I)
BULLET = re.compile(r"^\s*[-*+]\s+(?:\[[ xX]\]\s+)?(.+?)\s*$")
STEP = re.compile(r"^\s*\d+[.)]\s+")


class Section:
    def __init__(self, heading: str) -> None:
        self.heading, self.lines = heading, []
        course = COURSE.match(heading)
        self.number = int(course.group(1)) if course else None
        parts = DASH.split(course.group(2) if course else heading, maxsplit=1)
        self.name = re.sub(r"[*_`]", "", parts[0]).strip()
        self.dishes = re.sub(r"[*_`]", "", parts[1]).strip() if len(parts) > 1 else ""

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def kind(self) -> str:
        if self.number is not None:
            return "course"
        if GROCERIES.match(self.heading):
            return "groceries"
        if TIMELINE.match(self.heading):
            return "timeline"
        return "reserved" if RESERVED.match(self.heading) else "moment"

    @property
    def wine(self) -> str | None:
        return next((m.group(1).strip() for m in map(WINE.match, self.lines) if m), None)

    def recipes(self) -> list[tuple[str, list[str]]]:
        """(title, lines) per ### heading; text before the first one has title ''."""
        out = [("", [])]
        for line in self.lines:
            if line.startswith("### "):
                out.append((line[4:].strip(), []))
            else:
                out[-1][1].append(line)
        return [r for r in out if r[0] or any(x.strip() for x in r[1])]

    def bullets(self) -> list[str]:
        return [m.group(1) for m in map(BULLET.match, self.lines) if m]


class Menu:
    def __init__(self, text: str) -> None:
        text = text.lstrip("\ufeff").replace("\r\n", "\n")
        self.meta, body = {}, text
        front = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", text, re.S)
        self.has_front_matter = bool(front)
        if front:
            body = text[front.end():]
            for line in front.group(1).splitlines():
                pair = re.match(r"([A-Za-z_]+)\s*:\s*(.*?)\s*(?:\s#.*)?$", line)
                if pair:
                    self.meta[pair.group(1).lower()] = pair.group(2).strip().strip("\"'")
        self.sections: list[Section] = []
        self.tagline, h1, fenced = "", "", False
        for line in body.split("\n"):
            if line.strip().startswith(("```", "~~~")):
                fenced = not fenced
            if not fenced and line.startswith("## "):
                self.sections.append(Section(line[3:].strip()))
            elif self.sections:
                self.sections[-1].lines.append(line)
            elif line.startswith("# "):
                h1 = h1 or line[2:].strip()
            elif line.startswith(">"):
                self.tagline = f"{self.tagline} {line.lstrip('> ').strip()}".strip()
        self.title = self.meta.get("title") or h1

    def of(self, *kinds: str) -> list[Section]:
        return [s for s in self.sections if s.kind in kinds]


def read(path: str) -> Menu:
    """Read a menu from a file, or from standard input when path is '-'."""
    return Menu(sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8"))

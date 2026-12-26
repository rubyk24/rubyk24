"""Draws the pictures on my GitHub profile, with the latest test result of each project.

A GitHub profile is a README, and a README has no styles or scripts. So the design lives in SVG files:
one for wide screens, one for phones, each in a light and a dark version. A workflow runs this file
every morning and saves the pictures if something has changed. It needs nothing but Python.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

NAME = "Rubina Mirasi"
ROLE = "Senior Data Engineer"
OUT = Path(__file__).parent / "pictures"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

BLUE, ORANGE, GREEN = "#1f63d6", "#f47230", "#00a884"
FIELDS = {  # background, text and quiet text of each picture
    "light": {
        "claims": ("#ffe6d6", "#23140b", "#6b4a38", "#f9b792"),
        "converter": ("#d3f1e7", "#0b211a", "#3c6156", "#8fd9c3"),
        "header": BLUE,
    },
    "dark": {
        "claims": ("#38200f", "#ffeee4", "#d9b6a2", "#8a4a26"),
        "converter": ("#0d3127", "#e3f8f1", "#a3cfc1", "#1f6b57"),
        "header": "#1b56bb",
    },
}


# ---- small helpers ---------------------------------------------------------------------------
def text(x, y, words, size, color, weight=400, more=""):
    words = words.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" {more}>{words}</text>'


def lines(x, y, rows, size, color, step, weight=400):
    return "".join(text(x, y + i * step, row, size, color, weight) for i, row in enumerate(rows))


def box(x, y, w, h, color, radius=6, more=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}" {more}/>'


def picture(width, height, field, body, title, style=""):
    """One poster: a coloured field with round corners that cuts off whatever reaches its edge."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{title}" font-family="{FONT}"><title>{title}</title><style>{style}</style>'
        f'<clipPath id="field"><rect width="{width}" height="{height}" rx="18"/></clipPath>'
        f'<g clip-path="url(#field)"><rect width="{width}" height="{height}" fill="{field}"/>{body}</g></svg>\n'
    )


# ---- header: loose pieces of data find their place in a table --------------------------------
TINTS = (0.96, 0.62, 0.42, 0.62, 0.42)  # one shade of white for each column


def table(left, top, columns, rows, w, h, gap, empty):
    """The clean table. The slots in `empty` wait for a loose piece."""
    out = []
    for row in range(rows):
        for column in range(columns):
            x, y = left + column * (w + gap), top + row * (h + gap)
            if (column, row) in empty:
                dashes = 'stroke="#fff" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="4 5"'
                out.append(box(x + 1, y + 1, w - 2, h - 2, "none", 6, dashes))
            else:
                out.append(box(x, y, w, h, "#fff", 6, f'fill-opacity="{TINTS[column]}"'))
    return "".join(out)


def header(wide: bool, theme: str) -> str:
    if wide:
        width, height, left, top, w, h, gap, rows, columns = 846, 372, 560, 36, 74, 36, 9, 8, 4
        loose = [  # (slot in the table, where the piece starts, how far it is turned)
            ((0, 3), 440, 168, -19), ((1, 5), 486, 268, 24), ((0, 6), 396, 300, 12), ((2, 1), 502, 116, 31),
            ((0, 1), 470, 30, -28), ((1, 7), 352, 232, -36), ((2, 6), 520, 322, 17), ((0, 4), 408, 222, 8),
        ]  # fmt: skip
        words = text(38, 94, NAME, 57, "#fff", 800, 'letter-spacing="-1.4" word-spacing="4"')
        words += text(41, 133, ROLE, 24, "#fff", 600)
        words += lines(
            41,
            190,
            ["I build data pipelines for", "insurance and healthcare, and", "I prove that they are right."],
            19,
            "#fff",
            28,
        )
        words += text(41, 330, "Azure, Databricks, PySpark, Snowflake", 17, "#fff", 600)
    else:
        width, height, left, top, w, h, gap, rows, columns = 340, 520, 152, 300, 52, 28, 7, 7, 4
        loose = [
            ((0, 1), 70, 300, -19), ((1, 3), 96, 366, 24), ((0, 4), 26, 396, 11), ((0, 5), 88, 442, -31),
            ((2, 2), 20, 338, 38), ((1, 6), 36, 470, -14),
        ]  # fmt: skip
        words = text(22, 64, NAME, 41, "#fff", 800, 'letter-spacing="-1" word-spacing="3"')
        words += text(24, 96, ROLE, 20, "#fff", 600)
        words += lines(
            24,
            140,
            ["I build data pipelines for", "insurance and healthcare, and", "I prove that they are right."],
            18,
            "#fff",
            26,
        )
        words += lines(24, 232, ["Azure, Databricks,", "PySpark, Snowflake"], 17, "#fff", 24, 600)

    seconds, pieces, moves = 16, [], []
    for i, ((column, row), x, y, turn) in enumerate(loose):
        color = ORANGE if i % 3 != 2 else "#fff"
        away = f"translate({x}px,{y}px) rotate({turn}deg)"
        drift = f"translate({x + 9}px,{y - 7}px) rotate({turn + 5}deg)"
        there = f"translate({left + column * (w + gap)}px,{top + row * (h + gap)}px) rotate(0deg)"
        start = f"translate({x} {y}) rotate({turn} {w / 2:g} {h / 2:g})"
        pieces.append(f'<g class="p p{i}" transform="{start}">{box(0, 0, w, h, color)}</g>')
        # It drifts, finds its slot, takes the colour of its column, and makes room for the next round.
        moves.append(
            f"@keyframes m{i}{{0%{{transform:{away};opacity:0}}5%{{opacity:1}}48%{{transform:{drift}}}"
            f"60%,94%{{transform:{there};opacity:1}}100%{{transform:{there};opacity:0}}}}"
            f"@keyframes c{i}{{0%,58%{{fill:{color};fill-opacity:1}}68%,100%{{fill:#fff;fill-opacity:{TINTS[column]}}}}}"
            f".p{i}{{animation:m{i} {seconds}s cubic-bezier(.45,0,.2,1) {-i * seconds / len(loose):g}s infinite}}"
            f".p{i} rect{{animation:c{i} {seconds}s linear {-i * seconds / len(loose):g}s infinite}}"
        )
    style = f"@media(prefers-reduced-motion:no-preference){{.p{{transform-origin:{w / 2:g}px {h / 2:g}px}}{''.join(moves)}}}"
    slots = {slot for slot, *_ in loose}
    body = table(left, top, columns, rows, w, h, gap, slots) + "".join(pieces) + words
    return picture(width, height, FIELDS[theme]["header"], body, f"{NAME}, {ROLE}", style)


# ---- the two projects ------------------------------------------------------------------------
def status(x, y, state: dict, ink: str) -> str:
    good = state["conclusion"] == "success"
    words = f"Tests {'pass' if good else 'fail'}, last run {state['date']}"
    color = GREEN if good else "#d6361f"
    mark = "M4.6 9.3l2.9 2.9 5.6-6.1" if good else "M5.6 5.6l6.8 6.8M12.4 5.6l-6.8 6.8"
    return (
        f'<g transform="translate({x} {y - 14})"><circle cx="9" cy="9" r="9" fill="{color}"/>'
        f'<path d="{mark}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        + text(x + 26, y, words, 15, ink)
    )


def link(width, y, ink) -> str:
    return text(width - 36, y, "See the results \u2192", 16, ink, 650, 'text-anchor="end" text-decoration="underline"')


def claims(wide: bool, theme: str, state: dict) -> str:
    field, ink, soft, pale = FIELDS[theme]["claims"]
    title = "Real-time claims lakehouse"
    if wide:
        width, height, x, top = 846, 312, 452, 66
        words = text(36, 66, title, 27, ink, 750, 'letter-spacing="-.5"')
        words += lines(
            36,
            104,
            [
                "Health claims arrive twice, too early,",
                "or corrected months later. This pipeline",
                "turns them into correct tables and gives",
                "a reason for every fraud alert.",
            ],
            17.5,
            ink,
            26,
        )
        words += text(36, 224, "Kafka, Spark, Delta Lake", 16, ink, 650) + status(36, 270, state, soft) + link(width, 270, ink)
    else:
        width, height, x, top = 340, 566, 24, 332
        words = lines(24, 54, ["Real-time claims", "lakehouse"], 27, ink, 31, 750)
        words += lines(
            24,
            122,
            [
                "Health claims arrive twice, too",
                "early, or corrected months later.",
                "This pipeline turns them into",
                "correct tables and gives a reason",
                "for every fraud alert.",
            ],
            17,
            ink,
            25,
        )
        words += text(24, 256, "Kafka, Spark, Delta Lake", 16, ink, 650) + status(24, 288, state, soft) + link(352, 538, ink)
    # The bars are true to scale: 19.4 seconds reach the edge of the picture.
    scale = (width - x) / 19.4
    chart = text(x, top, "Half of the alerts arrive within", 16, ink, 650)
    chart += f'<path d="M{x + 6} {top + 18}H{width}v56H{x + 6}a6 6 0 0 1-6-6v-44a6 6 0 0 1 6-6z" fill="{pale}"/>'
    chart += text(x + 16, top + 56, "19.4 s", 29, ink, 750) + text(x + 116, top + 55, "first version", 16, ink)
    chart += box(x, top + 82, round(7.4 * scale, 1), 56, ORANGE) + text(x + 16, top + 120, "7.4 s", 29, "#23140b", 750)
    chart += text(round(x + 7.4 * scale + 14, 1), top + 119, "now", 16, ink, 650)
    chart += text(x, top + 164, "On a laptop, at 60 claims per second", 15, soft)
    return picture(width, height, field, words + chart, f"{title}: half of the fraud alerts arrive within 7.4 seconds")


def converter(wide: bool, theme: str, state: dict) -> str:
    field, ink, soft, _ = FIELDS[theme]["converter"]
    title = "SAS to PySpark, with proof"
    if wide:
        width, height, x, top, w, right = 846, 312, 452, 66, 78, 198
        words = text(36, 66, title, 27, ink, 750, 'letter-spacing="-.5"')
        words += lines(
            36,
            104,
            [
                "Converts SAS programs to PySpark that",
                "a person can read. Then it runs both on",
                "the same difficult data and compares",
                "every row.",
            ],
            17.5,
            ink,
            26,
        )
        words += text(36, 224, "Python, PySpark, Claude API", 16, ink, 650) + status(36, 270, state, soft) + link(width, 270, ink)
        reason = ["One patient, two visits,", "two drugs. A join makes", "two rows too many."]
    else:
        width, height, x, top, w, right = 340, 566, 24, 312, 67, 150
        words = lines(24, 54, ["SAS to PySpark,", "with proof"], 27, ink, 31, 750)
        words += lines(
            24,
            122,
            [
                "Converts SAS programs to PySpark",
                "that a person can read. Then it",
                "runs both on the same difficult",
                "data and compares every row.",
            ],
            17,
            ink,
            25,
        )
        words += text(24, 232, "Python, PySpark, Claude API", 16, ink, 650) + status(24, 264, state, soft) + link(352, 538, ink)
        reason = ["One patient, two", "visits, two drugs.", "A join makes two", "rows too many."]
    chart = text(x, top, "SAS: 2 rows", 16, ink, 650) + text(x + right, top, "A join: 4 rows", 16, ink, 650)
    same, every = [(1, "A", True), (2, "B", True)], [(1, "A", True), (1, "B", False), (2, "A", False), (2, "B", True)]
    for left, rows in ((x, same), (x + right, every)):
        for i, (visit, drug, correct) in enumerate(rows):
            y = top + 18 + i * 40
            for j, word in enumerate((f"visit {visit}", f"drug {drug}")):
                at = left + j * (w + 4)
                chart += box(at, y, w, 34, GREEN if correct else ORANGE)
                chart += text(at + w / 2, y + 22.5, word, 15, "#04211a" if correct else "#23140b", 600, 'text-anchor="middle"')
    chart += lines(x, top + 126, reason, 15, soft, 21)
    return picture(
        width, height, field, words + chart, f"{title}: for two visits and two drugs, SAS gives two rows and a join gives four"
    )


# ---- the latest test results -----------------------------------------------------------------
def latest(repository: str) -> dict:
    """How the last finished test run on the main branch went, from GitHub Actions."""
    url = f"https://api.github.com/repos/rubyk24/{repository}/actions/workflows/tests.yml/runs?branch=main&status=completed&per_page=1"
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "rubyk24"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as answer:
        run = json.load(answer)["workflow_runs"][0]
    day = dt.date.fromisoformat(run["updated_at"][:10])
    return {"conclusion": run["conclusion"], "date": f"{day.day} {day:%b %Y}"}


def main() -> None:
    states = {"claims": latest("realtime-claims-lakehouse"), "converter": latest("sas2pyspark")}
    OUT.mkdir(exist_ok=True)
    for theme in FIELDS:
        for wide in (True, False):
            size = "wide" if wide else "phone"
            (OUT / f"header-{size}-{theme}.svg").write_text(header(wide, theme), encoding="utf-8")
            (OUT / f"claims-{size}-{theme}.svg").write_text(claims(wide, theme, states["claims"]), encoding="utf-8")
            (OUT / f"converter-{size}-{theme}.svg").write_text(converter(wide, theme, states["converter"]), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Draws assets/incident.svg, the looping terminal behind the DO NOT PRESS button."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "incident.svg"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
LOOP = 22  # seconds; the last 5 hold the finished screen
RED, AMBER, GREEN, GREY, VIOLET, WHITE = "#FF6B6B", "#FACC15", "#4ADE80", "#8B93A7", "#C4B5FD", "#F1F5F9"

LINES = [  # second it appears, clock, colour, text
    (0.3, "02:47:00", WHITE, "visitor pressed the button labelled DO NOT PRESS"),
    (1.8, "02:47:01", RED, "pod/coffee-machine            CrashLoopBackOff"),
    (2.6, "02:47:01", RED, "pod/weekend-plans             Evicted"),
    (3.4, "02:47:02", RED, "pod/fabian-sleep-schedule     OOMKilled"),
    (4.8, "02:47:03", AMBER, "PAGE  severity=awesome  to=fabian"),
    (6.6, "02:47:41", GREY, "fabian: who did this"),
    (8.2, "02:48:10", VIOLET, "agent: 1 suspect found. It is the person reading this."),
    (10.2, "02:48:12", VIOLET, "agent: proposed fix is 'star a repo'. Needs human approval."),
    (12.2, "02:49:30", GREEN, "rollback complete, all pods Running"),
    (14.0, "02:50:00", WHITE, "root cause    curiosity"),
    (15.4, "02:50:00", WHITE, "action item   visitor lights one window in the city"),
]


def main():
    css, rows = [], []
    for i, (at, clock, colour, text) in enumerate(LINES):
        on = at / LOOP * 100
        css.append(f"@keyframes l{i}{{0%,{on:.2f}%{{opacity:0}}{on + .01:.2f}%,98%{{opacity:1}}100%{{opacity:0}}}}"
                   f".l{i}{{animation:l{i} {LOOP}s linear infinite}}")
        y = 84 + i * 27
        rows.append(f'<g class="l{i}"><text x="28" y="{y}" fill="#64708A">{clock}</text>'
                    f'<text x="118" y="{y}" fill="{colour}" xml:space="preserve">{text}</text></g>')
    alarm_on, alarm_off = 1.8 / LOOP * 100, 12.2 / LOOP * 100
    css.append(f"@keyframes bad{{0%,{alarm_on:.2f}%{{opacity:0}}{alarm_on + .01:.2f}%,{alarm_off:.2f}%{{opacity:1}}"
               f"{alarm_off + .01:.2f}%,100%{{opacity:0}}}}.bad{{animation:bad {LOOP}s linear infinite}}")
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}.bad{opacity:0}}")
    title = "A mock incident: the visitor pressed the button, fabian got paged, the fix was to star a repo"
    OUT.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 384" width="760" height="384" role="img" aria-label="{title}">'
        f'<title>{title}</title><style>text{{font:15px {MONO}}}{"".join(css)}</style>'
        '<rect x="1" y="1" width="758" height="382" rx="12" fill="#0B0918" stroke="#3B3468" stroke-width="2"/>'
        '<path d="M2 46V13A11 11 0 0 1 13 2H747A11 11 0 0 1 758 13V46z" fill="#1A1638"/>'
        f'<text x="28" y="30" fill="{GREEN}" font-weight="700">fabian.prod: operational</text>'
        '<g class="bad"><path d="M2 46V13A11 11 0 0 1 13 2H747A11 11 0 0 1 758 13V46z" fill="#7F1D1D"/>'
        '<text x="28" y="30" fill="#FFE4E4" font-weight="700">fabian.prod: YOU BROKE PROD</text></g>'
        f'{"".join(rows)}</svg>\n', encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render the live stock-terminal panels for the GitHub profile README."""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USERNAME = "ankitkhatrik6"
OUT = Path("assets/market")
QUERY = """query($login:String!, $from:DateTime!, $to:DateTime!) {
 user(login:$login) {
  name login location followers { totalCount }
  repositories(privacy:PUBLIC, first:100, orderBy:{field:PUSHED_AT,direction:DESC}) {
   totalCount nodes { name description url stargazerCount forkCount pushedAt primaryLanguage { name color }
    languages(first:10,orderBy:{field:SIZE,direction:DESC}) { edges { size node { name color } } }
   }
  }
  contributionsCollection(from:$from,to:$to) { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
 }
}"""


def token() -> str:
    value = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    return value or subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch() -> dict:
    today = dt.datetime.now(dt.timezone.utc).date()
    start = today - dt.timedelta(days=363)
    body = json.dumps({"query": QUERY, "variables": {"login": USERNAME,
        "from": f"{start}T00:00:00Z", "to": f"{today}T23:59:59Z"}}).encode()
    request = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"Bearer {token()}", "Content-Type": "application/json",
        "User-Agent": "profile-market-terminal"})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub API: " + "; ".join(e["message"] for e in result["errors"]))
    user = result.get("data", {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub user {USERNAME} was not found")
    return user


def e(value: object) -> str:
    return escape(str(value), quote=True)


def short(value: str, limit: int) -> str:
    value = " ".join((value or "").split())
    return value if len(value) <= limit else value[:limit - 1].rstrip() + "…"


def palette(dark: bool) -> dict[str, str]:
    return ({"bg": "#080d12", "panel": "#0d141c", "line": "#1d2935", "fg": "#e6edf3", "muted": "#81909d"}
            if dark else {"bg": "#f5f8fa", "panel": "#ffffff", "line": "#d8e1e8", "fg": "#14212b", "muted": "#61717d"}) | {
                "green": "#38d996", "red": "#ff657a", "cyan": "#57c8ff", "amber": "#f5bd4f"}


def frame(w: int, h: int, title: str, subtitle: str, dark: bool) -> tuple[list[str], dict[str, str]]:
    c = palette(dark)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}: {e(subtitle)}">',
           f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17.5" fill="none" stroke="{c["line"]}"/>',
           f'<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}} .h{{font-size:12px;letter-spacing:1.7px;font-weight:700}} .muted{{fill:{c["muted"]}}} @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}} .tape{{animation:scroll 34s linear infinite}} @keyframes scroll{{to{{transform:translateX(var(--distance))}}}}</style>',
           f'<text x="28" y="34" class="h" fill="{c["green"]}">◆ {e(title)}</text><text x="{w-28}" y="34" text-anchor="end" class="muted" font-size="11">{e(subtitle)}</text>',
           f'<path d="M20 52H{w-20}" stroke="{c["line"]}"/>']
    return svg, c


def finish(svg: list[str]) -> str:
    return "".join(svg + ["</svg>\n"])


def contribution_data(user: dict) -> tuple[list[dict], list[dict], int]:
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    return days, calendar["weeks"], calendar["totalContributions"]


def language_data(repos: list[dict]) -> tuple[Counter, dict[str, str]]:
    sizes: Counter = Counter()
    colors: dict[str, str] = {}
    for repo in repos:
        for edge in (repo.get("languages") or {}).get("edges", []):
            name = edge["node"]["name"]
            sizes[name] += edge["size"]
            colors[name] = edge["node"].get("color") or "#57c8ff"
    return sizes, colors


def make_about(user: dict, dark: bool) -> str:
    days, _, annual = contribution_data(user)
    repos = user["repositories"]["nodes"]
    stars = sum(repo["stargazerCount"] for repo in repos)
    c = palette(dark)
    name = user.get("name") or USERNAME
    location = user.get("location") or "Open source · building in public"
    svg, c = frame(960, 190, "LISTING PROFILE · $ANKIT", "PERSONAL INDEX / GITHUB", dark)
    svg.append(f'<text x="30" y="91" fill="{c["fg"]}" font-size="27" font-weight="750">{e(name)}</text><text x="30" y="116" fill="{c["muted"]}" font-size="12">{e(location)} · LONG-TERM BUILDER</text>')
    stats = [("12M CONTRIBUTIONS", f"{annual:,}"), ("PUBLIC HOLDINGS", str(user["repositories"]["totalCount"])),
             ("PORTFOLIO STARS", f"★ {stars}"), ("FOLLOWERS", str(user["followers"]["totalCount"]))]
    for i, (label, value) in enumerate(stats):
        x = 30 + i * 228
        svg.append(f'<text x="{x}" y="155" fill="{c["muted"]}" font-size="10" letter-spacing="1">{e(label)}</text><text x="{x}" y="178" fill="{c["green"] if i == 0 else c["fg"]}" font-size="17" font-weight="700">{e(value)}</text>')
    return finish(svg)


def make_chart(user: dict, dark: bool) -> str:
    days, _, annual = contribution_data(user)
    days = days[-90:]
    values = [day["contributionCount"] for day in days]
    maximum = max(values, default=1) or 1
    svg, c = frame(960, 390, "PRICE ACTION · ACTIVITY INDEX", "90 SESSIONS / CONTRIBUTIONS AS ACTIVITY PROXY", dark)
    x0, y0, width, height = 38, 82, 884, 208
    for i in range(4):
        y = y0 + i * height / 3
        svg.append(f'<path d="M{x0} {y:.1f}H{x0+width}" stroke="{c["line"]}" stroke-dasharray="3 7"/>')
    step = width / max(1, len(days))
    candle_w = max(3, min(7, step * .55))
    previous = values[0] if values else 0
    closes: list[tuple[float, float]] = []
    for index, day in enumerate(days):
        value = day["contributionCount"]
        x = x0 + index * step + step / 2
        op, cl = previous / maximum, value / maximum
        top = y0 + height - max(op, cl) * (height - 10)
        bottom = y0 + height - min(op, cl) * (height - 10)
        color = c["green"] if value >= previous else c["red"]
        svg.append(f'<path d="M{x:.1f} {top:.1f}V{bottom:.1f}" stroke="{color}"/><rect x="{x-candle_w/2:.1f}" y="{min(top,bottom):.1f}" width="{candle_w:.1f}" height="{max(3,abs(top-bottom)):.1f}" rx="1" fill="{color}"/>')
        closes.append((x, y0 + height - cl * (height - 10)))
        previous = value
    if closes:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in closes)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{c["cyan"]}" stroke-width="1.1" opacity=".55"/>')
    vy, vh = 310, 34
    for i, value in enumerate(values):
        x = x0 + i * step + step / 2
        bar_h = max(1.5, vh * value / maximum)
        color = c["green"] if i == 0 or value >= values[i-1] else c["red"]
        svg.append(f'<rect x="{x-candle_w/2:.1f}" y="{vy+vh-bar_h:.1f}" width="{candle_w:.1f}" height="{bar_h:.1f}" rx=".8" fill="{color}" opacity=".75"/>')
    svg.append(f'<text x="38" y="369" class="muted" font-size="10">90 SESSIONS AGO</text><text x="480" y="369" text-anchor="middle" class="muted" font-size="10">DAILY CONTRIBUTIONS · 12M TOTAL {annual:,}</text><text x="922" y="369" text-anchor="end" fill="{c["green"]}" font-size="10">TODAY</text>')
    return finish(svg)


def make_holdings(user: dict, dark: bool) -> str:
    repos = user["repositories"]["nodes"][:7]
    h = 94 + max(1, len(repos)) * 56
    svg, c = frame(960, h, "OPEN POSITIONS · PUBLIC REPOSITORIES", "SORTED BY LAST TRADE / PUSH", dark)
    svg.append(f'<text x="30" y="78" class="muted" font-size="10">SYMBOL / PROJECT</text><text x="524" y="78" class="muted" font-size="10">SECTOR</text><text x="718" y="78" class="muted" font-size="10">STARS</text><text x="920" y="78" text-anchor="end" class="muted" font-size="10">LAST ACTIVITY</text>')
    now = dt.datetime.now(dt.timezone.utc)
    if not repos:
        svg.append(f'<text x="30" y="124" fill="{c["fg"]}" font-size="14">No public holdings reported.</text>')
    for i, repo in enumerate(repos):
        y = 105 + i * 56
        raw = repo.get("pushedAt")
        pushed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00")) if raw else now
        age = max(0, (now.date() - pushed.date()).days)
        recency = "TODAY" if age == 0 else (f"{age}D AGO" if age < 30 else f"{age//30}MO AGO")
        state, accent = ("ACTIVE", c["green"]) if age < 30 else (("WATCH", c["amber"]) if age < 180 else ("HOLD", c["muted"]))
        language = (repo.get("primaryLanguage") or {}).get("name") or "MIXED"
        lang_color = (repo.get("primaryLanguage") or {}).get("color") or c["cyan"]
        symbol = "".join(ch for ch in repo["name"].upper() if ch.isalnum())[:8]
        svg.append(f'<path d="M25 {y-18}H935" stroke="{c["line"]}"/><text x="30" y="{y}" fill="{c["cyan"]}" font-size="11" font-weight="700">${e(symbol)}</text><text x="116" y="{y}" fill="{c["fg"]}" font-size="14" font-weight="650">{e(short(repo["name"], 36))}</text><text x="116" y="{y+17}" fill="{c["muted"]}" font-size="10">{e(short(repo.get("description") or "Independent build", 58))}</text><circle cx="529" cy="{y-4}" r="4" fill="{e(lang_color)}"/><text x="541" y="{y}" fill="{c["fg"]}" font-size="11">{e(language)}</text><text x="718" y="{y}" fill="{c["amber"]}" font-size="12">★ {repo["stargazerCount"]}</text><text x="823" y="{y}" fill="{accent}" font-size="10">{state}</text><text x="920" y="{y}" text-anchor="end" fill="{c["muted"]}" font-size="10">{recency}</text>')
    return finish(svg)


def make_tape(user: dict, dark: bool) -> str:
    repos = user["repositories"]["nodes"][:10]
    svg, c = frame(960, 116, "LIVE TICKER · HOLDINGS TAPE", "PROJECTS / STARS / PUSH ACTIVITY", dark)
    items = []
    for repo in repos:
        symbol = "".join(ch for ch in repo["name"].upper() if ch.isalnum())[:8] or "REPO"
        change = "+" if repo["stargazerCount"] > 0 else "·"
        items.append(f'${symbol}   {change}{repo["stargazerCount"]} ★')
    label = "     ◆     ".join(items) or "$ANKIT · BUILDING IN PUBLIC"
    width = max(420, len(label) * 7)
    travel = width + 80
    clip = "tape-" + ("dark" if dark else "light")
    svg.append(f'<defs><clipPath id="{clip}"><rect x="27" y="66" width="906" height="34" rx="5"/></clipPath></defs><rect x="26" y="64" width="908" height="38" rx="6" fill="{c["panel"]}" stroke="{c["line"]}"/><g clip-path="url(#{clip})"><g class="tape" style="--distance:-{travel}px">')
    for x in (35, 35 + travel):
        svg.append(f'<text x="{x}" y="88" fill="{c["green"]}" font-size="13" font-weight="700">{e(label)}</text>')
    svg.append('</g></g>')
    return finish(svg)


def make_activity(user: dict, dark: bool) -> str:
    _, weeks, annual = contribution_data(user)
    weeks = weeks[-26:]
    totals = [sum(day["contributionCount"] for day in week["contributionDays"]) for week in weeks]
    maximum = max(totals, default=1) or 1
    current = totals[-1] if totals else 0
    prior = totals[-2] if len(totals) > 1 else 0
    delta = current - prior
    sign = "+" if delta >= 0 else "−"
    svg, c = frame(960, 264, "TRADING VOLUME · CONTRIBUTIONS", "WEEKLY ACTIVITY / 26 WEEKS", dark)
    svg.append(f'<text x="30" y="93" fill="{c["fg"]}" font-size="27" font-weight="750">{annual:,}</text><text x="30" y="113" class="muted" font-size="10">TOTAL PRINTS · LAST 12M</text><text x="30" y="159" fill="{c["cyan"]}" font-size="20" font-weight="700">{current:,}</text><text x="30" y="179" class="muted" font-size="10">THIS WEEK</text><text x="30" y="220" fill="{c["green"] if delta >= 0 else c["red"]}" font-size="13">{sign}{abs(delta):,} VS PRIOR WEEK</text>')
    x0, y0, width, height = 300, 79, 624, 137
    step = width / max(1, len(totals))
    for i in range(4):
        y = y0 + i * height / 3
        svg.append(f'<path d="M{x0} {y:.1f}H{x0+width}" stroke="{c["line"]}" stroke-dasharray="3 7"/>')
    for i, value in enumerate(totals):
        bar_h = max(2, value / maximum * (height - 8))
        bw = max(5, step * .55)
        x = x0 + i * step + (step-bw)/2
        color = c["green"] if i == len(totals)-1 or value >= (totals[i-1] if i else 0) else c["red"]
        svg.append(f'<rect x="{x:.1f}" y="{y0+height-bar_h:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" rx="2" fill="{color}" opacity=".88"/>')
    svg.append(f'<text x="300" y="240" class="muted" font-size="10">26 WEEKS AGO</text><text x="924" y="240" text-anchor="end" class="muted" font-size="10">CURRENT</text>')
    return finish(svg)


def make_sectors(user: dict, dark: bool) -> str:
    repos = user["repositories"]["nodes"]
    sectors, colors = language_data(repos)
    leaders = sectors.most_common(6)
    total = sum(sectors.values()) or 1
    svg, c = frame(960, 108 + max(1, len(leaders)) * 36, "SECTOR ALLOCATION · LANGUAGE MIX", "PUBLIC REPOSITORY BYTES / TOP 6", dark)
    if not leaders:
        svg.append(f'<text x="30" y="96" fill="{c["muted"]}" font-size="12">Language data will appear when repositories report source bytes.</text>')
    for index, (name, size) in enumerate(leaders):
        y = 83 + index * 36
        pct = size / total
        color = colors.get(name, c["cyan"])
        svg.append(f'<circle cx="34" cy="{y-4}" r="4" fill="{e(color)}"/><text x="48" y="{y}" fill="{c["fg"]}" font-size="12" font-weight="650">{e(name)}</text><rect x="218" y="{y-13}" width="540" height="10" rx="5" fill="{c["line"]}"/><rect x="218" y="{y-13}" width="{max(3,540*pct):.1f}" height="10" rx="5" fill="{e(color)}"/><text x="922" y="{y}" text-anchor="end" fill="{c["muted"]}" font-size="11">{pct*100:.1f}%</text>')
    return finish(svg)


def main() -> None:
    user = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    makers = {"profile": make_about, "chart": make_chart, "holdings": make_holdings,
              "tape": make_tape, "volume": make_activity, "sectors": make_sectors}
    for theme, dark in (("dark", True), ("light", False)):
        for name, maker in makers.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(maker(user, dark), encoding="utf-8")
            print(f"wrote {path}")
if __name__ == "__main__":
    main()

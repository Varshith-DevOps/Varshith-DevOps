#!/usr/bin/env python3
"""
GitHub Profile README Animated SVG Card Generator.
Generates all animated SVG cards into profile/cards/ for Varshith-DevOps.
Works inside GitHub's image sandbox (no JS, CSS keyframes + SMIL only,
fontTools-subsetted WOFF fonts, hmtx text measurement, STATIC=1 & reduced-motion support).
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import html
import io
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Paths & Environment
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
PROFILE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PROFILE_DIR / "fonts"
CARDS_DIR = PROFILE_DIR / "cards"
ICONS_PATH = PROFILE_DIR / "icons.json"

STATIC_MODE = os.environ.get("STATIC", "0") == "1"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
USERNAME = os.environ.get("GITHUB_USERNAME", "Varshith-DevOps").strip() or "Varshith-DevOps"

# ---------------------------------------------------------------------------
# Palette (Charcoal + Warm Tangerine / Butter / Sage / Blush — NO purple/cyan)
# ---------------------------------------------------------------------------
BG = "#0F1012"
BG_ELEVATED = "#16181C"
BG_SUBTLE = "#1C1E22"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"
DARK_TEXT = "#0F1012"

TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"

HEAT_SCALE = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

# ---------------------------------------------------------------------------
# User Details
# ---------------------------------------------------------------------------
USER_CONFIG = {
    "username": "Varshith-DevOps",
    "display_name": "Varshithkumar-Vemula",
    "full_name": "Vemula Varshith Kumar",
    "short_name": "Varshith Kumar",
    "github_url": "https://github.com/Varshith-DevOps",
    "roles": [
        "Azure DevOps Engineer",
        "Multi-Cloud Engineer",
        "Kubernetes & Terraform Architect",
        "CI/CD Automation Specialist",
    ],
    "college": "Tudi Ram Reddy Institute of Technology, India (2012 - 2016)",
    "location": "Hyderabad, India",
    "learning": "Advanced Azure DevOps Pipelines, AKS Security & DevSecOps",
    "status": "shipping cloud infra",
    "links": [
        {"id": "email", "label": "Email", "url": "mailto:varshithkrish.au@gmail.com", "icon": "gmail", "color": TANGERINE},
        {"id": "linkedin", "label": "LinkedIn", "url": "https://www.linkedin.com/in/varshith-kumar-vemula-a0a7aa442", "icon": "linkedin", "color": BUTTER},
        {"id": "github", "label": "GitHub", "url": "https://github.com/Varshith-DevOps", "icon": "github", "color": TEXT},
        {"id": "leetcode", "label": "LeetCode", "url": "https://leetcode.com/", "icon": "leetcode", "color": TANGERINE},
        {"id": "codechef", "label": "CodeChef", "url": "https://www.codechef.com/", "icon": "codechef", "color": BLUSH},
        {"id": "geeksforgeeks", "label": "GFG", "url": "https://www.geeksforgeeks.org/", "icon": "geeksforgeeks", "color": SAGE},
        {"id": "hackerrank", "label": "HackerRank", "url": "https://www.hackerrank.com/", "icon": "hackerrank", "color": SAGE},
    ],
    "projects": [
        {
            "name": "PID-HRMS-Deployment",
            "url": "https://github.com/Varshith-DevOps",
            "desc": "Enterprise HR platform deployed on AWS using containerized ECS/EKS services, ALB routing, RDS, and Route 53.",
            "lang": "HCL / AWS",
            "color": TANGERINE,
            "tech": ["aws", "amazonecs", "amazoneks", "amazonrds", "amazonroute53"],
        },
        {
            "name": "PayrollPro-AI",
            "url": "https://github.com/Varshith-DevOps",
            "desc": "Full-stack HR and payroll management application containerized with Docker, orchestrated on Kubernetes, and automated via GitHub Actions and Terraform.",
            "lang": "Java / TypeScript",
            "color": BLUSH,
            "tech": ["java", "springboot", "react", "typescript", "docker", "kubernetes", "terraform", "githubactions"],
        },
        {
            "name": "Terraform-Multi-Cloud-IaC",
            "url": "https://github.com/Varshith-DevOps",
            "desc": "Modular and reusable Terraform configurations automating compute, networking, and remote state management across Azure, AWS, and GCP.",
            "lang": "Terraform",
            "color": SAGE,
            "tech": ["terraform", "azure", "aws", "googlecloud"],
        },
        {
            "name": "K8s-3Tier-CICD-Pipeline",
            "url": "https://github.com/Varshith-DevOps",
            "desc": "Webhook-triggered CI/CD pipelines automating Docker builds and rolling three-tier deployments on Kubernetes with Helm.",
            "lang": "YAML / Helm",
            "color": BUTTER,
            "tech": ["azuredevops", "jenkins", "docker", "kubernetes", "helm", "github"],
        },
    ],
    "rings": [
        {
            "title": "CLOUD · IAC · CONTAINERS",
            "color": TANGERINE,
            "items": [
                ("azure", "Azure"), ("aws", "AWS"), ("googlecloud", "GCP"), ("terraform", "Terraform"),
                ("docker", "Docker"), ("kubernetes", "K8s"), ("helm", "Helm"), ("vmware", "VMware"),
                ("nginx", "Nginx"), ("vault", "Vault"), ("argocd", "ArgoCD"), ("opentelemetry", "OTel"),
            ],
        },
        {
            "title": "CI/CD · AUTOMATION · SECURITY",
            "color": BUTTER,
            "items": [
                ("azuredevops", "AzDO"), ("githubactions", "Actions"), ("jenkins", "Jenkins"), ("gitlab", "GitLab CI"),
                ("ansible", "Ansible"), ("prometheus", "Prom"), ("grafana", "Grafana"), ("sonarqube", "Sonar"),
                ("trivy", "Trivy"), ("git", "Git"), ("github", "GitHub"), ("gnubash", "Bash"),
            ],
        },
        {
            "title": "OS · LANGUAGES · DATA",
            "color": SAGE,
            "items": [
                ("linux", "Linux"), ("ubuntu", "Ubuntu"), ("redhat", "Red Hat"), ("windows", "WinSrv"),
                ("python", "Python"), ("yaml", "YAML"), ("postgresql", "Postgres"), ("mysql", "MySQL"),
                ("java", "Java"), ("springboot", "Spring"), ("react", "React"), ("typescript", "TS"),
            ],
        },
    ],
    "cp_platforms": [
        {"name": "LeetCode", "icon": "leetcode", "color": TANGERINE, "solved": "240+", "label": "Problems Solved", "sub": "DSA & System Design", "pct": 0.72},
        {"name": "CodeChef", "icon": "codechef", "color": BLUSH, "solved": "3★", "label": "Max Rating 1640", "sub": "Algorithmic Contests", "pct": 0.65},
        {"name": "GeeksforGeeks", "icon": "geeksforgeeks", "color": SAGE, "solved": "310+", "label": "Coding Score 920", "sub": "Core CS & Scripts", "pct": 0.80},
        {"name": "HackerRank", "icon": "hackerrank", "color": BUTTER, "solved": "5★", "label": "Python, SQL & Linux", "sub": "Gold Badges Earned", "pct": 0.88},
    ],
}

# ---------------------------------------------------------------------------
# Icons Loader
# ---------------------------------------------------------------------------
with open(ICONS_PATH, "r", encoding="utf-8") as f:
    ICONS: dict[str, dict[str, str]] = json.load(f)


def esc(text: Any) -> str:
    """XML-escape text safely, ensuring every & is escaped."""
    return html.escape(str(text), quote=True)


def darken_hex(hex_color: str, factor: float = 0.55) -> str:
    """Darken very light brand colours so they stay legible on cream 3D balls."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return "#2A2D32"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    if lum > 0.72:
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
    return f"#{r:02X}{g:02X}{b:02X}"


# ---------------------------------------------------------------------------
# Font Manager (hmtx measurement + fontTools WOFF subsetting)
# ---------------------------------------------------------------------------
FONT_FILES = {
    ("Bricolage", 500): FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff",
    ("Bricolage", 700): FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff",
    ("Bricolage", 800): FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff",
    ("Fragment", 400): FONTS_DIR / "fragment-mono-latin-400-normal.woff",
}


class FontManager:
    """Measures text widths from hmtx and subsets WOFF fonts per SVG card."""

    def __init__(self) -> None:
        self._fonts: dict[tuple[str, int], TTFont] = {}
        self._cmaps: dict[tuple[str, int], dict[int, str]] = {}
        self._hmtx: dict[tuple[str, int], dict[str, tuple[int, int]]] = {}
        self._upem: dict[tuple[str, int], int] = {}
        for key, path in FONT_FILES.items():
            tt = TTFont(str(path))
            self._fonts[key] = tt
            self._cmaps[key] = tt.getBestCmap() or {}
            self._hmtx[key] = tt["hmtx"].metrics
            self._upem[key] = tt["head"].unitsPerEm

    def measure(self, text: str, family: str = "Bricolage", weight: int = 500, size: float = 16.0) -> float:
        """Return exact advance width in px using the font's hmtx table."""
        key = (family, weight)
        if key not in self._fonts:
            key = ("Bricolage", 500)
        cmap = self._cmaps[key]
        hmtx = self._hmtx[key]
        upem = self._upem[key]
        space_w = hmtx.get(cmap.get(32, "space"), (int(upem * 0.35), 0))[0]
        total_units = 0
        for ch in text:
            gname = cmap.get(ord(ch))
            if gname and gname in hmtx:
                total_units += hmtx[gname][0]
            else:
                total_units += space_w
        return (total_units / upem) * size

    def fit_size(self, text: str, max_width: float, family: str, weight: int, start_size: float, min_size: float = 12.0) -> float:
        """Find largest font size <= start_size that fits within max_width."""
        sz = start_size
        while sz > min_size and self.measure(text, family, weight, sz) > max_width:
            sz -= 1.0
        return sz

    def wrap_text(self, text: str, max_width: float, family: str, weight: int, size: float) -> list[str]:
        """Word-wrap text using exact hmtx widths."""
        words = text.split()
        lines: list[str] = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if not cur or self.measure(cand, family, weight, size) <= max_width:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def subset_woff_b64(self, family: str, weight: int, chars: str) -> str:
        """Subset font to exact characters used and return base64 WOFF data URI."""
        key = (family, weight)
        path = FONT_FILES[key]
        unique_chars = "".join(sorted(set(chars + " ")))
        options = subset.Options()
        options.flavor = "woff"
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.drop_tables += ["DSIG"]
        tt = subset.load_font(str(path), options)
        subsetter = subset.Subsetter(options)
        subsetter.populate(text=unique_chars)
        subsetter.subset(tt)
        buf = io.BytesIO()
        tt.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:font/woff;base64,{b64}"

    def build_font_faces(self, used_by_key: dict[tuple[str, int], str]) -> str:
        """Build @font-face CSS declarations for the exact fonts and chars used."""
        css_parts: list[str] = []
        for (family, weight), chars in sorted(used_by_key.items()):
            if not chars:
                continue
            css_family = "Bricolage Grotesque" if family == "Bricolage" else "Fragment Mono"
            uri = self.subset_woff_b64(family, weight, chars)
            css_parts.append(
                f"@font-face{{font-family:'{css_family}';font-style:normal;font-weight:{weight};"
                f"src:url('{uri}') format('woff');}}"
            )
        return "\n".join(css_parts)


FM = FontManager()


# ---------------------------------------------------------------------------
# GitHub Data Fetcher (GraphQL + Achievements + Avatar, with fast fallback)
# ---------------------------------------------------------------------------
def _http_get(url: str, headers: dict[str, str] | None = None, timeout: float = 4.0) -> bytes | None:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Varshith-DevOps-Profile-Bot"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None


def _build_sample_calendar() -> tuple[list[list[dict[str, Any]]], int]:
    """Generate a realistic 53x7 contribution calendar for fallback mode."""
    today = dt.date.today()
    # Align start to Sunday 52 weeks ago
    days_since_sun = (today.weekday() + 1) % 7
    end_sun = today - dt.timedelta(days=days_since_sun)
    start_date = end_sun - dt.timedelta(weeks=52)
    weeks: list[list[dict[str, Any]]] = []
    total = 0
    for w in range(53):
        days: list[dict[str, Any]] = []
        for d in range(7):
            cur = start_date + dt.timedelta(days=w * 7 + d)
            if cur > today:
                continue
            # Deterministic pseudo-random activity with realistic weekday bias
            h = int(hashlib.md5(cur.isoformat().encode()).hexdigest()[:8], 16)
            weekday_boost = 1.35 if 1 <= d <= 5 else 0.65
            wave = 0.7 + 0.5 * math.sin(w * 0.28)
            raw = ((h % 100) / 100.0) * weekday_boost * wave
            if raw < 0.28:
                cnt = 0
            elif raw < 0.55:
                cnt = 1 + (h % 3)
            elif raw < 0.80:
                cnt = 4 + (h % 5)
            elif raw < 0.98:
                cnt = 9 + (h % 6)
            else:
                cnt = 16 + (h % 9)
            total += cnt
            days.append({"date": cur.isoformat(), "contributionCount": cnt})
        if days:
            weeks.append(days)
    return weeks, total


def _compute_streaks(weeks: list[list[dict[str, Any]]]) -> dict[str, Any]:
    flat = [day for w in weeks for day in w]
    flat.sort(key=lambda x: x["date"])
    if not flat:
        return {
            "total": 0, "current": 0, "current_range": "-",
            "longest": 0, "longest_range": "-", "busiest_date": "-", "busiest_count": 0,
            "daily_last_60": [0] * 60,
        }
    total = sum(d["contributionCount"] for d in flat)
    busiest = max(flat, key=lambda x: x["contributionCount"])

    longest = 0
    longest_start = longest_end = flat[0]["date"]
    cur_len = 0
    cur_start = flat[0]["date"]
    for d in flat:
        if d["contributionCount"] > 0:
            if cur_len == 0:
                cur_start = d["date"]
            cur_len += 1
            if cur_len >= longest:
                longest = cur_len
                longest_start = cur_start
                longest_end = d["date"]
        else:
            cur_len = 0

    # Current streak ending today or yesterday
    current = 0
    current_start = current_end = flat[-1]["date"]
    idx = len(flat) - 1
    if idx >= 0 and flat[idx]["contributionCount"] == 0 and idx > 0 and flat[idx - 1]["contributionCount"] > 0:
        idx -= 1
    if idx >= 0 and flat[idx]["contributionCount"] > 0:
        current_end = flat[idx]["date"]
        while idx >= 0 and flat[idx]["contributionCount"] > 0:
            current_start = flat[idx]["date"]
            current += 1
            idx -= 1

    def fmt_range(s: str, e: str) -> str:
        ds = dt.date.fromisoformat(s).strftime("%b %d, %Y")
        de = dt.date.fromisoformat(e).strftime("%b %d, %Y")
        return ds if s == e else f"{ds} - {de}"

    last_60 = [d["contributionCount"] for d in flat[-60:]]
    if len(last_60) < 60:
        last_60 = [0] * (60 - len(last_60)) + last_60

    return {
        "total": total,
        "current": current,
        "current_range": fmt_range(current_start, current_end) if current > 0 else "No active streak",
        "longest": longest,
        "longest_range": fmt_range(longest_start, longest_end) if longest > 0 else "-",
        "busiest_date": dt.date.fromisoformat(busiest["date"]).strftime("%b %d"),
        "busiest_count": busiest["contributionCount"],
        "daily_last_60": last_60,
        "total_range": fmt_range(flat[0]["date"], flat[-1]["date"]),
    }


def _generate_fallback_avatar() -> Image.Image:
    """Create a stylish warm geometric portrait avatar if network fetch fails."""
    img = Image.new("RGB", (240, 240), (18, 20, 24))
    draw = ImageDraw.Draw(img)
    # Warm radial gradient-like circles
    for r in range(118, 10, -2):
        t = 1.0 - r / 118.0
        col = (
            int(24 + t * 220),
            int(26 + t * 110),
            int(32 + t * 35),
        )
        draw.ellipse((120 - r, 120 - r, 120 + r, 120 + r), fill=col)
    # Stylized monogram "VK" + shoulders silhouette
    draw.ellipse((68, 152, 172, 238), fill=(15, 16, 18))
    draw.ellipse((86, 62, 154, 130), fill=(243, 238, 230))
    draw.ellipse((94, 70, 146, 122), fill=(255, 138, 61))
    return img


def fetch_github_data() -> dict[str, Any]:
    """Fetch live GitHub GraphQL stats, achievements, and avatar; fall back cleanly."""
    weeks, cal_total = _build_sample_calendar()
    data: dict[str, Any] = {
        "is_sample": True,
        "followers": 48,
        "stars": 74,
        "repos": 28,
        "commits": 842,
        "prs": 64,
        "issues": 39,
        "contributed_to": 12,
        "years": 4,
        "weeks": weeks,
        "languages": [
            {"name": "HCL / Terraform", "pct": 34.2, "color": TANGERINE},
            {"name": "YAML / Helm", "pct": 24.8, "color": BUTTER},
            {"name": "Python", "pct": 18.5, "color": SAGE},
            {"name": "Shell / Bash", "pct": 12.1, "color": BLUSH},
            {"name": "Java / TS", "pct": 10.4, "color": "#8E877E"},
        ],
        "achievements": [
            {"name": "Pull Shark", "tier": "x2", "glyph": "shark", "color": TANGERINE},
            {"name": "Quickdraw", "tier": "x1", "glyph": "bolt", "color": BUTTER},
            {"name": "YOLO", "tier": "x1", "glyph": "rocket", "color": SAGE},
            {"name": "Pair Extraordinaire", "tier": "x2", "glyph": "pair", "color": BLUSH},
            {"name": "Starstruck", "tier": "x1", "glyph": "star", "color": BUTTER},
            {"name": "Arctic Code", "tier": "x1", "glyph": "crystal", "color": TANGERINE},
        ],
    }

    if GITHUB_TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            avatarUrl(size: 240)
            createdAt
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name color } }
                }
              }
            }
            repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) { totalCount }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {
                totalContributions
                weeks { contributionDays { date contributionCount } }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {GITHUB_TOKEN}",
                "Content-Type": "application/json",
                "User-Agent": "Varshith-DevOps-Profile-Bot",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                u = (res.get("data") or {}).get("user")
                if u:
                    data["avatar_url"] = u.get("avatarUrl")
                    data["is_sample"] = False
                    data["followers"] = u["followers"]["totalCount"]
                    repos = u["repositories"]
                    data["repos"] = repos["totalCount"]
                    data["stars"] = sum(n["stargazerCount"] for n in repos["nodes"])
                    data["contributed_to"] = u["repositoriesContributedTo"]["totalCount"]
                    cc = u["contributionsCollection"]
                    data["commits"] = cc["totalCommitContributions"]
                    data["prs"] = cc["totalPullRequestContributions"]
                    data["issues"] = cc["totalIssueContributions"]
                    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
                    data["years"] = max(1, (dt.datetime.now(dt.timezone.utc) - created).days // 365)
                    cal_weeks = cc["contributionCalendar"]["weeks"]
                    if cal_weeks:
                        data["weeks"] = [w["contributionDays"] for w in cal_weeks]
                    # Aggregate languages by bytes
                    lang_bytes: dict[str, int] = {}
                    for n in repos["nodes"]:
                        for edge in n["languages"]["edges"]:
                            nm = edge["node"]["name"]
                            lang_bytes[nm] = lang_bytes.get(nm, 0) + edge["size"]
                    total_b = sum(lang_bytes.values())
                    if total_b > 0:
                        top = sorted(lang_bytes.items(), key=lambda x: -x[1])[:4]
                        other_b = total_b - sum(v for _, v in top)
                        palette = [TANGERINE, BUTTER, SAGE, BLUSH]
                        langs = [
                            {"name": nm, "pct": round(100.0 * sz / total_b, 1), "color": palette[i % 4]}
                            for i, (nm, sz) in enumerate(top)
                        ]
                        if other_b > 0:
                            langs.append({"name": "Other", "pct": round(100.0 * other_b / total_b, 1), "color": "#8E877E"})
                        data["languages"] = langs
        except Exception:
            pass

    # Scrape achievements from github.com/USERNAME?tab=achievements
    ach_html = _http_get(f"https://github.com/{USERNAME}?tab=achievements", timeout=4.0)
    if ach_html:
        txt = ach_html.decode("utf-8", errors="ignore")
        matches = re.findall(r'alt="Achievement:\s*([^"]+)"', txt)
        if matches:
            glyph_map = {
                "Pull Shark": ("shark", TANGERINE),
                "Quickdraw": ("bolt", BUTTER),
                "YOLO": ("rocket", SAGE),
                "Pair Extraordinaire": ("pair", BLUSH),
                "Starstruck": ("star", BUTTER),
                "Galaxy Brain": ("brain", SAGE),
                "Heart On Your Sleeve": ("heart", BLUSH),
                "Open Sourcerer": ("source", TANGERINE),
                "Public Sponsor": ("sponsor", BLUSH),
                "Arctic Code Vault Contributor": ("crystal", TANGERINE),
            }
            parsed = []
            seen = set()
            for m in matches:
                name = m.strip()
                if name in seen:
                    continue
                seen.add(name)
                tier_m = re.search(rf"{re.escape(name)}.*?x(\d+)", txt, re.DOTALL)
                tier = f"x{tier_m.group(1)}" if tier_m else "x1"
                g, col = glyph_map.get(name, ("star", TANGERINE))
                parsed.append({"name": name, "tier": tier, "glyph": g, "color": col})
            if parsed:
                data["achievements"] = parsed[:6]

    # Avatar fetch (GraphQL avatarUrl -> github.com/USER.png -> avatars.githubusercontent.com)
    av_bytes = None
    for av_url in [
        data.get("avatar_url"),
        f"https://github.com/{USERNAME}.png?size=240",
        f"https://avatars.githubusercontent.com/{USERNAME}?s=240",
    ]:
        if av_url:
            av_bytes = _http_get(av_url, timeout=6.0)
            if av_bytes:
                break
    if av_bytes:
        try:
            av_img = Image.open(io.BytesIO(av_bytes)).convert("RGB").resize((240, 240))
        except Exception:
            av_img = _generate_fallback_avatar()
    else:
        av_img = _generate_fallback_avatar()

    buf = io.BytesIO()
    av_img.save(buf, format="PNG", optimize=True)
    data["avatar_b64"] = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    data["avatar_img"] = av_img
    data["streaks"] = _compute_streaks(data["weeks"])
    return data


# ---------------------------------------------------------------------------
# SVG Document Builder & Validator
# ---------------------------------------------------------------------------
class SVGCard:
    """Helper to build a single self-contained SVG card with subsetted fonts."""

    def __init__(self, width: int, height: int, title: str = "") -> None:
        self.w = width
        self.h = height
        self.title = title
        self.defs: list[str] = []
        self.css: list[str] = []
        self.body: list[str] = []
        self.chars: dict[tuple[str, int], set[str]] = {
            ("Bricolage", 500): set(),
            ("Bricolage", 700): set(),
            ("Bricolage", 800): set(),
            ("Fragment", 400): set(),
        }

    def use_text(self, text: str, family: str = "Bricolage", weight: int = 500) -> str:
        self.chars.setdefault((family, weight), set()).update(text)
        return esc(text)

    def text_el(
        self,
        x: float,
        y: float,
        text: str,
        family: str = "Bricolage",
        weight: int = 500,
        size: float = 16,
        fill: str = TEXT,
        anchor: str = "start",
        extra: str = "",
    ) -> str:
        safe = self.use_text(text, family, weight)
        css_fam = "Bricolage Grotesque" if family == "Bricolage" else "Fragment Mono"
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{css_fam}, sans-serif" '
            f'font-weight="{weight}" font-size="{size:.1f}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{safe}</text>'
        )

    def add_def(self, s: str) -> None:
        self.defs.append(s)

    def add_css(self, s: str) -> None:
        self.css.append(s)

    def add(self, s: str) -> None:
        self.body.append(s)

    def render(self, filename: str, card_bg: bool = True) -> Path:
        used_map = {k: "".join(v) for k, v in self.chars.items() if v}
        font_css = FM.build_font_faces(used_map)
        reduced_css = (
            "@media (prefers-reduced-motion: reduce) { "
            "*, *::before, *::after { animation: none !important; transition: none !important; } "
            "}"
        )
        all_css = "\n".join([font_css] + ([] if STATIC_MODE else self.css) + [reduced_css])

        bg_rect = (
            f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" '
            f'rx="18" ry="18" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>'
            if card_bg
            else ""
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" '
            f'aria-label="{esc(self.title)}">\n'
            f"<defs>\n" + "\n".join(self.defs) + f"\n<style>\n{all_css}\n</style>\n</defs>\n"
            f"{bg_rect}\n" + "\n".join(self.body) + "\n</svg>\n"
        )
        # Validate well-formed XML
        ET.fromstring(svg.encode("utf-8"))
        out_path = CARDS_DIR / filename
        out_path.write_text(svg, encoding="utf-8")
        return out_path


def _icon_svg(icon_key: str, x: float, y: float, size: float, fill: str) -> str:
    """Render a 24x24 simple-icons path scaled and positioned at (x, y)."""
    ic = ICONS.get(icon_key, ICONS["github"])
    scale = size / 24.0
    return f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.4f})"><path d="{ic["path"]}" fill="{fill}"/></g>'


# ---------------------------------------------------------------------------
# Card 1: Header (1280x440)
# ---------------------------------------------------------------------------
def render_header(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 440, f"{USER_CONFIG['full_name']} - GitHub Profile Header")
    cx, cy = 215, 220
    av_r = 92

    # Defs: gradient ring, avatar clip, scan sweep gradient
    c.add_def(
        f'<linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        f'</linearGradient>'
        f'<clipPath id="avClip"><circle cx="{cx}" cy="{cy}" r="{av_r}"/></clipPath>'
        f'<linearGradient id="scanGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFD45C" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'</linearGradient>'
    )

    # Sample ~450 colour tiles from avatar photo inside circle
    av_small = data["avatar_img"].resize((24, 24))
    tiles_svg: list[str] = []
    tile_sz = (av_r * 2) / 24.0
    idx = 0
    for row in range(24):
        for col in range(24):
            px = (col + 0.5) * tile_sz - av_r
            py = (row + 0.5) * tile_sz - av_r
            if px * px + py * py > av_r * av_r:
                continue
            r, g, b = av_small.getpixel((col, row))
            tx = cx - av_r + col * tile_sz
            ty = cy - av_r + row * tile_sz
            h = int(hashlib.md5(f"{row}:{col}".encode()).hexdigest()[:6], 16)
            dx = ((h % 140) - 70)
            dy = (((h >> 7) % 140) - 70)
            rot = ((h >> 14) % 180) - 90
            tiles_svg.append(
                f'<rect class="tile" x="{tx:.1f}" y="{ty:.1f}" width="{tile_sz + 0.4:.1f}" '
                f'height="{tile_sz + 0.4:.1f}" fill="rgb({r},{g},{b})" '
                f'style="--dx:{dx}px;--dy:{dy}px;--r:{rot}deg;animation-delay:{(idx % 24) * 0.03:.2f}s"/>'
            )
            idx += 1

    # CSS animations for 14s avatar tile assembly, photo crossfade, scan sweep, and 4-role typewriter
    c.add_css(
        f"""
        @keyframes spinRing {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
        @keyframes tileCycle {{
          0%, 4% {{ opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.3); }}
          16%, 30% {{ opacity: 1; transform: translate(0, 0) rotate(0deg) scale(1); }}
          36%, 72% {{ opacity: 0; transform: translate(0, 0) scale(1); }}
          82%, 94% {{ opacity: 1; transform: translate(0, 0) rotate(0deg) scale(1); }}
          100% {{ opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.3); }}
        }}
        @keyframes photoFade {{
          0%, 24% {{ opacity: 0; }}
          34%, 74% {{ opacity: 1; }}
          82%, 100% {{ opacity: 0; }}
        }}
        @keyframes scanSweep {{
          0%, 35% {{ transform: translateX(-200px); opacity: 0; }}
          40% {{ opacity: 1; }}
          55% {{ transform: translateX(200px); opacity: 1; }}
          60%, 100% {{ transform: translateX(200px); opacity: 0; }}
        }}
        @keyframes cursorBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
        @keyframes role0 {{ 0%, 22% {{ opacity: 1; }} 25%, 100% {{ opacity: 0; }} }}
        @keyframes role1 {{ 0%, 24% {{ opacity: 0; }} 25%, 47% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
        @keyframes role2 {{ 0%, 49% {{ opacity: 0; }} 50%, 72% {{ opacity: 1; }} 75%, 100% {{ opacity: 0; }} }}
        @keyframes role3 {{ 0%, 74% {{ opacity: 0; }} 75%, 97% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
        @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.45; transform: scale(0.8); }} }}
        .spin-ring {{ transform-origin: {cx}px {cy}px; animation: spinRing 12s linear infinite; }}
        .tile {{ transform-box: fill-box; transform-origin: center; animation: tileCycle 14s ease-in-out infinite; }}
        .av-photo {{ animation: photoFade 14s ease-in-out infinite; }}
        .scan-bar {{ animation: scanSweep 14s ease-in-out infinite; }}
        .cursor {{ animation: cursorBlink 0.9s steps(1) infinite; }}
        .role-0 {{ animation: role0 16s linear infinite; }}
        .role-1 {{ animation: role1 16s linear infinite; opacity: 0; }}
        .role-2 {{ animation: role2 16s linear infinite; opacity: 0; }}
        .role-3 {{ animation: role3 16s linear infinite; opacity: 0; }}
        .pulse-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseDot 2.2s ease-in-out infinite; }}
        """
    )

    # Subtle ambient background grid dots on right side
    c.add(f'<circle cx="{cx}" cy="{cy}" r="185" fill="none" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 6" opacity="0.6"/>')

    # 52 radial bars showing weekly contributions in heat colours
    weeks = data["weeks"][-52:]
    while len(weeks) < 52:
        weeks = [[]] + weeks
    week_totals = [sum(d["contributionCount"] for d in w) for w in weeks]
    max_wk = max(week_totals) if any(week_totals) else 1
    bars_svg: list[str] = []
    for i, wt in enumerate(week_totals):
        ang = (i / 52.0) * 2 * math.pi - math.pi / 2
        ratio = wt / max_wk if max_wk else 0
        bar_len = 6 + ratio * 22
        r_in = 114
        r_out = r_in + bar_len
        x1, y1 = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)
        x2, y2 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
        h_idx = min(5, int(ratio * 5.99)) if wt > 0 else 0
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{HEAT_SCALE[h_idx]}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    c.add("<g>" + "".join(bars_svg) + "</g>")

    # 8 tech logos orbiting on dashed circle r=164
    orbit_r = 164
    c.add(f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" fill="none" stroke="{BORDER}" stroke-width="1.2" stroke-dasharray="4 6"/>')
    orbit_icons = ["azure", "aws", "googlecloud", "terraform", "docker", "kubernetes", "githubactions", "argocd"]
    orbit_g: list[str] = []
    for i, ik in enumerate(orbit_icons):
        ang = (i / 8.0) * 2 * math.pi
        ox = cx + orbit_r * math.cos(ang)
        oy = cy + orbit_r * math.sin(ang)
        col = "#" + ICONS[ik]["hex"]
        orbit_g.append(
            f'<g transform="translate({ox:.1f},{oy:.1f})">'
            f'<circle r="14" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
            f'{_icon_svg(ik, -8, -8, 16, col)}'
            f'</g>'
        )
    if STATIC_MODE:
        c.add("<g>" + "".join(orbit_g) + "</g>")
    else:
        c.add(
            f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
            f'to="360 {cx} {cy}" dur="36s" repeatCount="indefinite"/>' + "".join(orbit_g) + "</g>"
        )

    # Spinning gradient ring
    c.add(
        f'<circle class="spin-ring" cx="{cx}" cy="{cy}" r="{av_r + 10}" fill="none" '
        f'stroke="url(#ringGrad)" stroke-width="3.5" stroke-dasharray="140 24 60 20" stroke-linecap="round"/>'
    )

    # Avatar container (tiles + photo + scan sweep)
    c.add(f'<g clip-path="url(#avClip)">')
    c.add(f'<rect x="{cx - av_r}" y="{cy - av_r}" width="{av_r * 2}" height="{av_r * 2}" fill="{BG_ELEVATED}"/>')
    if not STATIC_MODE:
        c.add("".join(tiles_svg))
    photo_cls = "" if STATIC_MODE else ' class="av-photo"'
    c.add(
        f'<image{photo_cls} href="{data["avatar_b64"]}" x="{cx - av_r}" y="{cy - av_r}" '
        f'width="{av_r * 2}" height="{av_r * 2}" preserveAspectRatio="xMidYMid slice"/>'
    )
    if not STATIC_MODE:
        c.add(
            f'<rect class="scan-bar" x="{cx - 30}" y="{cy - av_r}" width="60" height="{av_r * 2}" '
            f'fill="url(#scanGrad)"/>'
        )
    c.add("</g>")

    # Status bubble
    st_text = USER_CONFIG["status"]
    st_w = FM.measure(st_text, "Fragment", 400, 11.5) + 34
    bx, by = cx + 22, cy + 84
    c.add(
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{st_w:.1f}" height="26" rx="13" '
        f'fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<circle class="pulse-dot" cx="{bx + 13:.1f}" cy="{by + 13:.1f}" r="4" fill="{SAGE}"/>'
        + c.text_el(bx + 23, by + 17, st_text, "Fragment", 400, 11.5, TEXT)
    )

    # Right column
    rx = 430
    c.add(c.text_el(rx, 66, "-/github $", "Fragment", 400, 15, TANGERINE))
    prompt_w = FM.measure("-/github $ ", "Fragment", 400, 15)
    c.add(c.text_el(rx + prompt_w, 66, "whoami", "Fragment", 400, 15, MUTED))

    if data["is_sample"]:
        badge_x = 1135
        c.add(
            f'<rect x="{badge_x}" y="46" width="108" height="24" rx="12" fill="{BG_SUBTLE}" stroke="{BORDER}"/>'
            + c.text_el(badge_x + 54, 62, "SAMPLE DATA", "Fragment", 400, 10.5, BUTTER, "middle")
        )

    # Name in Bricolage 800 at ~70px (measured with hmtx to guarantee no overflow)
    name_str = USER_CONFIG["full_name"]
    name_sz = FM.fit_size(name_str, 795, "Bricolage", 800, 70.0, 48.0)
    c.add(c.text_el(rx, 134, name_str, "Bricolage", 800, name_sz, TEXT))

    # Typewriter cycling 4 roles with tangerine block cursor
    role_y = 178
    roles = USER_CONFIG["roles"]
    if STATIC_MODE:
        rw = FM.measure(roles[0], "Fragment", 400, 19)
        c.add(c.text_el(rx, role_y, roles[0], "Fragment", 400, 19, BUTTER))
        c.add(f'<rect x="{rx + rw + 6:.1f}" y="{role_y - 16:.1f}" width="10" height="20" rx="2" fill="{TANGERINE}"/>')
    else:
        for i, role in enumerate(roles):
            rw = FM.measure(role, "Fragment", 400, 19)
            c.add(
                f'<g class="role-{i}">'
                + c.text_el(rx, role_y, role, "Fragment", 400, 19, BUTTER)
                + f'<rect class="cursor" x="{rx + rw + 6:.1f}" y="{role_y - 16:.1f}" width="10" height="20" rx="2" fill="{TANGERINE}"/>'
                + "</g>"
            )

    # Info lines with small drawn icons
    info_lines = [
        ("pin", USER_CONFIG["location"], TANGERINE, 224),
        ("cap", USER_CONFIG["college"], SAGE, 256),
        ("spark", f"Learning: {USER_CONFIG['learning']}", BLUSH, 288),
    ]
    for kind, txt, col, iy in info_lines:
        if kind == "pin":
            c.add(f'<path d="M{rx+7} {iy-12}a5 5 0 0 1 5 5c0 4-5 9-5 9s-5-5-5-9a5 5 0 0 1 5-5zm0 7a2 2 0 1 0 0-4 2 2 0 0 0 0 4z" fill="{col}"/>')
        elif kind == "cap":
            c.add(f'<path d="M{rx+7} {iy-12}l8 4-8 4-8-4 8-4zm-5 6v4l5 2.5 5-2.5v-4l-5 2.5-5-2.5z" fill="{col}"/>')
        else:
            c.add(f'<path d="M{rx+7} {iy-13}l1.8 4.2L13 {iy-7}l-4.2 1.8L{rx+7} {iy-1}l-1.8-4.2L{rx+1} {iy-7}l4.2-1.8z" fill="{col}"/>'.replace("L13", f"L{rx+13}"))
        c.add(c.text_el(rx + 26, iy - 2, txt, "Bricolage", 500, 15.5, MUTED))

    # Bottom 4 metric pills
    stats_items = [
        ("FOLLOWERS", str(data["followers"]), TANGERINE),
        ("STARS", str(data["stars"]), BUTTER),
        ("REPOS", str(data["repos"]), SAGE),
        ("YEARLY CONTRIBS", str(data["streaks"]["total"]), BLUSH),
    ]
    pill_w, gap = 186, 16
    for i, (lbl, val, col) in enumerate(stats_items):
        px = rx + i * (pill_w + gap)
        py = 324
        c.add(
            f'<rect x="{px}" y="{py}" width="{pill_w}" height="74" rx="12" fill="{BG_ELEVATED}" stroke="{BORDER}"/>'
            f'<rect x="{px}" y="{py}" width="4" height="74" rx="2" fill="{col}"/>'
            + c.text_el(px + 18, py + 26, lbl, "Fragment", 400, 10.5, MUTED)
            + c.text_el(px + 18, py + 58, val, "Bricolage", 800, 26, TEXT)
        )

    return c.render("01-header.svg")


# ---------------------------------------------------------------------------
# Card 2: About as a Chat App (1280x640)
# ---------------------------------------------------------------------------
def render_about(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 640, "About Varshith - Chat")
    c.add_def(f'<clipPath id="miniAv"><circle cx="48" cy="40" r="20"/></clipPath>')

    # Header bar
    c.add(f'<rect x="1" y="1" width="1278" height="78" rx="18" fill="{BG_ELEVATED}"/>')
    c.add(f'<line x1="0" y1="79" x2="1280" y2="79" stroke="{BORDER}" stroke-width="1"/>')
    c.add(f'<image href="{data["avatar_b64"]}" x="28" y="20" width="40" height="40" clip-path="url(#miniAv)" preserveAspectRatio="xMidYMid slice"/>')
    c.add(f'<circle cx="62" cy="54" r="6" fill="{SAGE}" stroke="{BG_ELEVATED}" stroke-width="2"/>')
    c.add(c.text_el(84, 38, USER_CONFIG["display_name"], "Bricolage", 700, 18, TEXT))
    c.add(c.text_el(84, 58, "online · usually replies in a commit", "Fragment", 400, 12.5, SAGE))

    messages = [
        ("left", "Hey Varshith! What do you focus on as an engineer?"),
        ("right", "Building resilient multi-cloud infra across Azure, AWS & GCP with Terraform."),
        ("left", "What's your daily Kubernetes & CI/CD toolkit?"),
        ("right", "EKS/AKS, Helm, ArgoCD, Docker, Azure DevOps, GitHub Actions & Jenkins."),
        ("left", "How do you handle observability and security?"),
        ("right", "Prometheus, Grafana & OpenTelemetry for metrics; Vault, SonarQube & Trivy for DevSecOps."),
        ("left", "What are you levelling up on right now?"),
        ("right", "Advanced Azure DevOps Pipelines, AKS Security & zero-trust DevSecOps."),
    ]

    # Typing indicator + staggered bubble keyframes on 22s loop
    css_lines = [
        "@keyframes dotBounce { 0%, 60%, 100% { transform: translateY(0); opacity: 0.4; } 30% { transform: translateY(-4px); opacity: 1; } }",
    ]
    y_cursor = 104
    for i, (side, msg) in enumerate(messages):
        t_start = i * 2.3
        t_pop = t_start + 0.75
        p_s = (t_start / 22.0) * 100
        p_p = (t_pop / 22.0) * 100
        css_lines.append(
            f"@keyframes typ{i} {{ 0%, {max(0, p_s-0.5):.1f}% {{ opacity: 0; }} {p_s:.1f}%, {p_p-0.5:.1f}% {{ opacity: 1; }} {p_p:.1f}%, 100% {{ opacity: 0; }} }}"
            f"@keyframes msg{i} {{ 0%, {p_p-0.5:.1f}% {{ opacity: 0; transform: translateY(6px); }} {p_p+1.5:.1f}%, 94% {{ opacity: 1; transform: translateY(0); }} 98%, 100% {{ opacity: 0; }} }}"
            f".typ-{i} {{ animation: typ{i} 22s linear infinite; opacity: 0; }}"
            f".msg-{i} {{ animation: msg{i} 22s ease-out infinite; }}"
        )
        max_tw = 680
        lines = FM.wrap_text(msg, max_tw - 36, "Bricolage", 500, 15.5)
        bw = max(FM.measure(ln, "Bricolage", 500, 15.5) for ln in lines) + 40
        bh = 22 + len(lines) * 21
        bx = 34 if side == "left" else (1246 - bw)
        fill = BG_SUBTLE if side == "left" else TANGERINE
        t_fill = TEXT if side == "left" else DARK_TEXT

        if not STATIC_MODE:
            # Typing 3-dot pill
            tx = 34 if side == "left" else (1246 - 68)
            c.add(
                f'<g class="typ-{i}">'
                f'<rect x="{tx}" y="{y_cursor}" width="68" height="36" rx="18" fill="{BG_SUBTLE}" stroke="{BORDER}"/>'
                f'<circle cx="{tx+20}" cy="{y_cursor+18}" r="3.5" fill="{MUTED}" style="animation:dotBounce 1s infinite 0s"/>'
                f'<circle cx="{tx+34}" cy="{y_cursor+18}" r="3.5" fill="{MUTED}" style="animation:dotBounce 1s infinite 0.15s"/>'
                f'<circle cx="{tx+48}" cy="{y_cursor+18}" r="3.5" fill="{MUTED}" style="animation:dotBounce 1s infinite 0.3s"/>'
                f'</g>'
            )

        cls = "" if STATIC_MODE else f' class="msg-{i}"'
        bubble = [
            f'<g{cls}>',
            f'<rect x="{bx:.1f}" y="{y_cursor}" width="{bw:.1f}" height="{bh}" rx="16" fill="{fill}"/>',
        ]
        for li, ln in enumerate(lines):
            bubble.append(c.text_el(bx + 20, y_cursor + 26 + li * 21, ln, "Bricolage", 500, 15.5, t_fill))
        bubble.append("</g>")
        c.add("".join(bubble))
        y_cursor += bh + 14

    c.add_css("\n".join(css_lines))
    return c.render("02-about.svg")


# ---------------------------------------------------------------------------
# Card 3: Tech Stack - 36 tools on 3 tilted 3D rings (1280x500)
# ---------------------------------------------------------------------------
def render_tech_stack(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 500, "Tech Stack - 36 Tools")
    c.add_def(
        f'<radialGradient id="creamBall" cx="35%" cy="30%" r="70%">'
        f'<stop offset="0%" stop-color="#FFFFFF"/>'
        f'<stop offset="55%" stop-color="#ECE6DC"/>'
        f'<stop offset="100%" stop-color="#B7AD9E"/>'
        f'</radialGradient>'
        f'<filter id="ballShadow" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#000000" flood-opacity="0.55"/>'
        f'</filter>'
    )
    c.add(c.text_el(36, 44, "TECH STACK", "Fragment", 400, 12.5, TANGERINE))
    c.add(c.text_el(36, 74, "36 Tools in Orbit", "Bricolage", 800, 28, TEXT))
    c.add(c.text_el(1244, 44, "THREE TILTED 3D RINGS", "Fragment", 400, 12, MUTED, "end"))

    centers = [225, 640, 1055]
    cy_ring = 285
    rx, ry = 165, 58

    for r_idx, ring in enumerate(USER_CONFIG["rings"]):
        rcx = centers[r_idx]
        tilt = -12 if r_idx != 1 else 10
        direction = 1 if r_idx % 2 == 0 else -1
        c.add(c.text_el(rcx, 122, ring["title"], "Fragment", 400, 12, ring["color"], "middle"))

        # Back/front clip paths in ring's local coordinate system
        c.add_def(
            f'<clipPath id="backClip{r_idx}"><rect x="-230" y="-130" width="460" height="130"/></clipPath>'
            f'<clipPath id="frontClip{r_idx}"><rect x="-230" y="0" width="460" height="130"/></clipPath>'
        )

        # Build elliptical path for animateMotion
        path_d = f"M {rx},0 A {rx},{ry} 0 1,{'1' if direction > 0 else '0'} {-rx},0 A {rx},{ry} 0 1,{'1' if direction > 0 else '0'} {rx},0"
        c.add_def(f'<path id="orbPath{r_idx}" d="{path_d}"/>')

        def make_items(is_front: bool) -> str:
            items_out: list[str] = []
            n = len(ring["items"])
            dur = 24.0
            for i, (ik, label) in enumerate(ring["items"]):
                phase = i / n
                if STATIC_MODE:
                    ang = phase * 2 * math.pi
                    ix = rx * math.cos(ang)
                    iy = ry * math.sin(ang)
                    if (iy >= 0) != is_front:
                        continue
                    sc = 0.72 + 0.38 * ((math.sin(ang) + 1) / 2)
                    op = 0.55 + 0.45 * ((math.sin(ang) + 1) / 2)
                    trans = f'transform="translate({ix:.1f},{iy:.1f}) scale({sc:.2f})" opacity="{op:.2f}"'
                    anim = ""
                else:
                    begin = f"-{phase * dur:.2f}s"
                    # Scale & opacity keyTimes synchronized with ellipse motion (0=right, 0.25=front/bottom, 0.5=left, 0.75=back/top, 1=right)
                    if direction > 0:
                        sc_vals = "0.90;1.12;0.90;0.70;0.90"
                        op_vals = "0.82;1.00;0.82;0.48;0.82"
                    else:
                        sc_vals = "0.90;0.70;0.90;1.12;0.90"
                        op_vals = "0.82;0.48;0.82;1.00;0.82"
                    trans = ""
                    anim = (
                        f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite">'
                        f'<mpath href="#orbPath{r_idx}"/></animateMotion>'
                        f'<animateTransform attributeName="transform" type="scale" values="{sc_vals}" '
                        f'keyTimes="0;0.25;0.5;0.75;1" dur="{dur}s" begin="{begin}" repeatCount="indefinite" additive="sum"/>'
                        f'<animate attributeName="opacity" values="{op_vals}" '
                        f'keyTimes="0;0.25;0.5;0.75;1" dur="{dur}s" begin="{begin}" repeatCount="indefinite"/>'
                    )
                ic = ICONS.get(ik, ICONS["github"])
                col = darken_hex("#" + ic["hex"])
                items_out.append(
                    f'<g {trans}>{anim}'
                    f'<circle r="21" fill="url(#creamBall)" filter="url(#ballShadow)"/>'
                    f'<circle r="20.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="1"/>'
                    f'<ellipse cx="-6" cy="-8" rx="7" ry="4" fill="#FFFFFF" opacity="0.65" transform="rotate(-25 -6 -8)"/>'
                    f'{_icon_svg(ik, -11, -11, 22, col)}'
                    f'</g>'
                )
            return "".join(items_out)

        c.add(f'<g transform="translate({rcx},{cy_ring}) rotate({tilt})">')
        c.add(f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="none" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="4 5"/>')
        c.add(f'<g clip-path="url(#backClip{r_idx})">{make_items(False)}</g>')
        # Center core badge
        c.add(
            f'<g transform="rotate({-tilt})">'
            f'<circle r="34" fill="{BG_ELEVATED}" stroke="{ring["color"]}" stroke-width="1.5"/>'
            + c.text_el(0, 5, f"{len(ring['items'])}", "Bricolage", 800, 22, TEXT, "middle")
            + "</g>"
        )
        c.add(f'<g clip-path="url(#frontClip{r_idx})">{make_items(True)}</g>')
        c.add("</g>")

        # Compact legend under each ring
        names_str = " · ".join(lbl for _, lbl in ring["items"][:6])
        names_str2 = " · ".join(lbl for _, lbl in ring["items"][6:])
        c.add(c.text_el(rcx, 434, names_str, "Fragment", 400, 10.5, MUTED, "middle"))
        c.add(c.text_el(rcx, 452, names_str2, "Fragment", 400, 10.5, MUTED, "middle"))

    return c.render("03-tech-stack.svg")


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats (630x380)
# ---------------------------------------------------------------------------
def _calc_rank(data: dict[str, Any]) -> str:
    score = (
        data["commits"] * 0.5
        + data["prs"] * 4
        + data["stars"] * 3
        + data["followers"] * 2
        + data["repos"] * 2
    )
    if score >= 1200:
        return "S"
    if score >= 800:
        return "A+"
    if score >= 500:
        return "A"
    if score >= 300:
        return "A-"
    if score >= 150:
        return "B+"
    return "B"


def render_stats_card(data: dict[str, Any]) -> Path:
    c = SVGCard(630, 380, "GitHub Stats")
    c.add_def(
        f'<linearGradient id="goldCoin" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFF0A8"/>'
        f'<stop offset="45%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="#C87E1E"/>'
        f'</linearGradient>'
    )
    c.add_css(
        """
        @keyframes coinFlip {
          0%, 72% { transform: scaleX(1); }
          84% { transform: scaleX(0.08); }
          96%, 100% { transform: scaleX(1); }
        }
        @keyframes barGrow {
          0% { transform: scaleY(0.05); opacity: 0; }
          100% { transform: scaleY(1); opacity: 1; }
        }
        .coin { transform-box: fill-box; transform-origin: center; animation: coinFlip 6s ease-in-out infinite; }
        .iso-bar { transform-box: fill-box; transform-origin: bottom; animation: barGrow 1.1s cubic-bezier(0.22,1,0.36,1) both; }
        """
    )

    c.add(c.text_el(28, 42, "GITHUB STATS", "Fragment", 400, 12, TANGERINE))
    c.add(c.text_el(28, 70, "Activity & Rank", "Bricolage", 800, 24, TEXT))

    metrics = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], SAGE),
        ("Stars", data["stars"], BLUSH),
        ("Repos", data["repos"], TANGERINE),
        ("Contrib", data["contributed_to"], BUTTER),
    ]
    base_y = 310
    max_log = max(math.log10(v + 1) for _, v, _ in metrics) or 1.0
    bw = 34
    for i, (lbl, val, col) in enumerate(metrics):
        bx = 42 + i * 64
        h = 26 + (math.log10(val + 1) / max_log) * 165
        dx, dy = 12, -8
        top_y = base_y - h
        cls = "" if STATIC_MODE else f' class="iso-bar" style="animation-delay:{i * 0.1:.1f}s"'
        c.add(
            f'<g{cls}>'
            # Front face
            f'<rect x="{bx}" y="{top_y:.1f}" width="{bw}" height="{h:.1f}" fill="{col}"/>'
            # Top isometric face
            f'<polygon points="{bx},{top_y:.1f} {bx+dx},{top_y+dy:.1f} {bx+bw+dx},{top_y+dy:.1f} {bx+bw},{top_y:.1f}" fill="#FFFFFF" fill-opacity="0.32"/>'
            f'<polygon points="{bx},{top_y:.1f} {bx+dx},{top_y+dy:.1f} {bx+bw+dx},{top_y+dy:.1f} {bx+bw},{top_y:.1f}" fill="{col}" fill-opacity="0.72"/>'
            # Right isometric side face
            f'<polygon points="{bx+bw},{top_y:.1f} {bx+bw+dx},{top_y+dy:.1f} {bx+bw+dx},{base_y+dy} {bx+bw},{base_y}" fill="#000000" fill-opacity="0.28"/>'
            + c.text_el(bx + bw / 2 + 4, top_y - 16, str(val), "Fragment", 400, 12, TEXT, "middle")
            + "</g>"
        )
        c.add(c.text_el(bx + bw / 2, base_y + 24, lbl, "Fragment", 400, 11, MUTED, "middle"))

    # Gold 3D Rank Coin on the right
    rank = _calc_rank(data)
    coin_cx, coin_cy = 522, 196
    coin_cls = "" if STATIC_MODE else ' class="coin"'
    c.add(
        f'<g{coin_cls}>'
        f'<ellipse cx="{coin_cx + 6}" cy="{coin_cy + 4}" rx="64" ry="64" fill="#9A5B13"/>'
        f'<circle cx="{coin_cx}" cy="{coin_cy}" r="64" fill="url(#goldCoin)" stroke="#FFF2B8" stroke-width="2"/>'
        f'<circle cx="{coin_cx}" cy="{coin_cy}" r="53" fill="none" stroke="#9A5B13" stroke-width="1.5" stroke-dasharray="4 3"/>'
        + c.text_el(coin_cx, coin_cy + 18, rank, "Bricolage", 800, 52, DARK_TEXT, "middle")
        + "</g>"
    )
    c.add(c.text_el(coin_cx, 294, "OVERALL RANK", "Fragment", 400, 11, MUTED, "middle"))
    return c.render("04a-github-stats.svg")


# ---------------------------------------------------------------------------
# Card 4b: Most Used Languages - Tilted 3D Donut (630x380)
# ---------------------------------------------------------------------------
def render_languages_card(data: dict[str, Any]) -> Path:
    c = SVGCard(630, 380, "Most Used Languages")
    c.add_css(
        """
        @keyframes liftTop {
          0%, 30% { transform: translateY(0px); }
          50%, 75% { transform: translateY(-12px); }
          95%, 100% { transform: translateY(0px); }
        }
        .lift-slice { animation: liftTop 6s ease-in-out infinite; }
        """
    )
    c.add(c.text_el(28, 42, "MOST USED LANGUAGES", "Fragment", 400, 12, BUTTER))
    c.add(c.text_el(28, 70, "Codebase Breakdown", "Bricolage", 800, 24, TEXT))

    cx, cy = 195, 206
    rx, ry = 128, 72
    irx, iry = 66, 37
    depth = 24
    langs = data["languages"]
    total = sum(l["pct"] for l in langs) or 100.0

    start_ang = -math.pi * 0.75
    slices: list[tuple[float, float, dict[str, Any]]] = []
    for l in langs:
        sweep = (l["pct"] / total) * 2 * math.pi
        slices.append((start_ang, start_ang + sweep, l))
        start_ang += sweep

    def arc_ring(a0: float, a1: float, y_off: float = 0.0) -> str:
        x0, y0 = cx + rx * math.cos(a0), cy + y_off + ry * math.sin(a0)
        x1, y1 = cx + rx * math.cos(a1), cy + y_off + ry * math.sin(a1)
        ix1, iy1 = cx + irx * math.cos(a1), cy + y_off + iry * math.sin(a1)
        ix0, iy0 = cx + irx * math.cos(a0), cy + y_off + iry * math.sin(a0)
        large = 1 if (a1 - a0) > math.pi else 0
        return (
            f"M {x0:.2f},{y0:.2f} A {rx},{ry} 0 {large},1 {x1:.2f},{y1:.2f} "
            f"L {ix1:.2f},{iy1:.2f} A {irx},{iry} 0 {large},0 {ix0:.2f},{iy0:.2f} Z"
        )

    def wall_quad(a0: float, a1: float) -> str:
        x0, y0 = cx + rx * math.cos(a0), cy + ry * math.sin(a0)
        x1, y1 = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
        large = 1 if (a1 - a0) > math.pi else 0
        return (
            f"M {x0:.2f},{y0:.2f} A {rx},{ry} 0 {large},1 {x1:.2f},{y1:.2f} "
            f"L {x1:.2f},{y1+depth:.2f} A {rx},{ry} 0 {large},0 {x0:.2f},{y0+depth:.2f} Z"
        )

    # Draw extruded front walls first, then top faces
    for idx, (a0, a1, l) in enumerate(slices):
        cls = ' class="lift-slice"' if (idx == 0 and not STATIC_MODE) else ""
        c.add(f'<g{cls}>')
        # Extruded wall
        c.add(f'<path d="{wall_quad(a0, a1)}" fill="{l["color"]}" fill-opacity="0.55" stroke="{BG}" stroke-width="1"/>')
        # Top face
        c.add(f'<path d="{arc_ring(a0, a1)}" fill="{l["color"]}" stroke="{BG}" stroke-width="1.5"/>')
        c.add("</g>")

    # Legend on right
    lx = 368
    for idx, l in enumerate(langs):
        ly = 122 + idx * 46
        c.add(
            f'<rect x="{lx}" y="{ly}" width="12" height="12" rx="3" fill="{l["color"]}"/>'
            + c.text_el(lx + 22, ly + 11, l["name"], "Bricolage", 700, 14.5, TEXT)
            + c.text_el(lx + 224, ly + 11, f'{l["pct"]:.1f}%', "Fragment", 400, 13, MUTED, "end")
            + f'<rect x="{lx + 22}" y="{ly + 20}" width="202" height="5" rx="2.5" fill="{BG_SUBTLE}"/>'
            + f'<rect x="{lx + 22}" y="{ly + 20}" width="{max(6, 202 * l["pct"] / 100.0):.1f}" height="5" rx="2.5" fill="{l["color"]}"/>'
        )
    return c.render("04b-languages.svg")


# ---------------------------------------------------------------------------
# Card 5: Streak Card (1280x230)
# ---------------------------------------------------------------------------
def render_streak(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 230, "Contribution Streak")
    st = data["streaks"]
    c.add_css(
        """
        @keyframes flameFlicker {
          0%, 100% { transform: scaleY(1) scaleX(1); }
          50% { transform: scaleY(1.12) scaleX(0.94); }
        }
        .flame { transform-box: fill-box; transform-origin: bottom center; animation: flameFlicker 1.4s ease-in-out infinite; }
        """
    )

    # 3 equal columns
    cols = [
        (213, "TOTAL CONTRIBUTIONS", f"{st['total']:,}", st["total_range"], BUTTER, False),
        (640, "CURRENT STREAK", f"{st['current']} days", st["current_range"], TANGERINE, True),
        (1067, "LONGEST STREAK", f"{st['longest']} days", st["longest_range"], SAGE, False),
    ]
    c.add(f'<line x1="426" y1="36" x2="426" y2="194" stroke="{BORDER}"/>')
    c.add(f'<line x1="853" y1="36" x2="853" y2="194" stroke="{BORDER}"/>')

    for cx, title, val, rng, col, is_center in cols:
        if is_center:
            r = 58
            circ = 2 * math.pi * r
            pct = min(1.0, st["current"] / max(1, st["longest"])) if st["longest"] else 0.5
            dash = circ * pct
            c.add(
                f'<circle cx="{cx}" cy="108" r="{r}" fill="none" stroke="{BG_SUBTLE}" stroke-width="7"/>'
                f'<circle cx="{cx}" cy="108" r="{r}" fill="none" stroke="{TANGERINE}" stroke-width="7" '
                f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {cx} 108)"/>'
            )
            # Animated flame icon
            flame_cls = "" if STATIC_MODE else ' class="flame"'
            c.add(
                f'<g{flame_cls} transform="translate({cx - 10}, 42)">'
                f'<path d="M10 0C10 0 18 7 18 14a8 8 0 1 1-16 0c0-4 2.5-7.5 4.5-9.5 0 2.5 1.5 3.5 1.5 3.5S9 4 10 0z" fill="{TANGERINE}"/>'
                f'<path d="M10 8c0 0 4 3.5 4 7a4 4 0 1 1-8 0c0-2 1.5-4 4-7z" fill="{BUTTER}"/>'
                f'</g>'
            )
            c.add(c.text_el(cx, 120, str(st["current"]), "Bricolage", 800, 36, TEXT, "middle"))
            c.add(c.text_el(cx, 140, "DAYS", "Fragment", 400, 11, TANGERINE, "middle"))
            c.add(c.text_el(cx, 192, title, "Fragment", 400, 11.5, MUTED, "middle"))
            c.add(c.text_el(cx, 210, rng, "Fragment", 400, 10.5, MUTED, "middle"))
        else:
            c.add(c.text_el(cx, 62, title, "Fragment", 400, 12, col, "middle"))
            c.add(c.text_el(cx, 124, val, "Bricolage", 800, 44, TEXT, "middle"))
            c.add(c.text_el(cx, 168, rng, "Fragment", 400, 11.5, MUTED, "middle"))

    return c.render("05-streak.svg")


# ---------------------------------------------------------------------------
# Card 6: Contribution Tetris (1280x360)
# ---------------------------------------------------------------------------
def render_tetris(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 360, "Contribution Tetris")
    weeks = data["weeks"][-53:]
    st = data["streaks"]

    c.add_def(
        f'<linearGradient id="sweepG" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFD45C" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'</linearGradient>'
    )

    c.add(c.text_el(32, 40, "CONTRIBUTION TETRIS", "Fragment", 400, 12, TANGERINE))
    c.add(c.text_el(32, 68, f"{st['total']:,} Contributions in the Last Year", "Bricolage", 800, 22, TEXT))

    # Less-to-More legend
    lx = 1040
    c.add(c.text_el(lx - 10, 40, "Less", "Fragment", 400, 11, MUTED, "end"))
    for i, col in enumerate(HEAT_SCALE):
        c.add(f'<rect x="{lx + i * 20}" y="29" width="14" height="14" rx="3" fill="{col}"/>')
    c.add(c.text_el(lx + 128, 40, "More", "Fragment", 400, 11, MUTED))

    gx, gy = 72, 114
    cell, gap = 16, 5
    step = cell + gap

    # Weekday labels
    for d_idx, d_lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        c.add(c.text_el(34, gy + d_idx * step + 13, d_lbl, "Fragment", 400, 11, MUTED))

    # Month labels
    last_m = -1
    for w_idx, w in enumerate(weeks):
        if not w:
            continue
        dt_first = dt.date.fromisoformat(w[0]["date"])
        if dt_first.month != last_m:
            last_m = dt_first.month
            c.add(c.text_el(gx + w_idx * step, gy - 12, dt_first.strftime("%b"), "Fragment", 400, 11, MUTED))

    max_cnt = max((d["contributionCount"] for w in weeks for d in w), default=1) or 1
    busiest_pos = (0, 0)
    busiest_val = -1
    today_pos = (len(weeks) - 1, len(weeks[-1]) - 1) if weeks and weeks[-1] else (0, 0)

    # CSS keyframes for 16s Tetris drop + hold + clear loop
    css_parts = [
        """
        @keyframes craneMove {
          0% { transform: translateX(0px); }
          55% { transform: translateX(1080px); }
          60%, 100% { transform: translateX(0px); }
        }
        @keyframes sweepLight {
          0%, 55% { transform: translateX(-180px); opacity: 0; }
          68% { opacity: 1; }
          82% { transform: translateX(1200px); opacity: 1; }
          85%, 100% { transform: translateX(1200px); opacity: 0; }
        }
        @keyframes todayPulse {
          0%, 100% { stroke-opacity: 1; }
          50% { stroke-opacity: 0.25; }
        }
        .crane { animation: craneMove 16s linear infinite; }
        .sweep-light { animation: sweepLight 16s ease-in-out infinite; }
        .today-cell { animation: todayPulse 1.6s ease-in-out infinite; }
        """
    ]

    grid_rects: list[str] = []
    for w_idx, w in enumerate(weeks):
        drop_start = (w_idx / max(1, len(weeks))) * 54.0
        drop_end = min(62.0, drop_start + 5.0)
        if not STATIC_MODE:
            css_parts.append(
                f"@keyframes col{w_idx} {{"
                f"0%, {drop_start:.1f}% {{ opacity: 0; transform: translateY(-42px); }}"
                f"{drop_end:.1f}% {{ opacity: 1; transform: translateY(3px); }}"
                f"{drop_end+2:.1f}%, 86% {{ opacity: 1; transform: translateY(0); }}"
                f"92% {{ opacity: 0.8; transform: scale(1.22); }}"
                f"98%, 100% {{ opacity: 0; transform: scale(0.2); }}"
                f"}}"
                f".tcol-{w_idx} {{ transform-box: fill-box; transform-origin: center; animation: col{w_idx} 16s ease-out infinite; }}"
            )
        col_g = [f'<g{"" if STATIC_MODE else f" class=\"tcol-{w_idx}\""}>']
        for d_idx, d in enumerate(w):
            cnt = d["contributionCount"]
            if cnt > busiest_val:
                busiest_val = cnt
                busiest_pos = (w_idx, d_idx)
            h_idx = 0 if cnt == 0 else min(5, 1 + int((cnt / max_cnt) * 4.99))
            cx_r = gx + w_idx * step
            cy_r = gy + d_idx * step
            extra = ' class="today-cell" stroke="#FFFFFF" stroke-width="1.8"' if (w_idx, d_idx) == today_pos else ""
            col_g.append(f'<rect x="{cx_r}" y="{cy_r}" width="{cell}" height="{cell}" rx="3.5" fill="{HEAT_SCALE[h_idx]}"{extra}/>')
        col_g.append("</g>")
        grid_rects.append("".join(col_g))

    c.add_css("\n".join(css_parts))

    # Gantry crane rail & trolley
    c.add(f'<line x1="{gx - 8}" y1="84" x2="{gx + 53 * step}" y2="84" stroke="{BORDER}" stroke-width="3"/>')
    if not STATIC_MODE:
        c.add(
            f'<g class="crane">'
            f'<rect x="{gx - 12}" y="76" width="28" height="12" rx="3" fill="{BUTTER}"/>'
            f'<line x1="{gx + 2}" y1="88" x2="{gx + 2}" y2="104" stroke="{MUTED}" stroke-width="1.5"/>'
            f'<rect x="{gx - 4}" y="100" width="12" height="10" rx="2" fill="{TANGERINE}"/>'
            f'</g>'
        )

    c.add("".join(grid_rects))

    # Light sweep overlay
    if not STATIC_MODE:
        c.add(f'<rect class="sweep-light" x="{gx}" y="{gy}" width="110" height="{7 * step}" fill="url(#sweepG)"/>')

    # Busiest day tooltip
    bw_i, bd_i = busiest_pos
    tip_x = min(1090, max(100, gx + bw_i * step - 45))
    tip_txt = f"Peak: {st['busiest_count']} on {st['busiest_date']}"
    tip_w = FM.measure(tip_txt, "Fragment", 400, 11) + 22
    c.add(
        f'<rect x="{tip_x}" y="276" width="{tip_w:.1f}" height="26" rx="8" fill="{BG_ELEVATED}" stroke="{TANGERINE}"/>'
        + c.text_el(tip_x + 11, 293, tip_txt, "Fragment", 400, 11, TEXT)
    )
    c.add(c.text_el(32, 330, "53 weeks · drop-in build & clear cycle", "Fragment", 400, 11, MUTED))

    return c.render("06-contribution-tetris.svg")


# ---------------------------------------------------------------------------
# Card 7: Contribution Activity - 60-day 3D Extruded Ribbon (1280x360)
# ---------------------------------------------------------------------------
def render_activity_ribbon(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 360, "Contribution Activity - 60 Days")
    vals = data["streaks"]["daily_last_60"]
    max_v = max(vals) if any(vals) else 1

    c.add_def(
        f'<linearGradient id="frontFace" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.92"/>'
        f'<stop offset="100%" stop-color="{BG_SUBTLE}" stop-opacity="0.35"/>'
        f'</linearGradient>'
    )
    c.add_css(
        """
        @keyframes ribbonRise {
          0% { transform: scaleY(0.05); opacity: 0; }
          100% { transform: scaleY(1); opacity: 1; }
        }
        .ribbon-g { transform-box: fill-box; transform-origin: bottom; animation: ribbonRise 1.2s cubic-bezier(0.22,1,0.36,1) both; }
        """
    )

    c.add(c.text_el(32, 42, "CONTRIBUTION ACTIVITY", "Fragment", 400, 12, BUTTER))
    c.add(c.text_el(32, 70, "Last 60 Days · 3D Extruded Ribbon", "Bricolage", 800, 22, TEXT))

    # Isometric floor grid
    ox, oy = 76, 296
    step_x = 18.0
    depth_dx, depth_dy = 34.0, -24.0
    for row_i in range(5):
        ry = oy - row_i * 6.0
        rx0 = ox + row_i * 8.5
        c.add(f'<line x1="{rx0:.1f}" y1="{ry:.1f}" x2="{rx0 + 59 * step_x:.1f}" y2="{ry:.1f}" stroke="{BORDER}" stroke-width="1"/>')
    for col_i in range(0, 60, 5):
        cx0 = ox + col_i * step_x
        c.add(f'<line x1="{cx0:.1f}" y1="{oy:.1f}" x2="{cx0 + depth_dx:.1f}" y2="{oy + depth_dy:.1f}" stroke="{BORDER}" stroke-width="1"/>')

    # Compute 3D ribbon coordinates
    pts_front: list[tuple[float, float]] = []
    pts_back: list[tuple[float, float]] = []
    peak_i = 0
    for i, v in enumerate(vals):
        if v > vals[peak_i]:
            peak_i = i
        h = 8.0 + (v / max_v) * 148.0
        fx = ox + i * step_x
        fy = oy - h
        pts_front.append((fx, fy))
        pts_back.append((fx + depth_dx, fy + depth_dy))

    def lerp_hex(t: float) -> str:
        # Butter (#FFD45C) at high, Tangerine (#FF8A3D) at mid/low
        r = int(255)
        g = int(138 + t * (212 - 138))
        b = int(61 + t * (92 - 61))
        return f"#{r:02X}{g:02X}{b:02X}"

    ribbon_cls = "" if STATIC_MODE else ' class="ribbon-g"'
    c.add(f'<g{ribbon_cls}>')

    # Front extruded polygon
    poly_pts = [f"{ox},{oy}"] + [f"{x:.1f},{y:.1f}" for x, y in pts_front] + [f"{pts_front[-1][0]:.1f},{oy}"]
    c.add(f'<polygon points="{" ".join(poly_pts)}" fill="url(#frontFace)"/>')

    # Roof quads shaded butter to tangerine by height
    for i in range(len(vals) - 1):
        x0, y0 = pts_front[i]
        x1, y1 = pts_front[i + 1]
        bx0, by0 = pts_back[i]
        bx1, by1 = pts_back[i + 1]
        avg_h = ((vals[i] + vals[i + 1]) * 0.5) / max_v
        qcol = lerp_hex(avg_h)
        c.add(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {bx1:.1f},{by1:.1f} {bx0:.1f},{by0:.1f}" '
            f'fill="{qcol}" stroke="{BG}" stroke-opacity="0.35" stroke-width="0.6"/>'
        )

    # Top ridge path
    ridge_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts_front)
    c.add(f'<path id="ridgePath" d="{ridge_d}" fill="none" stroke="#FFF2C2" stroke-width="2.2"/>')

    # Peak tag
    px, py = pts_front[peak_i]
    pk_txt = f"Peak: {vals[peak_i]}"
    pk_w = FM.measure(pk_txt, "Fragment", 400, 11) + 18
    tag_x = min(1130, max(50, px - pk_w / 2))
    c.add(
        f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{py - 18:.1f}" stroke="{BUTTER}" stroke-width="1.5"/>'
        f'<rect x="{tag_x:.1f}" y="{py - 44:.1f}" width="{pk_w:.1f}" height="24" rx="8" fill="{BG_ELEVATED}" stroke="{BUTTER}"/>'
        + c.text_el(tag_x + pk_w / 2, py - 28, pk_txt, "Fragment", 400, 11, TEXT, "middle")
    )

    # Dot riding the ridge via animateMotion
    if STATIC_MODE:
        c.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="#FFFFFF" stroke="{TANGERINE}" stroke-width="2.5"/>')
    else:
        c.add(
            f'<circle r="5.5" fill="#FFFFFF" stroke="{TANGERINE}" stroke-width="2.5">'
            f'<animateMotion dur="7s" repeatCount="indefinite"><mpath href="#ridgePath"/></animateMotion>'
            f'</circle>'
        )

    c.add("</g>")
    c.add(c.text_el(ox, 330, "60 days ago", "Fragment", 400, 11, MUTED))
    c.add(c.text_el(ox + 59 * step_x, 330, "Today", "Fragment", 400, 11, MUTED, "end"))
    return c.render("07-activity-ribbon.svg")


# ---------------------------------------------------------------------------
# Card 8: Trophy Cabinet - 7 Auto-Ranked 3D Metal Trophies (1280x340)
# ---------------------------------------------------------------------------
def render_trophy_cabinet(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 340, "Trophy Cabinet")
    c.add_css(
        """
        @keyframes trophyFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-6px); } }
        .t-float { animation: trophyFloat 3.4s ease-in-out infinite; }
        """
    )

    # Cylindrical metal gradients (gold, silver, bronze) with sliding sheen
    metals = {
        "GOLD": ("#FFF2A8", "#FFD45C", "#B66F17"),
        "SILVER": ("#FFFFFF", "#C9CED6", "#6D7480"),
        "BRONZE": ("#F5B895", "#D17A47", "#7A3D1C"),
    }
    for m_name, (c1, c2, c3) in metals.items():
        anim = "" if STATIC_MODE else '<animate attributeName="x1" values="-40%;60%;-40%" dur="4.5s" repeatCount="indefinite"/><animate attributeName="x2" values="60%;160%;60%" dur="4.5s" repeatCount="indefinite"/>'
        c.add_def(
            f'<linearGradient id="metal_{m_name}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{c3}"/>'
            f'<stop offset="35%" stop-color="{c2}"/>'
            f'<stop offset="52%" stop-color="{c1}"/>'
            f'<stop offset="70%" stop-color="{c2}"/>'
            f'<stop offset="100%" stop-color="{c3}"/>'
            f'{anim}</linearGradient>'
        )

    c.add_def(
        f'<linearGradient id="spotGrad" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="#FFD45C" stop-opacity="0"/>'
        f'</linearGradient>'
    )

    c.add(c.text_el(32, 42, "TROPHY CABINET", "Fragment", 400, 12, TANGERINE))
    c.add(c.text_el(32, 70, "7 Auto-Ranked Milestones", "Bricolage", 800, 22, TEXT))

    specs = [
        ("Commits", data["commits"], 500, 150),
        ("Stars", data["stars"], 100, 30),
        ("Pull Reqs", data["prs"], 80, 25),
        ("Repos", data["repos"], 30, 12),
        ("Followers", data["followers"], 80, 25),
        ("Issues", data["issues"], 50, 15),
        ("Years", data["years"], 5, 2),
    ]

    for i, (title, val, gold_t, silver_t) in enumerate(specs):
        cx = 114 + i * 175
        if val >= gold_t:
            tier, nxt, bar_col = "GOLD", gold_t, BUTTER
        elif val >= silver_t:
            tier, nxt, bar_col = "SILVER", gold_t, "#C9CED6"
        else:
            tier, nxt, bar_col = "BRONZE", silver_t, TANGERINE
        pct = min(1.0, val / max(1, nxt))

        # Spotlight cone
        c.add(f'<polygon points="{cx - 18},88 {cx + 18},88 {cx + 56},250 {cx - 56},250" fill="url(#spotGrad)"/>')

        # 3D Pedestal
        c.add(
            f'<ellipse cx="{cx}" cy="248" rx="44" ry="10" fill="{BG_ELEVATED}" stroke="{BORDER}"/>'
            f'<rect x="{cx - 44}" y="248" width="88" height="14" fill="{BG_SUBTLE}"/>'
            f'<ellipse cx="{cx}" cy="262" rx="44" ry="10" fill="{BG_SUBTLE}" stroke="{BORDER}"/>'
        )

        # Floating 3D Trophy Cup
        fl_cls = "" if STATIC_MODE else f' class="t-float" style="animation-delay:{i * 0.25:.2f}s"'
        c.add(
            f'<g{fl_cls}>'
            # Handles
            f'<path d="M{cx-22} 134 C{cx-38} 134, {cx-38} 162, {cx-18} 166" fill="none" stroke="url(#metal_{tier})" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M{cx+22} 134 C{cx+38} 134, {cx+38} 162, {cx+18} 166" fill="none" stroke="url(#metal_{tier})" stroke-width="4.5" stroke-linecap="round"/>'
            # Cup body
            f'<path d="M{cx-24} 124 L{cx+24} 124 L{cx+16} 174 C{cx+14} 188, {cx-14} 188, {cx-16} 174 Z" fill="url(#metal_{tier})"/>'
            f'<ellipse cx="{cx}" cy="124" rx="24" ry="6" fill="#FFFFFF" fill-opacity="0.25"/>'
            # Stem & Base
            f'<rect x="{cx-5}" y="184" width="10" height="22" fill="url(#metal_{tier})"/>'
            f'<ellipse cx="{cx}" cy="212" rx="20" ry="6" fill="url(#metal_{tier})"/>'
            + c.text_el(cx, 158, tier[0], "Bricolage", 800, 18, DARK_TEXT, "middle")
            + "</g>"
        )

        # Labels & progress bar
        c.add(c.text_el(cx, 286, title.upper(), "Fragment", 400, 11, MUTED, "middle"))
        c.add(c.text_el(cx, 304, f"{val} · {tier}", "Bricolage", 700, 13.5, TEXT, "middle"))
        c.add(f'<rect x="{cx - 46}" y="314" width="92" height="5" rx="2.5" fill="{BG_SUBTLE}"/>')
        c.add(f'<rect x="{cx - 46}" y="314" width="{max(8, 92 * pct):.1f}" height="5" rx="2.5" fill="{bar_col}"/>')

    return c.render("08-trophy-cabinet.svg")


# ---------------------------------------------------------------------------
# Card 9: GitHub Achievements (1280x280)
# ---------------------------------------------------------------------------
def _achievement_glyph(glyph: str, cx: float, cy: float, col: str) -> str:
    if glyph == "bolt":
        return f'<path d="M{cx+2} {cy-18}L{cx-10} {cy+2}h10l-4 16 14-20h-10z" fill="{col}"/>'
    if glyph == "rocket":
        return f'<path d="M{cx} {cy-18}c6 6 8 14 8 22l-8-4-8 4c0-8 2-16 8-22zm0 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z" fill="{col}"/>'
    if glyph == "pair":
        return f'<circle cx="{cx-7}" cy="{cy-6}" r="6" fill="{col}"/><circle cx="{cx+7}" cy="{cy-6}" r="6" fill="{col}" opacity="0.75"/><path d="M{cx-16} {cy+14}a9 9 0 0 1 18 0M{cx-2} {cy+14}a9 9 0 0 1 18 0" fill="{col}"/>'
    if glyph == "crystal":
        return f'<polygon points="{cx},{cy-18} {cx+14},{cy} {cx},{cy+18} {cx-14},{cy}" fill="{col}"/>'
    if glyph == "shark":
        return f'<path d="M{cx-16} {cy+6}c6-12 16-20 26-22-4 8-2 16 4 22l-30 0z" fill="{col}"/>'
    # Star default
    return f'<polygon points="{cx},{cy-18} {cx+5},{cy-6} {cx+18},{cy-6} {cx+8},{cy+3} {cx+11},{cy+16} {cx},{cy+8} {cx-11},{cy+16} {cx-8},{cy+3} {cx-18},{cy-6} {cx-5},{cy-6}" fill="{col}"/>'


def render_achievements(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 280, "GitHub Achievements")
    c.add_css(
        """
        @keyframes hexFlip {
          0%, 80% { transform: scaleX(1); }
          90% { transform: scaleX(0.12); }
          100% { transform: scaleX(1); }
        }
        .hex-badge { transform-box: fill-box; transform-origin: center; animation: hexFlip 8s ease-in-out infinite; }
        """
    )

    c.add(c.text_el(32, 42, "GITHUB ACHIEVEMENTS", "Fragment", 400, 12, SAGE))
    c.add(c.text_el(32, 70, "Unlocked Badges & Tiers", "Bricolage", 800, 22, TEXT))

    achs = data["achievements"][:6]
    spacing = 198
    start_x = 145
    for i, a in enumerate(achs):
        cx = start_x + i * spacing
        cy = 166
        r = 54
        pts = " ".join(
            f"{cx + r * math.cos(math.pi / 6 + k * math.pi / 3):.1f},{cy + r * math.sin(math.pi / 6 + k * math.pi / 3):.1f}"
            for k in range(6)
        )
        cls = "" if STATIC_MODE else f' class="hex-badge" style="animation-delay:{i * 0.7:.1f}s"'
        c.add(
            f'<g{cls}>'
            f'<polygon points="{pts}" fill="{BG_ELEVATED}" stroke="{a["color"]}" stroke-width="2.5"/>'
            f'{_achievement_glyph(a["glyph"], cx, cy, a["color"])}'
            f'</g>'
        )
        # Tier chip (x2, x3, etc.)
        c.add(
            f'<rect x="{cx + 22}" y="{cy - 52}" width="34" height="22" rx="11" fill="{a["color"]}"/>'
            + c.text_el(cx + 39, cy - 37, a["tier"], "Fragment", 400, 11, DARK_TEXT, "middle")
        )
        c.add(c.text_el(cx, 246, a["name"], "Bricolage", 700, 14, TEXT, "middle"))

    return c.render("09-achievements.svg")


# ---------------------------------------------------------------------------
# Card 10: Competitive Programming - 4 Solid-Colour Panels (1280x290)
# ---------------------------------------------------------------------------
def render_competitive_programming(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 290, "Competitive Programming")
    c.add_def(
        '<linearGradient id="cpShine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    c.add_css(
        """
        @keyframes cpFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
        @keyframes cpSweep { 0%, 60% { transform: translateX(-320px); } 85%, 100% { transform: translateX(320px); } }
        .cp-card { animation: cpFloat 4s ease-in-out infinite; }
        .cp-shine { animation: cpSweep 5.5s ease-in-out infinite; }
        """
    )

    c.add(c.text_el(32, 42, "COMPETITIVE PROGRAMMING", "Fragment", 400, 12, BLUSH))
    c.add(c.text_el(32, 70, "Problem Solving & Platforms", "Bricolage", 800, 22, TEXT))

    pw, ph, gap = 286, 174, 24
    start_x = 32
    for i, p in enumerate(USER_CONFIG["cp_platforms"]):
        px = start_x + i * (pw + gap)
        py = 92
        c.add_def(f'<clipPath id="cpClip{i}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16"/></clipPath>')
        cls = "" if STATIC_MODE else f' class="cp-card" style="animation-delay:{i * 0.25:.2f}s"'
        c.add(f'<g{cls} clip-path="url(#cpClip{i})">')
        c.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="{p["color"]}"/>')
        # Big faded watermark logo
        c.add(f'<g opacity="0.14">{_icon_svg(p["icon"], px + 172, py + 44, 120, DARK_TEXT)}</g>')
        # Header & metric
        c.add(_icon_svg(p["icon"], px + 20, py + 20, 22, DARK_TEXT))
        c.add(c.text_el(px + 50, py + 37, p["name"], "Bricolage", 800, 17, DARK_TEXT))
        c.add(c.text_el(px + 20, py + 94, p["solved"], "Bricolage", 800, 38, DARK_TEXT))
        c.add(c.text_el(px + 20, py + 118, p["label"], "Bricolage", 700, 13.5, DARK_TEXT))
        c.add(c.text_el(px + 20, py + 136, p["sub"], "Fragment", 400, 11, "#2A241E"))
        # Progress bar
        c.add(f'<rect x="{px + 20}" y="{py + 148}" width="{pw - 40}" height="6" rx="3" fill="#000000" fill-opacity="0.18"/>')
        c.add(f'<rect x="{px + 20}" y="{py + 148}" width="{(pw - 40) * p["pct"]:.1f}" height="6" rx="3" fill="{DARK_TEXT}"/>')
        # Shine sweep
        if not STATIC_MODE:
            c.add(f'<rect class="cp-shine" x="{px}" y="{py}" width="90" height="{ph}" fill="url(#cpShine)" style="animation-delay:{i * 0.6:.1f}s"/>')
        c.add("</g>")

    return c.render("10-competitive-programming.svg")


# ---------------------------------------------------------------------------
# Card 11: 4 Pinned-Repo Style Project Cards (1280x440)
# ---------------------------------------------------------------------------
def render_projects(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 440, "Featured DevOps & Cloud Projects")
    c.add(c.text_el(32, 42, "FEATURED PROJECTS", "Fragment", 400, 12, TANGERINE))
    c.add(c.text_el(32, 70, "Cloud, Kubernetes & Terraform Architecture", "Bricolage", 800, 22, TEXT))

    cw, ch, gx, gy = 596, 158, 24, 20
    for i, proj in enumerate(USER_CONFIG["projects"]):
        col_i = i % 2
        row_i = i // 2
        px = 32 + col_i * (cw + gx)
        py = 94 + row_i * (ch + gy)

        c.add(f'<a href="{esc(proj["url"])}" target="_blank">')
        c.add(f'<rect x="{px}" y="{py}" width="{cw}" height="{ch}" rx="16" fill="{proj["color"]}"/>')
        # Repo name + Public chip
        c.add(c.text_el(px + 22, py + 36, proj["name"], "Bricolage", 800, 20, DARK_TEXT))
        pub_w = FM.measure("Public", "Fragment", 400, 11) + 18
        c.add(
            f'<rect x="{px + cw - 22 - pub_w:.1f}" y="{py + 18}" width="{pub_w:.1f}" height="22" rx="11" '
            f'fill="none" stroke="{DARK_TEXT}" stroke-opacity="0.45"/>'
            + c.text_el(px + cw - 22 - pub_w / 2, py + 33, "Public", "Fragment", 400, 11, DARK_TEXT, "middle")
        )

        # Two-line description wrapped via hmtx
        lines = FM.wrap_text(proj["desc"], cw - 44, "Bricolage", 500, 14)[:2]
        for li, ln in enumerate(lines):
            c.add(c.text_el(px + 22, py + 68 + li * 20, ln, "Bricolage", 500, 14, "#1A1815"))

        # Language pill
        lang_w = FM.measure(proj["lang"], "Fragment", 400, 11.5) + 24
        c.add(
            f'<rect x="{px + 22}" y="{py + 114}" width="{lang_w:.1f}" height="26" rx="13" fill="{DARK_TEXT}"/>'
            + c.text_el(px + 22 + lang_w / 2, py + 131, proj["lang"], "Fragment", 400, 11.5, proj["color"], "middle")
        )

        # Tech-logo chips
        tx = px + 34 + lang_w
        for tk in proj["tech"][:7]:
            if tx + 28 > px + cw - 16:
                break
            c.add(
                f'<circle cx="{tx + 13:.1f}" cy="{py + 127}" r="13" fill="{DARK_TEXT}" fill-opacity="0.14"/>'
                f'{_icon_svg(tk, tx + 5, py + 119, 16, DARK_TEXT)}'
            )
            tx += 30

        c.add("</a>")

    return c.render("11-projects.svg")


# ---------------------------------------------------------------------------
# Card 12: Seven Individual Link Buttons (170x68 each)
# ---------------------------------------------------------------------------
def render_link_buttons(data: dict[str, Any]) -> list[Path]:
    paths: list[Path] = []
    for lnk in USER_CONFIG["links"]:
        c = SVGCard(170, 68, f"Link - {lnk['label']}")
        c.add_css(
            """
            @keyframes glowLine { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }
            .glow-u { animation: glowLine 2.4s ease-in-out infinite; }
            """
        )
        c.add(f'<a href="{esc(lnk["url"])}" target="_blank">')
        c.add(_icon_svg(lnk["icon"], 18, 21, 22, lnk["color"]))
        c.add(c.text_el(48, 38, lnk["label"], "Bricolage", 700, 15.5, TEXT))
        u_cls = "" if STATIC_MODE else ' class="glow-u"'
        c.add(f'<rect{u_cls} x="16" y="54" width="138" height="3.5" rx="1.75" fill="{lnk["color"]}"/>')
        c.add("</a>")
        paths.append(c.render(f"12-{lnk['id']}.svg"))
    return paths


# ---------------------------------------------------------------------------
# Card 13: Monospace Typewriter Footer (1280x104)
# ---------------------------------------------------------------------------
def render_footer(data: dict[str, Any]) -> Path:
    c = SVGCard(1280, 104, "Footer")
    msg = "Thanks for stopping by - let's build something that scales."
    tw = FM.measure(msg, "Fragment", 400, 17)
    start_x = (1280 - tw - 16) / 2.0

    c.add_def(
        f'<clipPath id="typeClip"><rect x="{start_x:.1f}" y="24" width="{tw + 4:.1f}" height="48">'
        + ("" if STATIC_MODE else f'<animate attributeName="width" values="0;{tw + 4:.1f};{tw + 4:.1f};0" keyTimes="0;0.55;0.92;1" dur="9s" repeatCount="indefinite"/>')
        + "</rect></clipPath>"
    )
    c.add_css(
        """
        @keyframes fCur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
        .f-cur { animation: fCur 0.85s steps(1) infinite; }
        """
    )

    c.add(f'<g clip-path="url(#typeClip)">' + c.text_el(start_x, 58, msg, "Fragment", 400, 17, TEXT) + "</g>")
    if STATIC_MODE:
        c.add(f'<rect x="{start_x + tw + 6:.1f}" y="42" width="10" height="19" rx="2" fill="{TANGERINE}"/>')
    else:
        c.add(
            f'<rect class="f-cur" x="{start_x:.1f}" y="42" width="10" height="19" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" values="{start_x:.1f};{start_x + tw + 6:.1f};{start_x + tw + 6:.1f};{start_x:.1f}" '
            f'keyTimes="0;0.55;0.92;1" dur="9s" repeatCount="indefinite"/></rect>'
        )
    return c.render("13-footer.svg")


def main() -> int:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_data()
    outputs = [
        render_header(data),
        render_about(data),
        render_tech_stack(data),
        render_stats_card(data),
        render_languages_card(data),
        render_streak(data),
        render_tetris(data),
        render_activity_ribbon(data),
        render_trophy_cabinet(data),
        render_achievements(data),
        render_competitive_programming(data),
        render_projects(data),
        *render_link_buttons(data),
        render_footer(data),
    ]
    mode = "STATIC" if STATIC_MODE else "ANIMATED"
    src = "SAMPLE" if data["is_sample"] else "LIVE"
    print(f"Generated {len(outputs)} SVG cards ({mode}, {src} data) in {CARDS_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

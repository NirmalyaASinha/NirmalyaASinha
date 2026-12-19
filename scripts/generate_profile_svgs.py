#!/usr/bin/env python3
"""
NirmalyaASinha GitHub Profile SVG Generator
Generates a dark Silicon Die Observatory suite of SVGs for github.com/NirmalyaASinha.
Uses only Python 3 standard library so GitHub Actions requires zero pip installs.
"""

import datetime
import html
import json
import math
import os
import urllib.error
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "NirmalyaASinha")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
CONTRIB_3D_DIR = os.path.join(REPO_ROOT, "profile-3d-contrib")

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(CONTRIB_3D_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Color Palette — Silicon Die Observatory (Dark Obsidian + Emerald/Cyan/Violet)
# ---------------------------------------------------------------------------
BG = "#070B14"
CARD = "#0C1220"
CARD_ALT = "#101829"
BORDER = "#1E293B"
EMERALD = "#10B981"
EMERALD_LT = "#34D399"
CYAN = "#06B6D4"
CYAN_LT = "#22D3EE"
VIOLET = "#8B5CF6"
VIOLET_LT = "#A78BFA"
AMBER = "#F59E0B"
AMBER_LT = "#FBBF24"
ROSE = "#F43F5E"
TEXT = "#F8FAFC"
TEXT_SEC = "#94A3B8"
TEXT_MUTED = "#64748B"

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def fetch_json(url: str, method: str = "GET", body: dict | None = None) -> dict | list | None:
    headers = {
        "User-Agent": "NirmalyaASinha-Profile-Generator",
        "Accept": "application/vnd.github+json",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def get_live_data() -> dict:
    """Fetch live GitHub stats when GITHUB_TOKEN is available; fall back to verified baseline."""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    data = {
        "followers": 1,
        "public_repos": 26,
        "total_stars": 5,
        "contributions_year": 315,
        "merged_prs": 12,
        "languages": [
            ("Python", 31.4, "#3572A5"),
            ("Verilog", 24.8, "#10B981"),
            ("TypeScript", 18.6, "#3178C6"),
            ("C++", 12.2, "#F34B7D"),
            ("C", 7.8, "#A78BFA"),
            ("JavaScript", 5.2, "#F59E0B"),
        ],
        "recent_events": [
            ("PUSH", "NirmalyaASinha/Vplay", "OpenLane & Verilog arena updates", "Dec 2026"),
            ("PUSH", "NirmalyaASinha/esim", "3D Breadboard & FSM studio UI", "Dec 2026"),
            ("PUSH", "NirmalyaASinha/LearnVLSI", "Cloudflare D1 billing & landing v5", "Dec 2026"),
            ("CREATE", "NirmalyaASinha/NirmalyaASinha", "Silicon Die Observatory profile", "Dec 2026"),
            ("PUSH", "NirmalyaASinha/RescueVault-Secure.-Search.-Save", "Offline disaster mesh updates", "2026"),
        ],
        "pulse_30d": [
            2, 5, 1, 0, 8, 12, 6, 3, 9, 14,
            7, 4, 11, 16, 8, 5, 13, 19, 10, 6,
            9, 15, 22, 11, 7, 14, 18, 12, 9, 15,
        ],
        "synced_at": now_utc.strftime("%Y-%m-%d %H:%M UTC"),
    }

    if not GITHUB_TOKEN:
        return data

    # 1. User overview
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    if isinstance(user, dict):
        data["followers"] = int(user.get("followers", data["followers"]))
        data["public_repos"] = int(user.get("public_repos", data["public_repos"]))

    # 2. Repos + Stars + Language bytes
    repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    if isinstance(repos, list) and repos:
        stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
        data["total_stars"] = stars
        lang_counts: dict[str, int] = {}
        for r in repos:
            lang = r.get("language")
            if lang:
                lang_counts[lang] = lang_counts.get(lang, 0) + max(1, int(r.get("size", 1)))
        if lang_counts:
            palette = {
                "Python": "#3572A5",
                "Verilog": "#10B981",
                "SystemVerilog": "#34D399",
                "TypeScript": "#3178C6",
                "JavaScript": "#F59E0B",
                "C++": "#F34B7D",
                "C": "#A78BFA",
                "HTML": "#E34C26",
                "CSS": "#06B6D4",
                "Shell": "#89E051",
                "TeX": "#3D6117",
            }
            fallback_colors = [EMERALD, CYAN, VIOLET, AMBER, ROSE, "#60A5FA"]
            top = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:6]
            top_sum = sum(v for _, v in top)
            data["languages"] = [
                (
                    k,
                    round(v * 100.0 / top_sum, 1),
                    palette.get(k, fallback_colors[i % len(fallback_colors)]),
                )
                for i, (k, v) in enumerate(top)
            ]

    # 3. GraphQL contributions & 30-day pulse
    gql_query = {
        "query": """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
            pullRequests(states: MERGED) {
              totalCount
            }
          }
        }
        """,
        "variables": {"login": USERNAME},
    }
    gql = fetch_json("https://api.github.com/graphql", method="POST", body=gql_query)
    if isinstance(gql, dict) and gql.get("data", {}).get("user"):
        u = gql["data"]["user"]
        cal = u["contributionsCollection"]["contributionCalendar"]
        data["contributions_year"] = int(cal.get("totalContributions", data["contributions_year"]))
        data["merged_prs"] = int(u.get("pullRequests", {}).get("totalCount", data["merged_prs"]))
        days = []
        for w in cal.get("weeks", []):
            for d in w.get("contributionDays", []):
                days.append(int(d.get("contributionCount", 0)))
        if len(days) >= 30:
            data["pulse_30d"] = days[-30:]

    # 4. Recent public events
    events = fetch_json(f"https://api.github.com/users/{USERNAME}/events/public?per_page=15")
    if isinstance(events, list) and events:
        parsed = []
        seen = set()
        for ev in events:
            etype = ev.get("type", "")
            repo_name = ev.get("repo", {}).get("name", "")
            created = (ev.get("created_at") or "")[:10]
            if etype == "PushEvent":
                badge = "PUSH"
                commits = ev.get("payload", {}).get("commits", [])
                msg = commits[0].get("message", "Updated repository").splitlines()[0] if commits else "Pushed commits"
            elif etype == "CreateEvent":
                badge = "CREATE"
                ref_type = ev.get("payload", {}).get("ref_type", "repo")
                msg = f"Created {ref_type}"
            elif etype == "PullRequestEvent":
                badge = "PR"
                msg = ev.get("payload", {}).get("pull_request", {}).get("title", "Pull request activity")
            elif etype == "IssuesEvent":
                badge = "ISSUE"
                msg = ev.get("payload", {}).get("issue", {}).get("title", "Issue activity")
            else:
                continue
            key = (badge, repo_name, msg[:28])
            if key in seen:
                continue
            seen.add(key)
            parsed.append((badge, repo_name, msg[:44], created))
            if len(parsed) >= 5:
                break
        if parsed:
            data["recent_events"] = parsed

    return data


def write_svg(filename: str, content: str, directory: str = ASSETS_DIR) -> None:
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")


# ---------------------------------------------------------------------------
# 1. Hero Banner SVG
# ---------------------------------------------------------------------------
def build_hero_banner() -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="240" viewBox="0 0 850 240">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060A13"/>
      <stop offset="55%" stop-color="#0B1324"/>
      <stop offset="100%" stop-color="#091521"/>
    </linearGradient>
    <radialGradient id="glowEmerald" cx="18%" cy="22%" r="48%">
      <stop offset="0%" stop-color="{EMERALD}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{EMERALD}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowCyan" cx="84%" cy="55%" r="42%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="55%" cy="95%" r="36%">
      <stop offset="0%" stop-color="{VIOLET}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{VIOLET}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{EMERALD}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{VIOLET}" stop-opacity="0.85"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#1E293B" stroke-width="0.6" stroke-opacity="0.45"/>
    </pattern>
  </defs>
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    .cursor {{ animation: blink 1.1s infinite; }}
    .node-pulse {{ animation: pulse 2.8s ease-in-out infinite; }}
    .node-pulse-2 {{ animation: pulse 3.4s ease-in-out 0.8s infinite; }}
  </style>

  <rect x="1" y="1" width="848" height="238" rx="16" fill="url(#bgGrad)" stroke="url(#borderGrad)" stroke-width="1.5"/>
  <rect x="2" y="2" width="846" height="236" rx="15" fill="url(#grid)"/>
  <rect x="2" y="2" width="846" height="236" rx="15" fill="url(#glowEmerald)"/>
  <rect x="2" y="2" width="846" height="236" rx="15" fill="url(#glowCyan)"/>
  <rect x="2" y="2" width="846" height="236" rx="15" fill="url(#glowViolet)"/>

  <!-- Left Content -->
  <rect x="34" y="26" width="258" height="24" rx="12" fill="#0D1F22" stroke="{EMERALD}" stroke-opacity="0.55" stroke-width="1"/>
  <circle cx="48" cy="38" r="3.5" fill="{EMERALD_LT}" class="node-pulse"/>
  <text x="59" y="42" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{EMERALD_LT}" letter-spacing="1.2">DIE-01 · SKY130 · RTL → GDSII</text>

  <text x="34" y="96" font-family="{FONT_SANS}" font-size="35" font-weight="800" fill="#FFFFFF" letter-spacing="-0.5">Hi, I'm <tspan fill="{EMERALD_LT}">Nirmalya Sinha</tspan></text>
  <rect x="444" y="68" width="3.5" height="30" rx="1.5" fill="{CYAN_LT}" class="cursor"/>

  <text x="34" y="131" font-family="{FONT_SANS}" font-size="14.8" font-weight="600" fill="#E2E8F0">VLSI Design &amp; Hardware-AI Builder · From RTL to Silicon &amp; Cloud EDA</text>
  <text x="34" y="158" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_SEC}">// Verilog · SystemVerilog · RV32I FPGA · OpenLane · LearnVLSI</text>

  <!-- Bottom mini tags -->
  <rect x="34" y="182" width="136" height="26" rx="6" fill="#0F1B2E" stroke="{EMERALD}" stroke-opacity="0.45"/>
  <text x="102" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{EMERALD_LT}">Founder @ LearnVLSI</text>

  <rect x="180" y="182" width="142" height="26" rx="6" fill="#0F1B2E" stroke="{CYAN}" stroke-opacity="0.45"/>
  <text x="251" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{CYAN_LT}">B.Tech VLSI · RRU</text>

  <rect x="332" y="182" width="136" height="26" rx="6" fill="#0F1B2E" stroke="{VIOLET}" stroke-opacity="0.45"/>
  <text x="400" y="199" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{VIOLET_LT}">RV32I · Cyclone V</text>

  <!-- Right Side: Silicon Die Floorplan & PCB Traces -->
  <g transform="translate(565, 24)">
    <g stroke="{CYAN}" stroke-opacity="0.38" stroke-width="1.3" fill="none">
      <path d="M 35 45 L 5 45 L -15 65"/>
      <path d="M 35 75 L -5 75"/>
      <path d="M 35 110 L 8 110 L -12 130"/>
      <path d="M 35 145 L 0 145"/>
      <path d="M 225 45 L 252 45 L 268 28"/>
      <path d="M 225 95 L 260 95"/>
      <path d="M 225 145 L 248 145 L 266 164"/>
      <path d="M 85 20 L 85 0"/>
      <path d="M 130 20 L 130 -6"/>
      <path d="M 175 20 L 175 0"/>
      <path d="M 85 172 L 85 194"/>
      <path d="M 130 172 L 130 198"/>
      <path d="M 175 172 L 175 194"/>
    </g>
    <circle cx="-15" cy="65" r="3" fill="{EMERALD_LT}" class="node-pulse"/>
    <circle cx="-5" cy="75" r="2.5" fill="{CYAN_LT}"/>
    <circle cx="-12" cy="130" r="3" fill="{VIOLET_LT}" class="node-pulse-2"/>
    <circle cx="268" cy="28" r="3" fill="{CYAN_LT}" class="node-pulse"/>
    <circle cx="266" cy="164" r="3" fill="{AMBER_LT}" class="node-pulse-2"/>

    <rect x="35" y="20" width="190" height="152" rx="12" fill="#080F1E" stroke="{EMERALD}" stroke-opacity="0.65" stroke-width="1.5"/>
    <rect x="49" y="34" width="162" height="124" rx="7" fill="#0D182D" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1"/>

    <rect x="57" y="42" width="76" height="50" rx="5" fill="#0D2824" stroke="{EMERALD}" stroke-width="1.1"/>
    <text x="95" y="64" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{EMERALD_LT}">RV32I CORE</text>
    <text x="95" y="79" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="{TEXT_SEC}">5-STAGE PL</text>

    <rect x="139" y="42" width="64" height="50" rx="5" fill="#171738" stroke="{VIOLET}" stroke-width="1.1"/>
    <text x="171" y="64" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{VIOLET_LT}">SKY130</text>
    <text x="171" y="79" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="{TEXT_SEC}">GDSII FLOW</text>

    <rect x="57" y="98" width="68" height="52" rx="5" fill="#0D2234" stroke="{CYAN}" stroke-width="1.1"/>
    <text x="91" y="121" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{CYAN_LT}">OPENLANE</text>
    <text x="91" y="136" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="{TEXT_SEC}">YOSYS · STA</text>

    <rect x="131" y="98" width="72" height="52" rx="5" fill="#241B0E" stroke="{AMBER}" stroke-width="1.1"/>
    <text x="167" y="121" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{AMBER_LT}">FPGA LAB</text>
    <text x="167" y="136" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="{TEXT_SEC}">CYCLONE V</text>

    <text x="130" y="188" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" fill="{TEXT_MUTED}" letter-spacing="1.4">SILICON OBSERVATORY · V2.6</text>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Telemetry Pill Bar SVG
# ---------------------------------------------------------------------------
def build_telemetry_bar() -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="44" viewBox="0 0 850 44">
  <defs>
    <linearGradient id="pillBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0A1920"/>
      <stop offset="50%" stop-color="#0C1425"/>
      <stop offset="100%" stop-color="#131026"/>
    </linearGradient>
    <linearGradient id="pillStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{EMERALD}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{VIOLET}" stop-opacity="0.7"/>
    </linearGradient>
  </defs>
  <rect x="1" y="2" width="848" height="40" rx="20" fill="url(#pillBg)" stroke="url(#pillStroke)" stroke-width="1.2"/>
  <circle cx="24" cy="22" r="4.5" fill="{EMERALD_LT}"/>
  <text x="38" y="26" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.8">LIVE TELEMETRY</text>
  <text x="150" y="26" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_SEC}">·  RTL, FPGA &amp; CLOUD EDA SYSTEMS</text>
  <text x="826" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{CYAN_LT}" letter-spacing="0.6">SASET · RRU · GANDHINAGAR · 23.21°N 72.64°E</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. 4-Card Live Stats Row SVG
# ---------------------------------------------------------------------------
def build_stats_row(data: dict) -> str:
    cards = [
        (str(data["contributions_year"]), "2026 CONTRIBUTIONS", "Active GitHub Pulse", EMERALD, EMERALD_LT),
        (str(data["public_repos"]), "REPOSITORIES", "Hardware · EDA · Web", CYAN, CYAN_LT),
        (str(data["total_stars"]), "TOTAL STARS", "Community Backed", AMBER, AMBER_LT),
        (str(data["followers"]), "FOLLOWERS", "Open-Source Network", VIOLET, VIOLET_LT),
    ]
    w = 202
    gap = 14
    items = []
    for i, (val, label, sub, color, light) in enumerate(cards):
        x = i * (w + gap)
        items.append(f"""
  <g transform="translate({x}, 0)">
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="104.5" rx="12" fill="{CARD}" stroke="{color}" stroke-opacity="0.48" stroke-width="1.2"/>
    <rect x="16" y="1" width="54" height="2.5" rx="1.25" fill="{light}"/>
    <text x="18" y="45" font-family="{FONT_SANS}" font-size="30" font-weight="800" fill="{TEXT}">{esc(val)}</text>
    <text x="18" y="68" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{light}" letter-spacing="0.7">{esc(label)}</text>
    <text x="18" y="88" font-family="{FONT_SANS}" font-size="11" fill="{TEXT_MUTED}">{esc(sub)}</text>
  </g>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="106" viewBox="0 0 850 106">
  {"".join(items)}
</svg>
"""


# ---------------------------------------------------------------------------
# 4. 5-Card Achievements / Rank Row SVG
# ---------------------------------------------------------------------------
def build_achievements_row() -> str:
    badges = [
        ("S+ · SILICON", "VLSI & RTL Architect", "Verilog · Sky130", EMERALD, EMERALD_LT),
        ("S · CLOUD EDA", "LearnVLSI Founder", "Vplay · eSim Studio", CYAN, CYAN_LT),
        ("A+ · RV32I", "FPGA Softcore", "e-Yantra · Quartus", VIOLET, VIOLET_LT),
        ("A+ · EMBEDDED", "Edge & Control", "C/C++ · STM32 · RPi", AMBER, AMBER_LT),
        ("A · GITHUB", "Pull Shark · YOLO", "Quickdraw · Pro", ROSE, "#FDA4AF"),
    ]
    w = 160
    gap = 12.5
    items = []
    for i, (rank, title, sub, color, light) in enumerate(badges):
        x = i * (w + gap)
        items.append(f"""
  <g transform="translate({x:.1f}, 0)">
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="96.5" rx="11" fill="{CARD}" stroke="{color}" stroke-opacity="0.45" stroke-width="1.15"/>
    <rect x="12" y="14" width="96" height="20" rx="10" fill="{color}" fill-opacity="0.14" stroke="{color}" stroke-opacity="0.5"/>
    <text x="60" y="27.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{light}">{esc(rank)}</text>
    <text x="13" y="57" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <text x="13" y="77" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_SEC}">{esc(sub)}</text>
  </g>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="98" viewBox="0 0 850 98">
  {"".join(items)}
</svg>
"""


# ---------------------------------------------------------------------------
# Section Header Divider SVGs
# ---------------------------------------------------------------------------
def build_section_header(num: str, title: str, accent: str) -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="36" viewBox="0 0 850 36">
  <defs>
    <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.85"/>
      <stop offset="60%" stop-color="{BORDER}" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="{BORDER}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="5" width="32" height="24" rx="6" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.65"/>
  <text x="16" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{accent}">{esc(num)}</text>
  <text x="44" y="22" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{TEXT}" letter-spacing="0.6">{esc(title)}</text>
  <line x1="340" y1="17" x2="850" y2="17" stroke="url(#lineGrad)" stroke-width="1.3"/>
</svg>
"""


# ---------------------------------------------------------------------------
# 5. Section 01: Tech Stack Wall + 3-Column Focus Matrix
# ---------------------------------------------------------------------------
def build_stack_matrix() -> str:
    skills = [
        ("Verilog", "RTL", EMERALD),
        ("SystemVerilog", "SV", EMERALD_LT),
        ("RISC-V", "RV32I", CYAN),
        ("OpenLane", "GDSII", EMERALD),
        ("Yosys", "SYNTH", CYAN_LT),
        ("OpenROAD", "P&amp;R", VIOLET),
        ("Quartus", "FPGA", AMBER),
        ("Vivado", "XIL", ROSE),
        ("C / C++", "MCU", CYAN),
        ("Python", "PY3", AMBER_LT),
        ("TypeScript", "TS", "#38BDF8"),
        ("Next.js", "WEB", "#E2E8F0"),
        ("FastAPI", "API", EMERALD),
        ("Cloudflare", "EDGE", AMBER),
        ("Linux", "UBU", AMBER_LT),
        ("Podman", "OCI", VIOLET_LT),
        ("Docker", "DEV", "#38BDF8"),
        ("Git", "VCS", ROSE),
        ("LaTeX", "TEX", EMERALD_LT),
        ("SolidWorks", "CAD", ROSE),
    ]
    tiles = []
    tile_w, tile_h, gap_x, gap_y = 78, 46, 7.7, 9
    for idx, (name, tag, color) in enumerate(skills):
        col = idx % 10
        row = idx // 10
        x = col * (tile_w + gap_x)
        y = row * (tile_h + gap_y)
        tiles.append(f"""
    <g transform="translate({x:.1f}, {y:.1f})">
      <rect x="0.5" y="0.5" width="{tile_w - 1}" height="{tile_h - 1}" rx="8" fill="{CARD}" stroke="{BORDER}" stroke-width="1"/>
      <rect x="10" y="7" width="32" height="13" rx="4" fill="{color}" fill-opacity="0.16"/>
      <text x="26" y="16.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{color}">{tag}</text>
      <text x="10" y="36" font-family="{FONT_SANS}" font-size="10.2" font-weight="600" fill="{TEXT}">{name}</text>
    </g>""")

    cols = [
        (
            "01 · RTL & SILICON",
            EMERALD,
            EMERALD_LT,
            [
                "Verilog & SystemVerilog RTL Design",
                "RV32I 5-Stage Pipelined Processor",
                "OpenLane · Yosys · OpenROAD · Sky130",
                "Quartus · Vivado · DE10-Standard FPGA",
            ],
        ),
        (
            "02 · EMBEDDED & EDGE",
            CYAN,
            CYAN_LT,
            [
                "Bare-Metal C / C++ · STM32 · ESP32",
                "UART · SPI · PWM · 8051 Control",
                "Lightweight Hardware Crypto (ASCON)",
                "Raspberry Pi · TFLite Edge Inference",
            ],
        ),
        (
            "03 · CLOUD EDA & FULL-STACK",
            VIOLET,
            VIOLET_LT,
            [
                "Python · FastAPI · Rootless Podman",
                "TypeScript · Next.js · Three.js",
                "Cloudflare Workers · D1 · Caddy · PM2",
                "GitHub Actions CI/CD · LaTeX / Typst",
            ],
        ),
    ]
    cw, cgap = 274, 14
    col_svgs = []
    for i, (heading, color, light, bullets) in enumerate(cols):
        cx = i * (cw + cgap)
        lines = []
        for bi, b in enumerate(bullets):
            by = 48 + bi * 21
            lines.append(
                f'<circle cx="16" cy="{by - 3.5}" r="2.2" fill="{light}"/>'
                f'<text x="26" y="{by}" font-family="{FONT_SANS}" font-size="11" fill="{TEXT_SEC}">{esc(b)}</text>'
            )
        col_svgs.append(f"""
    <g transform="translate({cx}, 116)">
      <rect x="0.75" y="0.75" width="{cw - 1.5}" height="128.5" rx="12" fill="{CARD}" stroke="{color}" stroke-opacity="0.45" stroke-width="1.15"/>
      <text x="15" y="25" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{light}" letter-spacing="0.6">{esc(heading)}</text>
      <line x1="15" y1="33" x2="{cw - 15}" y2="33" stroke="{BORDER}" stroke-width="1"/>
      {"".join(lines)}
    </g>""")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="294" viewBox="0 0 850 294">
  {"".join(tiles)}
  {"".join(col_svgs)}
  <rect x="0.75" y="258" width="848.5" height="34" rx="10" fill="{CARD_ALT}" stroke="{BORDER}" stroke-width="1"/>
  <text x="16" y="279" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{EMERALD_LT}">DAILY DRIVER</text>
  <text x="122" y="279" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_SEC}">Ubuntu Linux / WSL2  ·  VS Code  ·  Yosys &amp; OpenLane  ·  Quartus  ·  Next.js  ·  FastAPI  ·  Podman</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 6. Section 02: Terminal (neofetch) & Active Engineering Log
# ---------------------------------------------------------------------------
def build_terminal_lab() -> str:
    tracks = [
        ("LIVE", "LearnVLSI & Vplay", "Cloud OpenLane RTL-to-GDSII & 90-day Verilog arena", EMERALD_LT),
        ("UI", "eSim Studio", "3D Breadboard (MB-102 + 74LS), K-Map & FSM to SV", VIOLET_LT),
        ("FPGA", "e-Yantra Logic Quest", "RV32I Pipelined CPU + PRESENT-80 & BFS (76.88/100)", CYAN_LT),
        ("SAAS", "Apply. Platform", "Verified STEM discovery & client-side Typst WASM CV", AMBER_LT),
        ("HW", "DE10-Standard Port", "Cyclone V SX RV32I softcore + ARM HPS edge inference", ROSE),
    ]
    rows = []
    for i, (tag, title, desc, color) in enumerate(tracks):
        y = 58 + i * 41
        rows.append(f"""
    <g transform="translate(16, {y})">
      <rect x="0" y="0" width="42" height="19" rx="5" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-opacity="0.5"/>
      <text x="21" y="13" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{color}">{esc(tag)}</text>
      <text x="52" y="13" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="{TEXT}">{esc(title)}</text>
      <text x="52" y="29" font-family="{FONT_SANS}" font-size="10.3" fill="{TEXT_SEC}">{esc(desc)}</text>
    </g>""")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="274" viewBox="0 0 850 274">
  <rect x="0.75" y="0.75" width="438.5" height="272.5" rx="12" fill="{CARD}" stroke="{EMERALD}" stroke-opacity="0.45" stroke-width="1.2"/>
  <rect x="1.5" y="1.5" width="437" height="32" rx="11" fill="#0F172A"/>
  <circle cx="18" cy="17.5" r="5" fill="#EF4444"/>
  <circle cx="35" cy="17.5" r="5" fill="#F59E0B"/>
  <circle cx="52" cy="17.5" r="5" fill="#10B981"/>
  <text x="220" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_SEC}">nirmalya@silicon: ~ (zsh)</text>

  <text x="18" y="54" font-family="{FONT_MONO}" font-size="11" fill="{EMERALD_LT}">$ neofetch --vlsi</text>

  <g font-family="{FONT_MONO}" font-size="9.8" fill="{CYAN_LT}">
    <text x="18" y="78">   ┌──┬──┬──┐</text>
    <text x="18" y="92"> ──┤  │  │  ├──</text>
    <text x="18" y="106"> ──┤  SKY   ├──</text>
    <text x="18" y="120"> ──┤  130   ├──</text>
    <text x="18" y="134"> ──┤ RV32I  ├──</text>
    <text x="18" y="148"> ──┤  │  │  ├──</text>
    <text x="18" y="162">   └──┴──┴──┘</text>
  </g>

  <g font-family="{FONT_MONO}" font-size="10.3">
    <text x="148" y="78"><tspan fill="{EMERALD_LT}" font-weight="700">nirmalya</tspan><tspan fill="{TEXT_SEC}">@</tspan><tspan fill="{CYAN_LT}" font-weight="700">learnvlsi.in</tspan></text>
    <text x="148" y="93" fill="{TEXT_MUTED}">─────────────────────────────</text>
    <text x="148" y="110"><tspan fill="{EMERALD_LT}" font-weight="700">Degree:</tspan>  <tspan fill="{TEXT}">B.Tech VLSI (SASET, RRU)</tspan></text>
    <text x="148" y="128"><tspan fill="{EMERALD_LT}" font-weight="700">OS:</tspan>      <tspan fill="{TEXT}">Ubuntu Linux / WSL2</tspan></text>
    <text x="148" y="146"><tspan fill="{EMERALD_LT}" font-weight="700">EDA:</tspan>     <tspan fill="{TEXT}">Yosys · OpenLane · Quartus</tspan></text>
    <text x="148" y="164"><tspan fill="{EMERALD_LT}" font-weight="700">RTL:</tspan>     <tspan fill="{TEXT}">Verilog · SystemVerilog</tspan></text>
    <text x="148" y="182"><tspan fill="{EMERALD_LT}" font-weight="700">Stack:</tspan>   <tspan fill="{TEXT}">Python · C++ · Next.js</tspan></text>
    <text x="148" y="200"><tspan fill="{EMERALD_LT}" font-weight="700">Site:</tspan>    <tspan fill="{CYAN_LT}">nirmalya.082005.xyz</tspan></text>
  </g>

  <rect x="18" y="226" width="22" height="12" rx="3" fill="{EMERALD}"/>
  <rect x="46" y="226" width="22" height="12" rx="3" fill="{CYAN}"/>
  <rect x="74" y="226" width="22" height="12" rx="3" fill="{VIOLET}"/>
  <rect x="102" y="226" width="22" height="12" rx="3" fill="{AMBER}"/>
  <rect x="130" y="226" width="22" height="12" rx="3" fill="{ROSE}"/>
  <text x="18" y="256" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_MUTED}">STATUS: BUILDING OPEN-SOURCE SILICON TOOLING</text>

  <g transform="translate(454, 0)">
    <rect x="0.75" y="0.75" width="395.5" height="272.5" rx="12" fill="{CARD}" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.2"/>
    <text x="16" y="28" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{CYAN_LT}" letter-spacing="0.6">ACTIVE BUILDS &amp; LAB LOG · 2026</text>
    <line x1="16" y1="40" x2="379" y2="40" stroke="{BORDER}" stroke-width="1"/>
    {"".join(rows)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 7. Section 03: Selected Works (2x2 Featured Cards)
# ---------------------------------------------------------------------------
def build_selected_works() -> str:
    works = [
        (
            "LearnVLSI / Vplay",
            "FLAGSHIP · CLOUD EDA",
            "Browser-based 90-day Verilog arena & 7-track OpenLane + Sky130 RTL-to-GDSII pipeline with layout viewer.",
            ["Verilog", "OpenLane", "Next.js", "FastAPI"],
            "learnvlsi.in ↗",
            EMERALD,
            EMERALD_LT,
        ),
        (
            "eSim Studio",
            "INTERACTIVE DIGITAL LAB",
            "Live Three.js 3D breadboard (MB-102 + 74LS ICs), 2D logic sandbox, K-Map arena & FSM-to-SystemVerilog.",
            ["Three.js", "DigitalJS", "SystemVerilog", "Next.js"],
            "esim.learnvlsi.in ↗",
            VIOLET,
            VIOLET_LT,
        ),
        (
            "RV32I Pipelined CPU",
            "E-YANTRA LOGIC QUEST · 76.88/100",
            "5-stage pipelined RISC-V CPU with hazard unit, UART TX, PRESENT-80 cipher & bit-packed BFS (~62B RAM).",
            ["Verilog", "RISC-V", "C", "Quartus FPGA"],
            "DE10-Standard Port",
            CYAN,
            CYAN_LT,
        ),
        (
            "Apply.",
            "STEM DISCOVERY SAAS",
            "Verified STEM internship & job discovery engine with 6-hourly ATS ingestion & client-side Typst WASM CV.",
            ["Cloudflare D1", "Workers", "Typst WASM", "Actions"],
            "apply.082005.xyz ↗",
            AMBER,
            AMBER_LT,
        ),
    ]
    cw, ch, gx, gy = 418, 158, 14, 14
    cards = []
    for idx, (title, badge, desc, tags, footer, color, light) in enumerate(works):
        col = idx % 2
        row = idx // 2
        x = col * (cw + gx)
        y = row * (ch + gy)

        words = desc.split()
        line1, line2 = [], []
        for w in words:
            if len(" ".join(line1 + [w])) <= 53:
                line1.append(w)
            else:
                line2.append(w)

        tag_svgs = []
        tx = 18
        for t in tags:
            tw = max(48, len(t) * 6.8 + 16)
            tag_svgs.append(
                f'<rect x="{tx:.1f}" y="102" width="{tw:.1f}" height="21" rx="5" fill="{CARD_ALT}" stroke="{BORDER}"/>'
                f'<text x="{tx + tw/2:.1f}" y="116" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_SEC}">{esc(t)}</text>'
            )
            tx += tw + 7

        cards.append(f"""
  <g transform="translate({x}, {y})">
    <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{ch - 1.5}" rx="13" fill="{CARD}" stroke="{color}" stroke-opacity="0.48" stroke-width="1.2"/>
    <path d="M {cw - 62} 14 L {cw - 32} 14 L {cw - 18} 28 L {cw - 18} 54" fill="none" stroke="{color}" stroke-opacity="0.3" stroke-width="1.2"/>
    <circle cx="{cw - 62}" cy="14" r="2.5" fill="{light}" fill-opacity="0.7"/>
    <circle cx="{cw - 18}" cy="54" r="2.5" fill="{light}" fill-opacity="0.7"/>

    <text x="18" y="25" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{light}" letter-spacing="0.7">{esc(badge)}</text>
    <text x="18" y="50" font-family="{FONT_SANS}" font-size="18" font-weight="800" fill="{TEXT}">{esc(title)}</text>
    <text x="18" y="72" font-family="{FONT_SANS}" font-size="11.1" fill="{TEXT_SEC}">{esc(" ".join(line1))}</text>
    <text x="18" y="88" font-family="{FONT_SANS}" font-size="11.1" fill="{TEXT_SEC}">{esc(" ".join(line2))}</text>
    {"".join(tag_svgs)}
    <text x="{cw - 18}" y="144" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{light}">{esc(footer)}</text>
  </g>""")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="330" viewBox="0 0 850 330">
  {"".join(cards)}
</svg>
"""


# ---------------------------------------------------------------------------
# 8. More Shipped Projects (3x2 Compact Grid)
# ---------------------------------------------------------------------------
def build_more_projects() -> str:
    projs = [
        ("RescueVault", "C++ · Embedded", "Offline disaster communication & mesh relay", EMERALD_LT),
        ("ASCON Cipher", "Verilog · RTL", "Hardware-accelerated lightweight AEAD core", CYAN_LT),
        ("DROMAT Drone", "Python · Edge AI", "Autonomous AI disaster response drone", VIOLET_LT),
        ("Inverted Pendulum", "Control · MCU", "Real-time closed-loop stabilization system", AMBER_LT),
        ("8051-Based EVM", "8051 · C / ASM", "Microcontroller electronic voting machine", ROSE),
        ("SolidWorks CAD", "SolidWorks · CAD", "Mechanical & enclosure design assemblies", "#38BDF8"),
    ]
    cw, ch, gx, gy = 274, 72, 14, 12
    items = []
    for idx, (name, stack, desc, color) in enumerate(projs):
        col = idx % 3
        row = idx // 3
        x = col * (cw + gx)
        y = 32 + row * (ch + gy)
        items.append(f"""
  <g transform="translate({x}, {y})">
    <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{ch - 1.5}" rx="10" fill="{CARD}" stroke="{BORDER}" stroke-width="1.1"/>
    <rect x="0.75" y="14" width="3" height="44" rx="1.5" fill="{color}"/>
    <text x="14" y="26" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{TEXT}">{esc(name)}</text>
    <text x="{cw - 12}" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" fill="{color}">{esc(stack)}</text>
    <text x="14" y="49" font-family="{FONT_SANS}" font-size="10.6" fill="{TEXT_SEC}">{esc(desc)}</text>
  </g>""")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="190" viewBox="0 0 850 190">
  <text x="2" y="18" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{TEXT_MUTED}" letter-spacing="1.1">MORE SHIPPED PROJECTS · SILICON INDEX</text>
  {"".join(items)}
</svg>
"""


# ---------------------------------------------------------------------------
# 9. Section 04: Live Telemetry 2x2 Grid
# ---------------------------------------------------------------------------
def build_live_telemetry(data: dict) -> str:
    score = min(98, 65 + int(data["contributions_year"] / 15) + int(data["public_repos"] / 2))
    grade = "S" if score >= 95 else ("A+" if score >= 82 else "A")
    radius = 40
    circ = 2 * math.pi * radius
    dash = circ * (score / 100.0)

    bar_x, bar_w = 18, 382
    segs = []
    cur_x = bar_x
    for lang, pct, color in data["languages"]:
        sw = max(4.0, bar_w * (pct / 100.0))
        if cur_x + sw > bar_x + bar_w:
            sw = (bar_x + bar_w) - cur_x
        segs.append(f'<rect x="{cur_x:.1f}" y="52" width="{sw:.1f}" height="12" rx="2" fill="{color}"/>')
        cur_x += sw + 1.5

    legend = []
    for i, (lang, pct, color) in enumerate(data["languages"]):
        col = i % 2
        row = i // 2
        lx = 18 + col * 195
        ly = 90 + row * 24
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{TEXT}">{esc(lang)}</text>'
            f'<text x="{lx + 175}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{TEXT_SEC}">{pct:.1f}%</text>'
        )

    ev_colors = {"PUSH": EMERALD_LT, "CREATE": CYAN_LT, "PR": VIOLET_LT, "ISSUE": AMBER_LT}
    ev_rows = []
    for i, (badge, repo, msg, dt) in enumerate(data["recent_events"][:5]):
        ey = 50 + i * 25
        ec = ev_colors.get(badge, CYAN_LT)
        short_repo = repo.split("/")[-1][:20]
        ev_rows.append(
            f'<rect x="16" y="{ey - 11}" width="44" height="16" rx="4" fill="{ec}" fill-opacity="0.15"/>'
            f'<text x="38" y="{ey}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{ec}">{esc(badge)}</text>'
            f'<text x="68" y="{ey}" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{TEXT}">{esc(short_repo)}</text>'
            f'<text x="402" y="{ey}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" fill="{TEXT_MUTED}">{esc(dt)}</text>'
        )

    now_items = [
        ("01", "Synthesizing RV32I softcore on Cyclone V DE10-Standard FPGA"),
        ("02", "Scaling LearnVLSI & Vplay cloud OpenLane RTL-to-GDSII labs"),
        ("03", "Building fast thin-client EDA UIs backed by native Linux compute"),
        ("04", "Shipping verified STEM tools & open-source silicon education"),
    ]
    now_rows = []
    for i, (num, txt) in enumerate(now_items):
        ny = 52 + i * 29
        now_rows.append(
            f'<text x="18" y="{ny}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{VIOLET_LT}">{num}</text>'
            f'<text x="42" y="{ny}" font-family="{FONT_SANS}" font-size="11" fill="{TEXT_SEC}">{esc(txt)}</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="356" viewBox="0 0 850 356">
  <rect x="0.75" y="0.75" width="417.5" height="169.5" rx="12" fill="{CARD}" stroke="{EMERALD}" stroke-opacity="0.45" stroke-width="1.2"/>
  <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.6">GITHUB LIVE TELEMETRY</text>
  <text x="400" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="9" fill="{TEXT_MUTED}">SYNCED {esc(data["synced_at"])}</text>
  <line x1="18" y1="38" x2="400" y2="38" stroke="{BORDER}" stroke-width="1"/>

  <g font-family="{FONT_SANS}" font-size="12">
    <text x="18" y="68" fill="{TEXT_SEC}">2026 Contributions</text>
    <text x="235" y="68" text-anchor="end" font-family="{FONT_MONO}" font-weight="700" fill="{TEXT}">{data["contributions_year"]}</text>
    <text x="18" y="94" fill="{TEXT_SEC}">Public Repositories</text>
    <text x="235" y="94" text-anchor="end" font-family="{FONT_MONO}" font-weight="700" fill="{TEXT}">{data["public_repos"]}</text>
    <text x="18" y="120" fill="{TEXT_SEC}">Total Stars Earned</text>
    <text x="235" y="120" text-anchor="end" font-family="{FONT_MONO}" font-weight="700" fill="{TEXT}">{data["total_stars"]}</text>
    <text x="18" y="146" fill="{TEXT_SEC}">Followers</text>
    <text x="235" y="146" text-anchor="end" font-family="{FONT_MONO}" font-weight="700" fill="{TEXT}">{data["followers"]}</text>
  </g>

  <g transform="translate(332, 104)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="#1E293B" stroke-width="8"/>
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{EMERALD_LT}" stroke-width="8" stroke-linecap="round"
            stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90)"/>
    <text x="0" y="5" text-anchor="middle" font-family="{FONT_SANS}" font-size="22" font-weight="800" fill="{TEXT}">{grade}</text>
    <text x="0" y="20" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" fill="{EMERALD_LT}">LIVE · DIE</text>
  </g>

  <g transform="translate(432, 0)">
    <rect x="0.75" y="0.75" width="417.5" height="169.5" rx="12" fill="{CARD}" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.2"/>
    <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{CYAN_LT}" letter-spacing="0.6">MOST USED LANGUAGES</text>
    <line x1="18" y1="38" x2="400" y2="38" stroke="{BORDER}" stroke-width="1"/>
    {"".join(segs)}
    {"".join(legend)}
  </g>

  <g transform="translate(0, 184)">
    <rect x="0.75" y="0.75" width="417.5" height="170.5" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.6">RECENT ACTIVITY</text>
    <text x="400" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="9" fill="{TEXT_MUTED}">AUTO-SYNCED EVERY 6H</text>
    <line x1="18" y1="36" x2="400" y2="36" stroke="{BORDER}" stroke-width="1"/>
    {"".join(ev_rows)}
  </g>

  <g transform="translate(432, 184)">
    <rect x="0.75" y="0.75" width="417.5" height="170.5" rx="12" fill="{CARD}" stroke="{VIOLET}" stroke-opacity="0.45" stroke-width="1.2"/>
    <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{VIOLET_LT}" letter-spacing="0.6">NOW &amp; ENGINEERING PHILOSOPHY</text>
    <line x1="18" y1="36" x2="400" y2="36" stroke="{BORDER}" stroke-width="1"/>
    {"".join(now_rows)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 10. Contribution Pulse (30-Day Glowing Area Graph)
# ---------------------------------------------------------------------------
def build_contribution_pulse(data: dict) -> str:
    vals = data["pulse_30d"][-30:]
    max_v = max(max(vals), 5)
    total_30 = sum(vals)
    peak_v = max(vals)
    x0, y0, pw, ph = 38, 152, 784, 96
    pts = []
    for i, v in enumerate(vals):
        px = x0 + (i / max(1, len(vals) - 1)) * pw
        py = y0 - (v / max_v) * ph
        pts.append((px, py))

    line_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area_d = line_d + f" L {pts[-1][0]:.1f} {y0} L {pts[0][0]:.1f} {y0} Z"
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.6 if vals[i] == peak_v else 2.2}" fill="{CYAN_LT if vals[i] == peak_v else EMERALD_LT}"/>'
        for i, (x, y) in enumerate(pts)
    )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="186" viewBox="0 0 850 186">
  <defs>
    <linearGradient id="pulseFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{EMERALD}" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="pulseStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{EMERALD_LT}"/>
      <stop offset="50%" stop-color="{CYAN_LT}"/>
      <stop offset="100%" stop-color="{VIOLET_LT}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="848.5" height="184.5" rx="12" fill="{CARD}" stroke="{EMERALD}" stroke-opacity="0.4" stroke-width="1.2"/>
  <text x="20" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.7">CONTRIBUTION PULSE · LAST 30 DAYS</text>
  <text x="830" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{TEXT_SEC}">30D TOTAL: <tspan fill="{TEXT}" font-weight="700">{total_30}</tspan>  ·  PEAK: <tspan fill="{CYAN_LT}" font-weight="700">{peak_v}/DAY</tspan></text>

  <line x1="38" y1="56" x2="822" y2="56" stroke="{BORDER}" stroke-dasharray="3 4"/>
  <line x1="38" y1="104" x2="822" y2="104" stroke="{BORDER}" stroke-dasharray="3 4"/>
  <line x1="38" y1="152" x2="822" y2="152" stroke="{BORDER}"/>

  <path d="{area_d}" fill="url(#pulseFill)"/>
  <path d="{line_d}" fill="none" stroke="url(#pulseStroke)" stroke-width="2.4" stroke-linejoin="round"/>
  {dots}

  <text x="38" y="172" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_MUTED}">30 DAYS AGO</text>
  <text x="430" y="172" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_MUTED}">15 DAYS AGO</text>
  <text x="822" y="172" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{EMERALD_LT}">TODAY</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 11. Section 05: Silicon Capability Radar & Engineering Milestones
# ---------------------------------------------------------------------------
def build_radar_milestones() -> str:
    axes = [
        ("RTL · VERILOG", 0.94),
        ("FPGA · RISC-V", 0.88),
        ("OPEN EDA", 0.92),
        ("CLOUD FULL-STACK", 0.86),
        ("EMBEDDED", 0.84),
        ("EDGE AI", 0.80),
    ]
    cx, cy, max_r = 186, 162, 76

    rings = []
    for frac in (0.33, 0.66, 1.0):
        r = max_r * frac
        pts = []
        for i in range(6):
            ang = math.radians(-90 + i * 60)
            pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
        rings.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{BORDER}" stroke-width="1"/>')

    spokes = []
    labels = []
    poly_pts = []
    dots = []
    for i, (label, val) in enumerate(axes):
        ang = math.radians(-90 + i * 60)
        ex = cx + max_r * math.cos(ang)
        ey = cy + max_r * math.sin(ang)
        spokes.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{BORDER}" stroke-width="1"/>')

        vx = cx + max_r * val * math.cos(ang)
        vy = cy + max_r * val * math.sin(ang)
        poly_pts.append(f"{vx:.1f},{vy:.1f}")
        dots.append(f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="3.8" fill="{CYAN_LT}" stroke="{BG}" stroke-width="1.2"/>')

        lx = cx + (max_r + 17) * math.cos(ang)
        ly = cy + (max_r + 16) * math.sin(ang)
        anchor = "middle"
        if math.cos(ang) > 0.2:
            anchor = "start"
            lx -= 3
        elif math.cos(ang) < -0.2:
            anchor = "end"
            lx += 3
        labels.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="{anchor}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{TEXT_SEC}">{esc(label)}</text>'
        )

    milestones = [
        ("2024", "Started B.Tech Electronics (VLSI Design & Tech)", "SASET, Rashtriya Raksha University, Gandhinagar", EMERALD_LT),
        ("2025", "Shipped RescueVault, DROMAT & ASCON Cipher", "Offline mesh comms, autonomous drone & RTL crypto", CYAN_LT),
        ("2026 Q2", "Launched LearnVLSI, Vplay & eSim Studio", "Cloud OpenLane RTL-to-GDSII & 3D breadboard lab", VIOLET_LT),
        ("2026 Q3", "Built RV32I Pipelined CPU (e-Yantra)", "5-stage RISC-V + PRESENT-80 & BFS (76.88/100)", AMBER_LT),
        ("2026 Q4", "Registered LearnVLSI MSME & Launched Apply.", "Udyam solo proprietorship · DE10-Standard FPGA", ROSE),
    ]
    m_rows = []
    for i, (yr, title, sub, color) in enumerate(milestones):
        my = 62 + i * 44
        m_rows.append(f"""
    <circle cx="24" cy="{my}" r="5" fill="{color}" stroke="{CARD}" stroke-width="2"/>
    <text x="40" y="{my - 1}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{color}">{esc(yr)}</text>
    <text x="98" y="{my - 1}" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <text x="98" y="{my + 15}" font-family="{FONT_SANS}" font-size="10.3" fill="{TEXT_SEC}">{esc(sub)}</text>""")

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="292" viewBox="0 0 850 292">
  <rect x="0.75" y="0.75" width="372.5" height="290.5" rx="12" fill="{CARD}" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.2"/>
  <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{CYAN_LT}" letter-spacing="0.6">SILICON CAPABILITY RADAR</text>
  <line x1="18" y1="38" x2="355" y2="38" stroke="{BORDER}" stroke-width="1"/>
  {"".join(rings)}
  {"".join(spokes)}
  <polygon points="{" ".join(poly_pts)}" fill="{EMERALD}" fill-opacity="0.22" stroke="{EMERALD_LT}" stroke-width="2"/>
  {"".join(dots)}
  {"".join(labels)}

  <g transform="translate(388, 0)">
    <rect x="0.75" y="0.75" width="461.5" height="290.5" rx="12" fill="{CARD}" stroke="{EMERALD}" stroke-opacity="0.45" stroke-width="1.2"/>
    <text x="18" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.6">ENGINEERING MILESTONES</text>
    <line x1="18" y1="38" x2="443" y2="38" stroke="{BORDER}" stroke-width="1"/>
    <line x1="24" y1="62" x2="24" y2="240" stroke="{BORDER}" stroke-width="2"/>
    {"".join(m_rows)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 12. Footer Observatory Banner SVG
# ---------------------------------------------------------------------------
def build_footer_banner() -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="110" viewBox="0 0 850 110">
  <defs>
    <linearGradient id="fBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#07121A"/>
      <stop offset="50%" stop-color="#0B1325"/>
      <stop offset="100%" stop-color="#110E22"/>
    </linearGradient>
    <linearGradient id="fBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{EMERALD}" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{VIOLET}" stop-opacity="0.75"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="848" height="108" rx="14" fill="url(#fBg)" stroke="url(#fBorder)" stroke-width="1.3"/>
  <path d="M 2 76 Q 212 42 425 76 T 848 76 L 848 108 L 2 108 Z" fill="{EMERALD}" fill-opacity="0.06"/>
  <path d="M 2 88 Q 212 58 425 88 T 848 88 L 848 108 L 2 108 Z" fill="{CYAN}" fill-opacity="0.07"/>

  <path d="M 30 55 L 70 55 L 88 37 L 128 37" fill="none" stroke="{EMERALD}" stroke-opacity="0.45" stroke-width="1.4"/>
  <circle cx="30" cy="55" r="3" fill="{EMERALD_LT}"/>
  <circle cx="128" cy="37" r="3" fill="{CYAN_LT}"/>

  <path d="M 820 55 L 780 55 L 762 37 L 722 37" fill="none" stroke="{VIOLET}" stroke-opacity="0.45" stroke-width="1.4"/>
  <circle cx="820" cy="55" r="3" fill="{VIOLET_LT}"/>
  <circle cx="722" cy="37" r="3" fill="{CYAN_LT}"/>

  <text x="425" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{EMERALD_LT}" letter-spacing="2">DIE-01 · SKY130 · SILICON OBSERVATORY</text>
  <text x="425" y="68" text-anchor="middle" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="{TEXT}">Design the silicon, build the cloud EDA.</text>
  <text x="425" y="90" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_MUTED}">nirmalya.082005.xyz  ·  learnvlsi.in  ·  apply.082005.xyz  ·  nirmalyasinha@learnvlsi.in</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 13. Pre-rendered Fallback SVGs for 3D Contrib & Snake (Replaced by Actions)
# ---------------------------------------------------------------------------
def build_fallback_3d_contrib() -> str:
    bars = []
    cols = 28
    rows = 7
    ox, oy = 315, 48
    dx, dy = 11, 5.5
    for c in range(cols):
        for r in range(rows):
            h = 4 + ((c * 7 + r * 13) % 19) * (2 if (c + r) % 4 == 0 else 1)
            px = ox + (c - r) * dx
            py = oy + (c + r) * dy
            top_c = EMERALD_LT if h > 22 else (CYAN_LT if h > 13 else "#1E293B")
            left_c = EMERALD if h > 22 else (CYAN if h > 13 else "#162032")
            right_c = "#047857" if h > 22 else ("#0E7490" if h > 13 else "#0F172A")
            bars.append(f"""
    <polygon points="{px},{py - h} {px + 9},{py - h + 4.5} {px},{py - h + 9} {px - 9},{py - h + 4.5}" fill="{top_c}" fill-opacity="0.9"/>
    <polygon points="{px - 9},{py - h + 4.5} {px},{py - h + 9} {px},{py + 9} {px - 9},{py + 4.5}" fill="{left_c}" fill-opacity="0.85"/>
    <polygon points="{px},{py - h + 9} {px + 9},{py - h + 4.5} {px + 9},{py + 4.5} {px},{py + 9}" fill="{right_c}" fill-opacity="0.85"/>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="260" viewBox="0 0 850 260">
  <rect x="0.75" y="0.75" width="848.5" height="258.5" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="20" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{CYAN_LT}" letter-spacing="0.7">3D SILICON CONTRIBUTION TERRAIN · 52 WEEKS</text>
  <text x="830" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_MUTED}">AUTO-GENERATED BY GITHUB ACTIONS</text>
  {"".join(bars)}
</svg>
"""


def build_fallback_snake() -> str:
    cells = []
    for c in range(44):
        for r in range(7):
            x = 22 + c * 18.4
            y = 42 + r * 14
            lvl = (c * 5 + r * 3) % 7
            fill = EMERALD_LT if lvl == 0 else (EMERALD if lvl == 1 else ("#065F46" if lvl == 2 else "#111A2B"))
            if r == 3 and 14 <= c <= 26:
                fill = CYAN_LT if c == 26 else CYAN
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="12" height="10" rx="2.5" fill="{fill}"/>')
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="850" height="156" viewBox="0 0 850 156">
  <rect x="0.75" y="0.75" width="848.5" height="154.5" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="22" y="26" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{EMERALD_LT}" letter-spacing="0.7">CONTRIBUTION GRID SNAKE</text>
  <text x="828" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{TEXT_MUTED}">AUTO-ANIMATED BY PLATANE/SNK ACTION</text>
  {"".join(cells)}
</svg>
"""


def main() -> None:
    data = get_live_data()
    write_svg("hero-banner.svg", build_hero_banner())
    write_svg("telemetry-bar.svg", build_telemetry_bar())
    write_svg("stats-row.svg", build_stats_row(data))
    write_svg("achievements-row.svg", build_achievements_row())

    write_svg("section-01.svg", build_section_header("01", "FOCUS & STACK", EMERALD_LT))
    write_svg("section-02.svg", build_section_header("02", "TERMINAL & HARDWARE LAB", CYAN_LT))
    write_svg("section-03.svg", build_section_header("03", "SELECTED WORKS", VIOLET_LT))
    write_svg("section-04.svg", build_section_header("04", "LIVE TELEMETRY & PULSE", EMERALD_LT))
    write_svg("section-05.svg", build_section_header("05", "CAPABILITY RADAR & MILESTONES", AMBER_LT))

    write_svg("stack-matrix.svg", build_stack_matrix())
    write_svg("terminal-lab.svg", build_terminal_lab())
    write_svg("selected-works.svg", build_selected_works())
    write_svg("more-projects.svg", build_more_projects())
    write_svg("live-telemetry.svg", build_live_telemetry(data))
    write_svg("contribution-pulse.svg", build_contribution_pulse(data))
    write_svg("radar-milestones.svg", build_radar_milestones())
    write_svg("footer-banner.svg", build_footer_banner())

    fallback_3d = os.path.join(CONTRIB_3D_DIR, "profile-night-rainbow.svg")
    if not os.path.exists(fallback_3d):
        write_svg("profile-night-rainbow.svg", build_fallback_3d_contrib(), directory=CONTRIB_3D_DIR)

    fallback_snake = os.path.join(ASSETS_DIR, "github-contribution-grid-snake-dark.svg")
    if not os.path.exists(fallback_snake):
        write_svg("github-contribution-grid-snake-dark.svg", build_fallback_snake(), directory=ASSETS_DIR)

    print(f"Generated Silicon Die Observatory SVGs for @{USERNAME} in {ASSETS_DIR}")


if __name__ == "__main__":
    main()

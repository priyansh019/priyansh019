#!/usr/bin/env python3
import html
import json
import math
import os
import random
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone

USERNAME = os.getenv("GITHUB_REPOSITORY_OWNER", "priyansh019")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

DEFAULT_NAME = "Priyansh Kumar Singh"
DEFAULT_BIO = (
    "A ship in harbor is safe, but that is not what ships are built for. "
    "Building **Gesture** — real-time bidirectional Indian Sign Language translation — "
    "alongside embedded IoT systems, AI tools, and cybersecurity labs."
)

EXTRA_LINKS = {}

CITY_LABEL = "GHAZIABAD, INDIA"
LATITUDE = 28.6692
LONGITUDE = 77.4538
TIMEZONE_OFFSET = 5.5  # IST (UTC+5:30)

FALLBACK_REPOS = [
    {
        "name": "Gesture",
        "description": "Real-time bidirectional Indian Sign Language (ISL) translation platform",
        "language": "Python",
        "color": "#3572A5",
        "stars": 0,
        "url": f"https://github.com/{USERNAME}/Gesture",
    },
    {
        "name": "AegisFire",
        "description": "Hierarchical Dual-Zone Intelligent Fire Detection & Autonomous Response System",
        "language": "C++",
        "color": "#f34b7d",
        "stars": 0,
        "url": f"https://github.com/{USERNAME}/AegisFire",
    },
    {
        "name": "NetSecure",
        "description": "Multi-threaded network scanning and banner-grabbing security utility",
        "language": "Python",
        "color": "#3572A5",
        "stars": 0,
        "url": f"https://github.com/{USERNAME}/NetSecure",
    },
]

FALLBACK_LANGUAGES = [
    {"name": "C++", "pct": 38, "color": "#f34b7d", "badge": "C++"},
    {"name": "Python", "pct": 31, "color": "#3572A5", "badge": "PY"},
    {"name": "JavaScript", "pct": 16, "color": "#f1e05a", "badge": "JS"},
    {"name": "TypeScript", "pct": 9, "color": "#3178c6", "badge": "TS"},
    {"name": "HTML", "pct": 6, "color": "#e34c26", "badge": "5"},
]

LANG_COLORS = {
    "C++": ("#f34b7d", "C++"),
    "C": ("#555555", "C"),
    "Python": ("#3572A5", "PY"),
    "JavaScript": ("#f1e05a", "JS"),
    "TypeScript": ("#3178c6", "TS"),
    "HTML": ("#e34c26", "5"),
    "CSS": ("#563d7c", "CSS"),
    "Java": ("#b07219", "JV"),
    "Shell": ("#89e051", "SH"),
    "Rust": ("#dea584", "RS"),
    "Go": ("#00ADD8", "GO"),
    "Jupyter Notebook": ("#DA5B0B", "NB"),
    "Vue": ("#41b883", "V"),
    "Dart": ("#00B4AB", "DT"),
    "Kotlin": ("#A97BFF", "KT"),
}

MONO_FONT = "monospace"
SANS_FONT = "sans-serif"


def fetch_weather():
    ist = timezone(timedelta(hours=TIMEZONE_OFFSET))
    now = datetime.now(ist)
    hour_12 = now.strftime("%I:%M %p").lstrip("0")

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={LATITUDE}&longitude={LONGITUDE}"
        f"&current=temperature_2m,weather_code,is_day"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "LivingScene-Readme/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cur = data.get("current", {})
        temp = round(cur.get("temperature_2m", 19))
        code = int(cur.get("weather_code", 0))
        is_day = int(cur.get("is_day", 1 if 6 <= now.hour < 18 else 0))
    except Exception:
        temp = 19
        code = 0
        is_day = 1 if 6 <= now.hour < 18 else 0

    if code == 0:
        condition = "CLEAR"
    elif code in (1, 2, 3):
        condition = "CLOUDY"
    elif code in (45, 48):
        condition = "MIST"
    elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        condition = "RAIN"
    elif code in (71, 73, 75, 77, 85, 86):
        condition = "SNOW"
    elif code in (95, 96, 99):
        condition = "STORM"
    else:
        condition = "CLEAR"

    return {
        "temp": temp,
        "condition": condition,
        "is_day": is_day,
        "hour": now.hour,
        "time_str": hour_12,
    }


def infer_link_label(url, provider=""):
    p = (provider or "").upper()
    u_lower = url.lower()
    if "LINKEDIN" in p or "linkedin.com" in u_lower:
        return "LinkedIn"
    if "TWITTER" in p or "twitter.com" in u_lower or "x.com" in u_lower:
        return "X (Twitter)"
    if "INSTAGRAM" in p or "instagram.com" in u_lower:
        return "Instagram"
    if "YOUTUBE" in p or "youtube.com" in u_lower or "youtu.be" in u_lower:
        return "YouTube"
    if "leetcode.com" in u_lower:
        return "LeetCode"
    if "tryhackme.com" in u_lower:
        return "TryHackMe"
    if "codeforces.com" in u_lower:
        return "Codeforces"
    if "geeksforgeeks.org" in u_lower:
        return "GeeksforGeeks"
    if "hackerrank.com" in u_lower:
        return "HackerRank"
    if "kaggle.com" in u_lower:
        return "Kaggle"
    if "medium.com" in u_lower:
        return "Medium"
    if "dev.to" in u_lower:
        return "Dev.to"
    return "Website"


def normalize_url(raw_url):
    u = (raw_url or "").strip()
    if not u:
        return ""
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    return u


def extract_profile_links(user):
    links = [("GitHub", f"https://github.com/{USERNAME}")]
    seen_urls = {f"https://github.com/{USERNAME.lower()}"}

    def add_link(label, raw_url):
        url = normalize_url(raw_url)
        if not url:
            return
        key = url.rstrip("/").lower()
        if key in seen_urls:
            return
        seen_urls.add(key)
        links.append((label, url))

    website = user.get("websiteUrl")
    if website:
        add_link(infer_link_label(website), website)

    for acc in user.get("socialAccounts", {}).get("nodes", []):
        if acc and acc.get("url"):
            add_link(infer_link_label(acc["url"], acc.get("provider", "")), acc["url"])

    tw = user.get("twitterUsername")
    if tw:
        add_link("X (Twitter)", f"https://x.com/{tw.lstrip('@')}")

    for label, url in EXTRA_LINKS.items():
        add_link(label, url)

    return links


def fetch_github_data():
    if not GITHUB_TOKEN:
        return build_fallback_github_data()

    query = (
        "query($login: String!) {"
        "  user(login: $login) {"
        "    name bio location company websiteUrl twitterUsername"
        "    socialAccounts(first: 10) { nodes { provider url displayName } }"
        "    contributionsCollection {"
        "      contributionCalendar {"
        "        totalContributions"
        "        weeks { contributionDays { contributionCount date } }"
        "      }"
        "    }"
        "    pinnedItems(first: 6, types: REPOSITORY) {"
        "      nodes { ... on Repository { name description stargazerCount url primaryLanguage { name color } } }"
        "    }"
        "    repositories(first: 50, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {"
        "      nodes {"
        "        name description stargazerCount url isPrivate"
        "        primaryLanguage { name color }"
        "        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }"
        "      }"
        "    }"
        "  }"
        "}"
    )
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "LivingScene-Readme/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        user = result.get("data", {}).get("user")
        if not user:
            return build_fallback_github_data()

        display_name = (user.get("name") or "").strip() or DEFAULT_NAME
        gh_bio = (user.get("bio") or "").strip()
        profile_links = extract_profile_links(user)

        cal = user["contributionsCollection"]["contributionCalendar"]
        total_contributions = cal["totalContributions"]
        weeks = cal["weeks"]

        weekly_totals = [
            sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-52:]
        ]
        while len(weekly_totals) < 52:
            weekly_totals.insert(0, 0)

        all_days = [d for w in weeks for d in w["contributionDays"]]
        longest_streak = 0
        running = 0
        for d in all_days:
            if d["contributionCount"] > 0:
                running += 1
                longest_streak = max(longest_streak, running)
            else:
                running = 0

        current_streak = 0
        for idx in range(len(all_days) - 1, -1, -1):
            cnt = all_days[idx]["contributionCount"]
            if cnt > 0:
                current_streak += 1
            elif idx == len(all_days) - 1:
                continue
            else:
                break

        recent_26_weeks = []
        for w in weeks[-26:]:
            col = [d["contributionCount"] for d in w["contributionDays"]]
            while len(col) < 7:
                col.append(0)
            recent_26_weeks.append(col[:7])

        lang_bytes = {}
        lang_color_map = {}
        repos = user.get("repositories", {}).get("nodes", [])
        for repo in repos:
            for edge in repo.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                lsize = edge["size"]
                lcolor = edge["node"].get("color") or LANG_COLORS.get(lname, ("#4ade80", lname[:2].upper()))[0]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + lsize
                lang_color_map[lname] = lcolor

        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0:
            sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
            languages = []
            for lname, lsize in sorted_langs:
                pct = max(1, round((lsize / total_bytes) * 100))
                default_col, badge = LANG_COLORS.get(lname, (lang_color_map.get(lname, "#4ade80"), lname[:2].upper()))
                languages.append({
                    "name": lname,
                    "pct": pct,
                    "color": lang_color_map.get(lname, default_col),
                    "badge": badge,
                })
        else:
            languages = FALLBACK_LANGUAGES

        pinned = [r for r in user.get("pinnedItems", {}).get("nodes", []) if r]
        pinned_names = {r["name"] for r in pinned}
        public_repos = [
            r for r in repos
            if not r.get("isPrivate") and r["name"] != USERNAME and r["name"] not in pinned_names
        ]
        public_repos.sort(key=lambda r: r.get("stargazerCount", 0), reverse=True)
        chosen = (pinned + public_repos)[:4]

        featured_repos = []
        for r in chosen:
            pl = r.get("primaryLanguage") or {}
            lname = pl.get("name", "Code")
            lcol = pl.get("color") or LANG_COLORS.get(lname, ("#3b82f6", ""))[0]
            featured_repos.append({
                "name": r["name"],
                "description": r.get("description") or "Built and maintained on GitHub",
                "language": lname,
                "color": lcol,
                "stars": r.get("stargazerCount", 0),
                "url": r["url"],
            })
        if not featured_repos:
            featured_repos = FALLBACK_REPOS

        return {
            "display_name": display_name,
            "gh_bio": gh_bio,
            "profile_links": profile_links,
            "total_contributions": total_contributions,
            "weekly_totals": weekly_totals,
            "recent_26_weeks": recent_26_weeks,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "languages": languages,
            "featured_repos": featured_repos,
        }
    except Exception:
        return build_fallback_github_data()


def build_fallback_github_data():
    sample_weeks = [
        4, 8, 12, 6, 15, 19, 10, 3, 9, 14, 22, 18, 11,
        7, 16, 25, 21, 13, 9, 17, 24, 28, 15, 12, 19, 23,
        14, 8, 11, 20, 26, 18, 15, 22, 29, 17, 13, 19, 24,
        16, 21, 27, 20, 14, 18, 25, 31, 23, 19, 26, 22, 28,
    ]
    grid_26 = []
    for w_idx in range(26):
        col = []
        for d_idx in range(7):
            val = (w_idx * 3 + d_idx * 5) % 11
            if d_idx in (0, 6) and val > 4:
                val = val // 2
            col.append(val)
        grid_26.append(col)

    fallback_links = [("GitHub", f"https://github.com/{USERNAME}")]
    for label, url in EXTRA_LINKS.items():
        fallback_links.append((label, normalize_url(url)))

    return {
        "display_name": DEFAULT_NAME,
        "gh_bio": "",
        "profile_links": fallback_links,
        "total_contributions": 842,
        "weekly_totals": sample_weeks,
        "recent_26_weeks": grid_26,
        "current_streak": 12,
        "longest_streak": 29,
        "languages": FALLBACK_LANGUAGES,
        "featured_repos": FALLBACK_REPOS,
    }


def render_living_scene(weather, gh):
    W, H = 860, 355
    is_day = weather["is_day"] == 1
    hour = weather["hour"]
    cond = weather["condition"]
    is_twilight = (5 <= hour < 7) or (17 <= hour < 19)

    if is_twilight:
        sky_top, sky_mid, sky_bot = "#1e1b4b", "#6b21a8", "#ea580c"
        hill_back, hill_front = "#2e1065", "#1e1b4b"
        ground_col = "#3f3f46"
        window_col = "#fde047"
    elif is_day and cond in ("CLEAR", "CLOUDY"):
        sky_top, sky_mid, sky_bot = "#1d4ed8", "#3b82f6", "#93c5fd"
        hill_back, hill_front = "#1e3a5f", "#172554"
        ground_col = "#4b5563"
        window_col = "#cbd5e1"
    elif cond in ("RAIN", "STORM", "MIST"):
        sky_top, sky_mid, sky_bot = "#0f172a", "#1e293b", "#334155"
        hill_back, hill_front = "#1e293b", "#0f172a"
        ground_col = "#374151"
        window_col = "#facc15"
    else:
        sky_top, sky_mid, sky_bot = "#0a0f1f", "#111936", "#192447"
        hill_back, hill_front = "#232c47", "#1a2238"
        ground_col = "#4b5058"
        window_col = "#facc15"

    rng = random.Random(42)
    celestial_svg = []
    if not is_day:
        for _ in range(48):
            sx = rng.randint(24, W - 24)
            sy = rng.randint(18, 195)
            sr = round(rng.uniform(0.9, 1.8), 1)
            op = round(rng.uniform(0.35, 0.9), 2)
            dur = round(rng.uniform(2.0, 4.5), 1)
            celestial_svg.append(
                f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#ffffff" opacity="{op}">'
                f'<animate attributeName="opacity" values="{op};0.12;{op}" dur="{dur}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        celestial_svg.append(
            '<circle cx="655" cy="68" r="18" fill="#fef9c3" mask="url(#crescent-mask)"/>'
        )
    else:
        sun_y = 145 if is_twilight else 68
        celestial_svg.append(
            f'<g transform="translate(665, {sun_y})">'
            f'<circle cx="0" cy="0" r="28" fill="#fde047" opacity="0.22"/>'
            f'<circle cx="0" cy="0" r="18" fill="#fef08a"/>'
            f"</g>"
        )

    if cond in ("RAIN", "STORM"):
        for _ in range(36):
            rx = rng.randint(10, W - 10)
            ry = rng.randint(10, 220)
            celestial_svg.append(
                f'<line x1="{rx}" y1="{ry}" x2="{rx - 6}" y2="{ry + 16}" '
                f'stroke="#93c5fd" stroke-width="1.3" opacity="0.5">'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; -14 42" dur="0.9s" repeatCount="indefinite"/>'
                f'</line>'
            )

    # Stronger wind sway on plants (gustier during rain/storm)
    wind_amp = 6.8 if cond in ("RAIN", "STORM") else 4.6
    wind_speed = 1.8 if cond in ("RAIN", "STORM") else 2.4

    weekly = gh["weekly_totals"]
    max_w = max(max(weekly), 1)
    plants_svg = []
    base_y = 304
    start_x = 46
    step_x = (W - 92) / 51.0

    for idx, count in enumerate(weekly):
        px = start_x + idx * step_x
        if count == 0:
            stem_h = 12
        else:
            norm = math.sqrt(count / max_w)
            stem_h = round(20 + norm * 96, 1)
        top_y = round(base_y - stem_h, 1)

        # Travelling wind wave across the garden
        phase_delay = round((idx % 12) * 0.16, 2)
        sway_dur = round(wind_speed + (idx % 4) * 0.25, 2)
        deg_right = round(wind_amp, 1)
        deg_left = round(-wind_amp * 0.75, 1)

        leaves = []
        num_leaves = min(5, int(stem_h // 18))
        for l_i in range(1, num_leaves + 1):
            ly = round(base_y - l_i * (stem_h / (num_leaves + 1)), 1)
            direction = 1 if (l_i + idx) % 2 == 0 else -1
            leaves.append(
                f'<line x1="{px:.1f}" y1="{ly}" x2="{px + direction * 5.0:.1f}" y2="{ly - 2.4}" '
                f'stroke="#16a34a" stroke-width="2.1" stroke-linecap="round"/>'
            )

        bud = ""
        if count > 0:
            bud_r = 4.4 if count >= max_w * 0.7 else 3.5
            bud_col = "#fde047" if count >= max_w * 0.8 else "#cbd5e1"
            bud = f'<circle cx="{px:.1f}" cy="{top_y}" r="{bud_r}" fill="{bud_col}"/>'

        plants_svg.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="{deg_left} {px:.1f} {base_y}; {deg_right} {px:.1f} {base_y}; {deg_left} {px:.1f} {base_y}" '
            f'begin="{phase_delay}s" dur="{sway_dur}s" repeatCount="indefinite"/>'
            f'<line x1="{px:.1f}" y1="{base_y}" x2="{px:.1f}" y2="{top_y}" '
            f'stroke="#15803d" stroke-width="2.4" stroke-linecap="round"/>'
            f'{"".join(leaves)}'
            f"{bud}"
            f"</g>"
        )

    # Animated walking black cat patrolling across the garden path
    cat_svg = """
    <g>
      <animateTransform attributeName="transform" type="translate"
        values="140 283; 640 283; 140 283"
        keyTimes="0; 0.5; 1"
        dur="26s" repeatCount="indefinite"/>
      <g>
        <!-- Flip direction at turnaround point -->
        <animateTransform attributeName="transform" type="scale"
          values="1 1; 1 1; -1 1; -1 1; 1 1"
          keyTimes="0; 0.495; 0.505; 0.995; 1"
          dur="26s" repeatCount="indefinite"/>
        <g fill="#09090b">
          <!-- Subtle walking body bob -->
          <animateTransform attributeName="transform" type="translate"
            values="0 0; 0 -1.3; 0 0" dur="0.45s" repeatCount="indefinite"/>
          <!-- Wagging tail -->
          <path d="M -11 10 Q -19 2 -16 -4" stroke="#09090b" stroke-width="2.6" stroke-linecap="round" fill="none">
            <animateTransform attributeName="transform" type="rotate"
              values="-10 -11 10; 14 -11 10; -10 -11 10" dur="1.1s" repeatCount="indefinite"/>
          </path>
          <!-- Torso & head -->
          <ellipse cx="0" cy="12" rx="11" ry="6.5"/>
          <circle cx="10" cy="7" r="5.5"/>
          <polygon points="6,3 7,-3 10,2"/>
          <polygon points="11,2 14,-3 15,3"/>
          <!-- Glowing eyes -->
          <circle cx="12.5" cy="6.2" r="0.9" fill="#fde047"/>
          <!-- Animated walking legs -->
          <rect x="-8" y="16" width="2.4" height="7" rx="1">
            <animateTransform attributeName="transform" type="rotate"
              values="-22 -6.8 16; 22 -6.8 16; -22 -6.8 16" dur="0.55s" repeatCount="indefinite"/>
          </rect>
          <rect x="-4" y="16" width="2.4" height="7" rx="1">
            <animateTransform attributeName="transform" type="rotate"
              values="22 -2.8 16; -22 -2.8 16; 22 -2.8 16" dur="0.55s" repeatCount="indefinite"/>
          </rect>
          <rect x="4" y="16" width="2.4" height="7" rx="1">
            <animateTransform attributeName="transform" type="rotate"
              values="-22 5.2 16; 22 5.2 16; -22 5.2 16" dur="0.55s" repeatCount="indefinite"/>
          </rect>
          <rect x="8" y="16" width="2.4" height="7" rx="1">
            <animateTransform attributeName="transform" type="rotate"
              values="22 9.2 16; -22 9.2 16; 22 9.2 16" dur="0.55s" repeatCount="indefinite"/>
          </rect>
        </g>
      </g>
    </g>
    """

    hud_text = f"{CITY_LABEL}  \u00b7  {weather['temp']}\u00b0C  \u00b7  {cond}  \u00b7  {weather['time_str']}"
    total_fmt = f"{gh['total_contributions']:,}"
    footer_left = f"{USERNAME.lower()} \u00b7 living scene"
    footer_right = f"each plant is a week of contributions \u00b7 {total_fmt} this year"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Living Scene GitHub Garden">',
        '  <defs>',
        f'    <clipPath id="card-clip"><rect x="0" y="0" width="{W}" height="{H}" rx="16" ry="16"/></clipPath>',
        '    <linearGradient id="sky-grad" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'      <stop offset="0%" stop-color="{sky_top}"/>',
        f'      <stop offset="55%" stop-color="{sky_mid}"/>',
        f'      <stop offset="100%" stop-color="{sky_bot}"/>',
        '    </linearGradient>',
        '    <mask id="crescent-mask"><rect x="620" y="35" width="70" height="70" fill="white"/><circle cx="663" cy="63" r="16" fill="black"/></mask>',
        '  </defs>',
        '  <g clip-path="url(#card-clip)">',
        f'    <rect width="{W}" height="{H}" fill="url(#sky-grad)"/>',
        "".join(celestial_svg),
        f'    <path d="M 0 245 Q 210 190 430 240 T 860 220 L 860 355 L 0 355 Z" fill="{hill_back}"/>',
        f'    <path d="M 0 265 Q 290 285 560 232 T 860 248 L 860 355 L 0 355 Z" fill="{hill_front}"/>',
        '    <g stroke="#292524" stroke-width="3.2" stroke-linecap="round" fill="none" opacity="0.85">',
        '      <line x1="128" y1="286" x2="128" y2="215"/><line x1="128" y1="248" x2="112" y2="225"/>',
        '      <line x1="128" y1="238" x2="144" y2="214"/><line x1="112" y1="225" x2="105" y2="212"/>',
        '    </g>',
        '    <g stroke="#292524" stroke-width="3" stroke-linecap="round" fill="none" opacity="0.85">',
        '      <line x1="615" y1="286" x2="615" y2="218"/><line x1="615" y1="246" x2="600" y2="224"/>',
        '      <line x1="615" y1="236" x2="631" y2="216"/>',
        '    </g>',
        '    <g transform="translate(692, 232)">',
        '      <polygon points="0,24 24,4 48,24" fill="#27272a"/><rect x="6" y="24" width="36" height="30" fill="#27272a"/>',
        f'      <rect x="13" y="32" width="9" height="9" rx="1" fill="{window_col}"/><rect x="28" y="36" width="8" height="18" fill="#18181b"/>',
        '    </g>',
        f'    <rect x="0" y="286" width="{W}" height="69" fill="{ground_col}"/>',
        "".join(plants_svg),
        cat_svg,
        f'    <text x="26" y="34" fill="#e2e8f0" font-family="{MONO_FONT}" font-size="11" font-weight="600" letter-spacing="1.6">{html.escape(hud_text)}</text>',
        f'    <text x="26" y="338" fill="#9ca3af" font-family="{MONO_FONT}" font-size="10.5">{html.escape(footer_left)}</text>',
        f'    <text x="834" y="338" text-anchor="end" fill="#e5e7eb" font-family="{MONO_FONT}" font-size="11">{html.escape(footer_right)}</text>',
        '  </g>',
        '</svg>',
    ]
    with open("assets/living-scene.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def render_grass_blades(width, height):
    blades = []
    for idx, gx in enumerate(range(16, width - 10, 22)):
        ctrl_x = gx + (7 if idx % 2 == 0 else -7)
        top_y = height - (19 + (gx % 8))
        delay = round((idx % 10) * 0.15, 2)
        blades.append(
            f'<path d="M {gx} {height} Q {ctrl_x} {height - 10} {gx + 4} {top_y}" '
            f'stroke="#22c55e" stroke-width="1.5" fill="none" opacity="0.52">'
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="-8 {gx} {height}; 10 {gx} {height}; -8 {gx} {height}" '
            f'begin="{delay}s" dur="2.2s" repeatCount="indefinite"/>'
            f'</path>'
        )
    return "".join(blades)


def render_garden_beds(gh):
    W = 860
    langs = gh["languages"]
    row_h = 36
    H = 74 + len(langs) * row_h

    rows_svg = []
    for idx, lang in enumerate(langs):
        y = 66 + idx * row_h
        bar_x = 195
        bar_max_w = 560
        fill_w = max(14, round(bar_max_w * (lang["pct"] / 100.0)))
        col = lang["color"]
        badge = html.escape(lang["badge"])
        name = html.escape(lang["name"])

        rows_svg.append(
            f'<g transform="translate(0, {y})">'
            f'<rect x="28" y="-11" width="18" height="18" rx="4" fill="{col}"/>'
            f'<text x="37" y="1.5" text-anchor="middle" fill="#0f172a" font-family="{SANS_FONT}" font-size="8.5" font-weight="800">{badge}</text>'
            f'<text x="58" y="2.5" fill="#f8fafc" font-family="{SANS_FONT}" font-size="13.5" font-weight="700">{name}</text>'
            f'<rect x="{bar_x}" y="-8" width="{bar_max_w}" height="12" rx="6" fill="#2b3d35"/>'
            f'<rect x="{bar_x}" y="-8" width="{fill_w}" height="12" rx="6" fill="{col}"/>'
            f'<text x="832" y="2.5" text-anchor="end" fill="#cbd5e1" font-family="{MONO_FONT}" font-size="12" font-weight="600">{lang["pct"]}%</text>'
            f"</g>"
        )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Garden Beds Language Breakdown">',
        '  <defs>',
        f'    <clipPath id="beds-clip"><rect x="0" y="0" width="{W}" height="{H}" rx="16" ry="16"/></clipPath>',
        '    <linearGradient id="beds-grad" x1="0%" y1="0%" x2="0%" y2="100%">',
        '      <stop offset="0%" stop-color="#172336"/><stop offset="100%" stop-color="#142e1b"/>',
        '    </linearGradient>',
        '  </defs>',
        '  <g clip-path="url(#beds-clip)">',
        f'    <rect width="{W}" height="{H}" fill="url(#beds-grad)"/>',
        f'    <text x="28" y="34" fill="#4ade80" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.4">\u273f  GARDEN BEDS</text>',
        "".join(rows_svg),
        render_grass_blades(W, H),
        '  </g>',
        '</svg>',
    ]
    with open("assets/garden-beds.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def render_growing_season(gh):
    W, H = 860, 246
    grid = gh["recent_26_weeks"]
    flat_vals = [v for col in grid for v in col]
    peak_val = max(max(flat_vals), 1)

    cells_svg = []
    start_x = 30
    start_y = 62
    cell_size = 13
    gap = 4.5

    for c_idx, week_col in enumerate(grid):
        for r_idx, count in enumerate(week_col):
            cx = start_x + c_idx * (cell_size + gap)
            cy = start_y + r_idx * (cell_size + gap)
            if count == 0:
                fill = "#263632"
            elif count >= max(8, peak_val * 0.85):
                fill = "#eab308"
            elif count >= max(5, peak_val * 0.55):
                fill = "#7bc950"
            elif count >= max(2, peak_val * 0.25):
                fill = "#498c44"
            else:
                fill = "#2f5936"

            cells_svg.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_size}" height="{cell_size}" rx="3" fill="{fill}"/>'
            )

    cur_streak = gh["current_streak"]
    long_streak = gh["longest_streak"]
    year_total = f"{gh['total_contributions']:,}"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Growing Season 26 Weeks">',
        '  <defs>',
        f'    <clipPath id="season-clip"><rect x="0" y="0" width="{W}" height="{H}" rx="16" ry="16"/></clipPath>',
        '    <linearGradient id="season-grad" x1="0%" y1="0%" x2="0%" y2="100%">',
        '      <stop offset="0%" stop-color="#172336"/><stop offset="100%" stop-color="#142e1b"/>',
        '    </linearGradient>',
        '  </defs>',
        '  <g clip-path="url(#season-clip)">',
        f'    <rect width="{W}" height="{H}" fill="url(#season-grad)"/>',
        f'    <text x="28" y="34" fill="#4ade80" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.4">\u273f  GROWING SEASON \u00b7 26 WEEKS</text>',
        "".join(cells_svg),
        '    <g transform="translate(525, 68)">',
        f'      <text x="0" y="0" fill="#9ca3af" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="1.3">WATERED IN A ROW</text>',
        f'      <text x="0" y="23" fill="#ffffff" font-family="{SANS_FONT}" font-size="21" font-weight="800">{cur_streak} days</text>',
        f'      <text x="0" y="52" fill="#9ca3af" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="1.3">LONGEST BLOOM</text>',
        f'      <text x="0" y="75" fill="#ffffff" font-family="{SANS_FONT}" font-size="21" font-weight="800">{long_streak} days</text>',
        f'      <text x="0" y="104" fill="#9ca3af" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="1.3">SEEDS THIS YEAR</text>',
        f'      <text x="0" y="127" fill="#ffffff" font-family="{SANS_FONT}" font-size="21" font-weight="800">{year_total}</text>',
        '    </g>',
        render_grass_blades(W, H),
        '  </g>',
        '</svg>',
    ]
    with open("assets/growing-season.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def replace_section(content, tag, new_inner):
    pattern = rf"<!-- {tag}:START -->.*?<!-- {tag}:END -->"
    replacement = f"<!-- {tag}:START -->\n{new_inner}\n<!-- {tag}:END -->"
    return re.sub(pattern, replacement, content, flags=re.DOTALL)


def update_readme(gh):
    if not os.path.exists("README.md"):
        return
    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

    # Bust GitHub Camo CDN cache so live time & weather update immediately
    ts = int(time.time())
    content = re.sub(
        r'(\./assets/(?:living-scene|garden-beds|growing-season)\.svg)(?:\?v=\d+)?',
        rf'\1?v={ts}',
        content,
    )

    name = gh["display_name"]
    bio_intro = gh["gh_bio"] if gh["gh_bio"] else DEFAULT_BIO
    bio_block = (
        f"## {name}\n\n"
        f"{bio_intro} The sky above is the sky over **Ghaziabad, India** right now. "
        f"The garden grows with my contributions: one plant a week, taller when I ship more."
    )
    content = replace_section(content, "BIO", bio_block)

    links_md = " \u00b7 ".join(f"[{label}]({url})" for label, url in gh["profile_links"])
    content = replace_section(content, "LINKS", links_md)

    rows = []
    for idx, repo in enumerate(gh["featured_repos"], start=1):
        num = f"{idx:02d}"
        rname = html.escape(repo["name"])
        desc = html.escape(repo["description"])
        lang = html.escape(repo["language"])
        stars = f"{repo['stars']:,}"
        url = html.escape(repo["url"])
        rows.append(
            f'<tr>\n'
            f'  <td width="44" valign="top"><code>{num}</code></td>\n'
            f'  <td valign="top"><a href="{url}"><strong>{rname}</strong></a><br/><sub>{desc}</sub></td>\n'
            f'  <td width="160" align="right" valign="top"><sub>\u25cf {lang}<br/>\u2605 {stars}</sub></td>\n'
            f'</tr>'
        )
    repos_block = '<table width="100%">\n' + "\n".join(rows) + "\n</table>"
    content = replace_section(content, "REPOS", repos_block)

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)


def main():
    os.makedirs("assets", exist_ok=True)
    weather = fetch_weather()
    gh = fetch_github_data()
    render_living_scene(weather, gh)
    render_garden_beds(gh)
    render_growing_season(gh)
    update_readme(gh)
    print("Living Scene profile & assets updated successfully.")


if __name__ == "__main__":
    main()
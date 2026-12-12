"""Group scoring + Gemini explanations. No Streamlit imports, so tests can import this."""
import json
import os
import re
import time
from collections import defaultdict

VEG_OK = {"yes", "many", "fully vegetarian"}
NEARBY = ["fc road", "deccan", "jm road", "bhandarkar road"]
AREAS = [
    "bhandarkar road", "koregaon park", "kalyani nagar", "viman nagar", "fc road",
    "jm road", "deccan", "baner", "aundh", "kothrud", "camp", "hadapsar",
]
UNKNOWN = {"", "unknown", "needs confirmation", "not listed", "nan", "n/a"}
DESSERT = ("dessert", "ice cream", "bakery")
CAFE = ("cafe", "coffee")
KEYWORDS = [
    ("date", "date-friendly"), ("family", "suitable for families"),
    ("group", "suited to groups"), ("birthday", "works for a celebration"),
    ("talk", "suited to conversation"), ("coffee", "good for coffee"),
    ("cafe", "cafe-style setting"),
]
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]  # primary, backup


def known(value):
    return str(value).strip().lower() not in UNKNOWN


def detect_budget(text):
    """Return a budget stated in the text, or None."""
    text = text.lower().replace(",", "")
    patterns = [
        r"(?:budget|under|within|around|approx\.?)\s*(?:of\s*)?(?:₹|rs\.?\s*)?(\d+)",
        r"(?:₹|rs\.?\s*)(\d+)",
        r"(\d+)\s*(?:rupees|rs)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match and 100 <= int(match.group(1)) <= 10000:
            return int(match.group(1))
    return None


def detect_area(request_text, sidebar_area):
    text = request_text.lower()
    for name in AREAS:
        if name in text:
            return name
    if sidebar_area == "Any area":
        return ""
    return "fc road" if sidebar_area == "FC Road / Deccan" else sidebar_area.lower()


def hard_filter(df, area_value, need_veg, outing="Any"):
    out = df.copy()
    if need_veg:
        out = out[out["vegetarian_options"].str.lower().isin(VEG_OK)]
    if area_value:
        accepted = NEARBY if area_value in NEARBY else [area_value]
        out = out[out["area"].str.lower().apply(lambda a: any(x in a for x in accepted))]
    if outing != "Any" and not out.empty:
        c = out["cuisine"].str.lower()
        is_dessert = c.apply(lambda x: any(w in x for w in DESSERT))
        is_cafe = c.apply(lambda x: any(w in x for w in CAFE))
        mask = {"Dessert": is_dessert, "Coffee & cafe": is_cafe}.get(
            outing, ~(is_dessert | is_cafe)
        )
        if mask.any():  # ignore the outing filter if it would leave nothing
            out = out[mask]
    return out


def budget_fit(price, budget):
    """1.0 within budget, falling to 0 as the price reaches double the budget."""
    return 1.0 if price <= budget else max(0.0, 1 - (price - budget) / budget)


def score_group(df, request_text, sidebar_area, profiles, outing="Any"):
    """Return (top 3 picks, info flags)."""
    area = detect_area(request_text, sidebar_area)
    need_veg = any(p["diet"] == "Vegetarian required" for p in profiles)
    info = {"area": area, "area_relaxed": False, "budget_relaxed": False}

    cands = hard_filter(df, area, need_veg, outing)
    if cands.empty and area:
        info["area_relaxed"] = True
        cands = hard_filter(df, "", need_veg, outing)
    if cands.empty:
        return [], info

    cap = min(p["budget"] for p in profiles)
    affordable = cands[cands["price_per_person"] <= cap * 1.25]
    if affordable.empty:
        info["budget_relaxed"] = True
    else:
        cands = affordable

    n = len(profiles)
    req = request_text.lower()
    ranked = []
    for _, row in cands.iterrows():
        price = float(row["price_per_person"])
        noise = str(row["noise_level"]).strip().lower()
        noise_known = known(noise)
        tags = [t.strip().lower() for t in str(row.get("good_for", "")).split("|")]
        veg_ok = str(row["vegetarian_options"]).lower() in VEG_OK

        issues = defaultdict(list)
        pcts, mood_ok = [], 0
        for p in profiles:
            pts = 3 * budget_fit(price, p["budget"])
            if p["diet"] == "Vegetarian required" and not veg_ok:
                issues["Vegetarian options not confirmed"].append(p["name"])
            else:
                pts += 3

            mood = p["mood"]
            fits = (
                mood == "Any" or not noise_known
                or (mood == "Quiet" and noise == "quiet")
                or (mood == "Relaxed" and noise in ("quiet", "moderate"))
                or (mood == "Lively" and noise == "lively")
            )
            if fits:
                pts += 2
                mood_ok += 1
            else:
                issues["Atmosphere differs from what they wanted"].append(p["name"])

            # A met priority (or "No preference") earns 1 point; unmet earns 0.
            pr = p["priority"]
            if pr == "Affordable":
                pts += price <= p["budget"]
            elif pr == "Good for groups":
                if "group" in " ".join(tags):
                    pts += 1
                else:
                    issues["Group suitability not listed"].append(p["name"])
            elif pr == "Good for conversation":
                if not noise_known:
                    pts += 0.5
                elif noise in ("quiet", "moderate"):
                    pts += 1
                else:
                    issues["May be too noisy for conversation"].append(p["name"])
            else:
                pts += 1
            pcts.append(pts / 9)

        bonus, kw_reasons = 0.0, []
        for kw, label in KEYWORDS:
            if kw in req and (kw in tags or label in tags):
                bonus += 0.02
                kw_reasons.append(label.capitalize())
        fit = min(1.0, 0.6 * min(pcts) + 0.4 * sum(pcts) / n + min(bonus, 0.06))

        over = [p for p in profiles if price > p["budget"]]
        reasons, tradeoffs = [], []
        if not over:
            reasons.append("Within everyone's budget")
        elif len(over) < n:
            reasons.append(f"Within budget for {n - len(over)} of {n} people")
        if mood_ok == n and noise_known:
            reasons.append(f"Atmosphere suits everyone ({noise})")
        if need_veg and veg_ok:
            reasons.append("Has vegetarian options")
        if area and not info["area_relaxed"]:
            reasons.append(f"In {row['area']}, as requested")
        reasons += kw_reasons
        if over:
            worst = price - min(p["budget"] for p in over)
            tradeoffs.append(f"Over the budget of {len(over)} of {n} people (by up to ₹{worst:.0f})")
        for msg, names in issues.items():
            tradeoffs.append(f"{msg} ({', '.join(names)})")
        if info["area_relaxed"]:
            tradeoffs.append(f"Not in your requested area (it is in {row['area']})")

        weakest = ""
        if n > 1:
            i = pcts.index(min(pcts))
            weakest = f"Least happy: {profiles[i]['name']} ({round(pcts[i] * 100)}%)"

        ranked.append({
            "name": row["name"],
            "area": row["area"],
            "cuisine": row["cuisine"] if known(row["cuisine"]) else "Cuisine not listed",
            "price": int(price),
            "vibe": f"{noise} vibe" if noise_known else "Noise not listed",
            "reasons": reasons or ["Matches the group's preferences"],
            "tradeoffs": tradeoffs[:4],
            "website": row.get("website_or_maps", ""),
            "image_url": row.get("image_url", ""),
            "notes": row.get("notes", ""),
            "group_fit": round(fit * 100),
            "weakest": weakest,
            "summary": "",
        })

    ranked.sort(key=lambda r: (-r["group_fit"], r["price"]))
    return ranked[:3], info


def explain_with_gemini(picks, request_text, profiles):
    """Ask Gemini for a one-line explanation per pick, using only the computed facts."""
    from google import genai

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    keys = ("name", "area", "cuisine", "price", "vibe", "reasons", "tradeoffs", "group_fit", "weakest")
    facts = [{k: p[k] for k in keys} for p in picks]
    prompt = f"""You explain restaurant picks for a group in Pune.
For each restaurant below, write 1-2 plain sentences on why it suits this group
and the main compromise. Use ONLY the facts supplied. Never invent prices, menu
items, hours or availability. Keep exact restaurant names.

User request: {request_text}
Group size: {len(profiles)}

Restaurants (already ranked):
{json.dumps(facts, ensure_ascii=False)}

Return valid JSON only: {{"summaries":[{{"name":"Exact name","summary":"..."}}]}}"""

    client = genai.Client(api_key=key, http_options={"timeout": 60000})
    valid = {p["name"].casefold(): p["name"] for p in picks}
    last = None
    for model in MODELS:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model, contents=prompt,
                    config={"response_mime_type": "application/json", "max_output_tokens": 2000},
                )
                out = {}
                for item in json.loads(resp.text).get("summaries", []):
                    k = str(item.get("name", "")).strip().casefold()
                    text = str(item.get("summary", "")).strip()
                    if k in valid and text:
                        out[valid[k]] = text
                if out:
                    return out
                raise ValueError("Gemini returned no valid restaurant names")
            except Exception as error:
                last = error
                if "503" in str(error) or "UNAVAILABLE" in str(error):
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break  # not a busy-server error: try the backup model
    raise last
"""Result heading and card rendering. Uses the existing palette from ui.py (no colour changes)."""
import html

import streamlit as st

EXTRA_CSS = """
<style>
.recommendation-card .restaurant-image { width:100%; height:170px; object-fit:cover; border-radius:12px; display:block; margin:0 0 6px; }
.recommendation-card p.image-caption { font-size:10px !important; margin:0 0 14px !important; }
.recommendation-card p.card-location { font-size:12px !important; }
.recommendation-card p.card-notes { font-size:11px !important; }
.recommendation-card p.card-summary { font-size:12.5px !important; line-height:1.6; color:#3F5043; margin:0 0 12px; }
.recommendation-card .badge-row { height:40px; }
.recommendation-card .badge-row .pick-badge { margin-bottom:0; }
.card-section li { font-size:12.5px; }
.card-label { font-size:10px; }
.fit-text { color:#59675B; font-size:11.5px; }
.fit-bar { height:6px; background:#E7EEE3; border-radius:99px; overflow:hidden; margin:5px 0 6px; }
.fit-bar div { height:100%; background:var(--green); }
</style>
"""


def inject_extra_css():
    st.markdown(EXTRA_CSS, unsafe_allow_html=True)


def render_results_heading(count=3):
    word = {1: "One place", 2: "Two places"}.get(count, "Three places")
    st.markdown(
        f"""<div class="results-heading">
<div class="results-kicker">THE SHORTLIST</div>
<h2>{word} worth considering.</h2>
<p>Ranked by group fit, so nobody gets a place that really doesn't work for them.</p>
</div>""",
        unsafe_allow_html=True,
    )


def render_pick(idx, pick):
    """Render one recommendation card as a single contiguous HTML block."""
    esc = lambda key, default="": html.escape(str(pick.get(key, default) or default))
    reasons = pick.get("reasons") or ["Matches some preferences in your request."]
    tradeoffs = pick.get("tradeoffs") or [
        "Confirm current menu, prices, crowd levels, and opening hours before leaving."
    ]
    reason_html = "".join(f"<li>{html.escape(str(r))}</li>" for r in reasons)
    tradeoff_html = "".join(f"<li>{html.escape(str(t))}</li>" for t in tradeoffs)

    parts = ['<article class="recommendation-card">']
    # Every card gets a fixed-height badge row, so photos start at the same height.
    badge = '<div class="pick-badge"><span>✦</span> OUR TOP PICK</div>' if idx == 0 else ""
    parts.append(f'<div class="badge-row">{badge}</div>')

    image_url = str(pick.get("image_url", "") or "").strip()
    if image_url.startswith(("https://", "http://")):
        parts.append(
            f'<img class="restaurant-image" src="{html.escape(image_url, quote=True)}" '
            'alt="Illustrative food photo" loading="lazy">'
            '<p class="image-caption">Illustrative photo · not venue-specific</p>'
        )

    parts += [
        f'<div class="card-number">OPTION {idx + 1:02d}</div>',
        f'<h3 class="card-title">{esc("name", "Restaurant")}</h3>',
        f'<p class="card-location">{esc("area", "Area not listed")} <span>·</span> '
        f'{esc("cuisine", "Cuisine not listed")}</p>',
        f'<div class="card-meta"><span>₹{esc("price", "—")} / person</span>'
        f'<span>{esc("vibe", "Noise not listed")}</span></div>',
    ]

    if pick.get("summary"):
        parts.append(f'<p class="card-summary">{esc("summary")}</p>')
    if "group_fit" in pick:
        fit = max(0, min(100, int(pick["group_fit"])))
        parts.append(
            f'<div class="fit-text">Group fit: {fit}%</div>'
            f'<div class="fit-bar"><div style="width:{fit}%"></div></div>'
        )
        if pick.get("weakest"):
            parts.append(f'<div class="fit-text">{esc("weakest")}</div>')

    parts += [
        '<div class="card-section"><div class="card-label">WHY IT FITS</div>'
        f"<ul>{reason_html}</ul></div>",
        '<div class="card-section tradeoff-section"><div class="card-label">THE TRADE-OFF</div>'
        f"<ul>{tradeoff_html}</ul></div>",
    ]

    if str(pick.get("notes", "") or "").strip():
        parts.append(f'<p class="card-notes">{esc("notes")}</p>')
    website = str(pick.get("website", "") or "").strip()
    if website.startswith(("https://", "http://")):
        parts.append(
            f'<a class="card-link" href="{html.escape(website, quote=True)}" target="_blank" '
            'rel="noopener noreferrer">View details / map ↗</a>'
        )
    parts.append("</article>")
    st.markdown("".join(parts), unsafe_allow_html=True)
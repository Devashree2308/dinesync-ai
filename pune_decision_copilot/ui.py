import html
import textwrap
import streamlit as st


def inject_css():
    """Apply the shared warm editorial theme across the app."""
    st.markdown(
        """
        <style>
        :root {
            --cream: #F7F3EA;
            --paper: #FFFEFA;
            --sage: #EAEDE3;
            --forest: #243E32;
            --green: #315747;
            --muted-green: #667266;
            --line: #E2DED2;
            --coral: #C96F5A;
            --coral-dark: #AD5847;
        }

        .stApp, [data-testid="stAppViewContainer"] {
            background: var(--cream);
            color: var(--forest);
        }
        [data-testid="stHeader"] { background: rgba(247,243,234,.92); }
        .block-container {
            max-width: 1220px;
            padding-top: 1.8rem;
            padding-bottom: 3rem;
        }
        [data-testid="stSidebar"] {
            background: var(--sage);
            border-right: 1px solid #D9DED2;
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }
        h1, h2, h3 { color: var(--forest) !important; letter-spacing: -.025em; }
        p, li, label { color: #4D5C50; }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label { color: var(--forest); }

        .sidebar-brand { display:flex; align-items:center; gap:12px; margin: 4px 0 20px; }
        .brand-mark {
            display:flex; align-items:center; justify-content:center;
            width:42px; height:42px; flex-shrink:0; border-radius:50%;
            background:var(--green); color:white; font-size:24px;
        }
        .brand-name { color:var(--forest); font-family:Georgia,serif; font-size:20px; font-weight:700; line-height:1.08; }
        .brand-subtitle { color:#667266; font-size:11px; margin-top:6px; }
        .sidebar-rule { border-top:1px solid #D1D8CB; margin:18px 0 20px; }
        .eyebrow { color:var(--green); font-size:10px; font-weight:800; letter-spacing:1.8px; }
        .sidebar-eyebrow { margin-bottom:15px; }
        .sidebar-tip { background:#F4F0E4; border:1px solid #E5E0D2; border-radius:12px; padding:15px; margin-top:24px; }
        .tip-heading { color:var(--green); font-size:13px; font-weight:750; margin-bottom:6px; }
        .sidebar-tip p { color:#59675B; font-size:11px; line-height:1.65; margin:0; }
        .sidebar-footer { color:#829080; font-size:9px; font-weight:750; letter-spacing:1.1px; margin-top:26px; }

        .editorial-hero {
            position:relative; overflow:hidden;
            background:linear-gradient(120deg,#F0E8D9 0%,#F7F2E8 55%,#EDF1E8 100%);
            border:1px solid #E3E3D6; border-radius:22px;
            padding:32px 36px 25px; margin-bottom:24px;
        }
        .hero-kicker { color:var(--green); font-size:10px; font-weight:800; letter-spacing:1.8px; margin-bottom:19px; }
        .hero-kicker span { color:var(--coral); }
        .editorial-hero h1 {
            color:var(--forest) !important; font-family:Georgia,'Times New Roman',serif;
            font-size:clamp(36px,4.5vw,54px); font-weight:700; line-height:1.02;
            letter-spacing:-1.7px; margin:0 0 14px;
        }
        .hero-description { max-width:670px; color:#59675B; font-size:15px; line-height:1.7; margin:0 0 22px; }
        .hero-note { position:absolute; right:30px; top:35px; width:180px; color:var(--coral-dark); font-family:Georgia,serif; font-style:italic; font-size:19px; line-height:1.25; transform:rotate(5deg); opacity:.92; }
        .hero-foot { display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; padding-top:15px; border-top:1px solid #D8DCCF; color:#718073; font-size:9px; font-weight:750; letter-spacing:1.2px; }

        .stTextArea textarea {
            background:var(--paper); color:var(--forest); border:1px solid #D8DCCF;
            border-radius:12px; padding:13px 15px;
        }
        .stTextArea textarea:focus { border-color:#52745D; box-shadow:0 0 0 1px #52745D; }
        .stNumberInput input, .stSelectbox [data-baseweb="select"] > div {
            background:var(--paper); color:var(--forest); border-radius:10px; border-color:#D8DCCF;
        }
        .stButton > button[kind="primary"] {
            background:var(--coral); color:white; border:1px solid var(--coral);
            border-radius:10px; min-height:46px; font-weight:700; transition:all .18s ease;
        }
        .stButton > button[kind="primary"]:hover { background:var(--coral-dark); border-color:var(--coral-dark); color:white; transform:translateY(-1px); }
        .stButton > button:not([kind="primary"]) { border-radius:10px; border-color:#D8DCCF; color:var(--green); background:var(--paper); }
        hr { border-color:#DCDDD0; }
        [data-testid="stExpander"] { background:var(--paper); border:1px solid #D8DCCF; border-radius:12px; }
        [data-testid="stDataFrame"] { border:1px solid #D8DCCF; border-radius:12px; }
        [data-testid="stAlert"] { border-radius:12px; }
        a { color:var(--green) !important; }
        .input-hint { color:#858779; font-size:11px; margin-top:-8px; margin-bottom:15px; }

        .results-heading { margin-top:30px; margin-bottom:12px; }
        .results-kicker { color:var(--coral-dark); font-size:10px; font-weight:850; letter-spacing:1.8px; margin-bottom:7px; }
        .results-heading h2 { color:var(--forest) !important; font-family:Georgia,serif; font-size:clamp(27px,3vw,36px); line-height:1.16; letter-spacing:-.7px; margin:0 0 7px; }
        .results-heading p { color:#718073; font-size:13px; margin:0; line-height:1.6; }

        .recommendation-card {
            background:var(--paper); border:1px solid var(--line); border-radius:16px;
            padding:19px 18px 20px; margin:8px 0 14px; min-height:100%;
            box-shadow:0 4px 14px rgba(36,62,50,.045); overflow-wrap:anywhere;
        }

        .image-caption {
            color: #858779;
            font-size: 10px;
            margin: -8px 0 12px;
        }
        .pick-badge { display:inline-block; background:#E7EEE3; color:var(--green); border-radius:5px; padding:6px 8px; margin-bottom:15px; font-size:9px; font-weight:850; letter-spacing:1px; }
        .pick-badge span { color:var(--coral); margin-right:4px; }
        .card-number { color:#A0A394; font-size:9px; font-weight:800; letter-spacing:1.5px; margin-bottom:8px; }
        .recommendation-card .card-title { color:var(--forest) !important; font-family:Georgia,serif; font-size:23px; line-height:1.18; letter-spacing:-.5px; margin:0 0 8px; }
        .card-location { color:#667266; font-size:11px; line-height:1.6; margin:0 0 14px; }
        .card-location span { color:var(--coral); padding:0 3px; }
        .card-meta { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:17px; }
        .card-meta span { display:inline-block; background:#F0F0E6; color:var(--green); border-radius:6px; padding:6px 8px; font-size:10px; font-weight:700; }
        .card-section { border-top:1px solid #EAE6DC; padding-top:13px; margin-top:13px; }
        .card-label { color:var(--green); font-size:9px; font-weight:850; letter-spacing:1.3px; margin-bottom:8px; }
        .card-section ul { padding-left:16px; margin:0; }
        .card-section li { color:#59675B; font-size:11px; line-height:1.65; padding-left:1px; margin-bottom:6px; }
        .tradeoff-section .card-label { color:var(--coral-dark); }
        .tradeoff-section li::marker { color:var(--coral); }
        .card-notes { color:#858779; font-size:10px; line-height:1.6; margin:15px 0 0; }
        .card-link { display:inline-block; margin-top:14px; color:var(--green) !important; font-size:11px; font-weight:800; text-decoration:none; border-bottom:1px solid #C7D4C5; padding-bottom:3px; }
        .card-link:hover { color:var(--coral-dark) !important; border-color:var(--coral); }
        .page-footer { border-top:1px solid #DCDDD0; padding-top:15px; margin-top:22px; color:#829080; font-size:9px; font-weight:750; letter-spacing:1.4px; }

        @media (max-width: 900px) {
            .hero-note { display:none; }
            .editorial-hero { padding:27px 23px 20px; }
            .hero-foot { flex-direction:column; }
        }
        @media (max-width: 600px) {
            .block-container { padding:1rem .8rem 2rem; }
            .editorial-hero h1 { font-size:36px; }
            .recommendation-card { padding:17px 15px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    st.markdown(
        """
        <section class="editorial-hero">
            <div class="hero-kicker">PUNE <span>·</span> GROUP DINING, DECIDED</div>
            <div class="hero-note">Good food.<br>Better company. ♡</div>
            <h1>Good plans start<br>around a table.</h1>
            <p class="hero-description">
                Tell us who's coming, what you're spending, and the kind of place
                you're looking for. We'll help you narrow it down to three thoughtful picks.
            </p>
            <div class="hero-foot">
                <span>LESS SCROLLING. BETTER PLANS.</span>
                <span>MADE FOR YOUR NEXT PUNE CATCH-UP</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_results_heading():
    st.markdown(
        """
        <div class="results-heading">
            <div class="results-kicker">THE SHORTLIST</div>
            <h2>Three places worth considering.</h2>
            <p>Thoughtful options for your group, with the trade-offs made clear.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_pick(idx, pick):
    """Render one complete recommendation card as a single HTML block."""
    reasons = pick.get("reasons", []) or [
        "Matches some preferences in your request."
    ]
    tradeoffs = pick.get("tradeoffs", []) or [
        "Confirm current menu, prices, crowd levels, and opening hours before leaving."
    ]

    reason_html = "".join(
        f"<li>{html.escape(str(reason))}</li>" for reason in reasons
    )
    tradeoff_html = "".join(
        f"<li>{html.escape(str(tradeoff))}</li>" for tradeoff in tradeoffs
    )

    name = html.escape(str(pick.get("name", "Restaurant")))
    area = html.escape(str(pick.get("area", "Area not listed")))
    cuisine = html.escape(str(pick.get("cuisine", "Cuisine not listed")))
    vibe = html.escape(str(pick.get("vibe", "Not listed")))
    notes = html.escape(str(pick.get("notes", "") or ""))
    price = html.escape(str(pick.get("price", "—")))

    image_url = str(pick.get("image_url", "") or "").strip()

    image_block = ""
    if image_url.startswith(("https://", "http://")):
        safe_image_url = html.escape(image_url, quote=True)
        image_block = (
            f'<img class="restaurant-image" src="{safe_image_url}" '
            'alt="Illustrative food and ambience photo" loading="lazy">'
            '<p class="image-caption">'
            'Illustrative photo · not venue-specific</p>'
    )

    badge = ""
    if idx == 0:
        badge = '<div class="pick-badge"><span>✦</span> OUR TOP PICK</div>'

    website = str(pick.get("website", "") or "").strip()
    link = ""
    if website.startswith(("https://", "http://")):
        safe_url = html.escape(website, quote=True)
        link = (
            f'<a class="card-link" href="{safe_url}" target="_blank" '
            'rel="noopener noreferrer">View details / map ↗</a>'
        )

    notes_block = f'<p class="card-notes">{notes}</p>' if notes else ""

    # Keep the HTML tags contiguous. A whitespace-only line after an empty
    # badge can make Streamlit treat the remaining HTML as a code block.
    card_html = f"""<article class="recommendation-card">{badge}
{image_block}
<div class="card-number">OPTION {idx + 1:02d}</div>
<h3 class="card-title">{name}</h3>
<p class="card-location">{area} <span>·</span> {cuisine}</p>
<div class="card-meta">
    <span>₹{price} / person</span>
    <span>{vibe} vibe</span>
</div>
<div class="card-section">
    <div class="card-label">WHY IT FITS</div>
    <ul>{reason_html}</ul>
</div>
<div class="card-section tradeoff-section">
    <div class="card-label">THE TRADE-OFF</div>
    <ul>{tradeoff_html}</ul>
</div>
{notes_block}
{link}
</article>"""
    st.markdown(card_html, unsafe_allow_html=True)

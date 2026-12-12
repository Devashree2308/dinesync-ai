from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from cards import inject_extra_css, render_pick, render_results_heading
from recommender import explain_with_gemini, score_group
from ui import inject_css, render_hero

load_dotenv()  # loads GEMINI_API_KEY from .env when running locally
DATA_PATH = Path(__file__).parent / "restaurants.csv"

st.set_page_config(
    page_title="Pune Decision Copilot | Where should we go?",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
inject_extra_css()


@st.cache_data(ttl=300)
def load_restaurants():
    """Load the curated restaurant CSV and normalize its columns."""
    df = pd.read_csv(DATA_PATH)
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].fillna("").astype(str)
    df["price_per_person"] = pd.to_numeric(df["price_per_person"], errors="coerce").fillna(999999)
    return df


restaurants = load_restaurants()

# Sidebar: only settings that apply to the whole group
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-mark">✳</div>
            <div>
                <div class="brand-name">Pune Decision<br>Copilot</div>
                <div class="brand-subtitle">A better plan starts here.</div>
            </div>
        </div>
        <div class="sidebar-rule"></div>
        <div class="eyebrow sidebar-eyebrow">YOUR PREFERENCES</div>
        """,
        unsafe_allow_html=True,
    )
    area = st.selectbox(
        "Preferred area",
        [
            "Any area", "Koregaon Park", "Kalyani Nagar", "Viman Nagar",
            "Baner", "Aundh", "FC Road / Deccan", "Kothrud", "Camp", "Hadapsar",
        ],
    )
    outing = st.selectbox("Type of outing", ["Any", "Full meal", "Coffee & cafe", "Dessert"])
    st.markdown(
        """
        <div class="sidebar-tip">
            <div class="tip-heading">✦ A little tip</div>
            <p>Mention the occasion, cuisine, distance, noise level, dietary needs, and anything you'd rather avoid.</p>
        </div>
        <div class="sidebar-footer">MADE FOR YOUR NEXT PUNE CATCH-UP</div>
        """,
        unsafe_allow_html=True,
    )

render_hero()

request = st.text_area(
    "Describe the plan in your own words",
    placeholder="4 friends, near FC Road, a birthday, somewhere quiet where we can talk.",
    height=100,
)
st.markdown(
    '<div class="input-hint">A few details go a long way — occasion, area, cuisine, or vibe. '
    "Budgets and diets come from the form below.</div>",
    unsafe_allow_html=True,
)

# Group preferences
st.markdown("### Let's find a place everyone can agree on")
st.caption("Each person can enter their own budget, diet, and preferred atmosphere.")

group_count = st.number_input(
    "How many people are deciding?", min_value=1, max_value=10, value=4, step=1, key="group_count"
)

group_profiles = []
for person_no in range(1, int(group_count) + 1):
    with st.expander(f"Person {person_no}'s preferences", expanded=(person_no == 1)):
        col1, col2 = st.columns(2)
        with col1:
            person_budget = st.number_input(
                "Budget per person (₹)", min_value=100, max_value=10000,
                value=400, step=50, key=f"person_budget_{person_no}",
            )
            person_diet = st.selectbox(
                "Dietary preference", ["No restriction", "Vegetarian required"],
                key=f"person_diet_{person_no}",
            )
        with col2:
            person_mood = st.selectbox(
                "Preferred atmosphere", ["Any", "Quiet", "Relaxed", "Lively"],
                key=f"person_mood_{person_no}",
            )
            person_priority = st.selectbox(
                "Main priority",
                ["No preference", "Affordable", "Good for groups", "Good for conversation"],
                key=f"person_priority_{person_no}",
            )
        group_profiles.append({
            "name": f"Person {person_no}",
            "budget": person_budget,
            "diet": person_diet,
            "mood": person_mood,
            "priority": person_priority,
        })

if st.button("✦  Find our top 3", type="primary", use_container_width=True):
    if not request.strip():
        st.warning("Add a sentence about your plan first.")
    else:
        with st.spinner("Finding a shortlist that fits everyone..."):
            picks, info = score_group(restaurants, request, area, group_profiles, outing)
            status = ""
            if picks:
                try:
                    summaries = explain_with_gemini(picks, request, group_profiles)
                    for pick in picks:
                        pick["summary"] = summaries.get(pick["name"], "")
                except Exception as error:
                    status = f"{type(error).__name__}: {error}"
        # Keep results across reruns (opening an expander no longer clears them).
        st.session_state["result"] = {"picks": picks, "info": info, "status": status}

result = st.session_state.get("result")
if result:
    picks, info = result["picks"], result["info"]
    if not picks:
        st.warning(
            "No suitable matches were found in this dataset. "
            "Try relaxing a constraint or adding more restaurants."
        )
    else:
        if info["area_relaxed"]:
            st.info(f"Nothing in the dataset matched “{info['area']}”, so these come from other areas.")
        if info["budget_relaxed"]:
            st.warning("Nothing fits everyone's budget. These are the closest options.")
        render_results_heading(len(picks))
        if result["status"]:
            st.caption(f"AI summary unavailable ({result['status']}). Showing the standard explanations.")
        cols = st.columns(len(picks), gap="medium")
        for idx, (col, pick) in enumerate(zip(cols, picks)):
            with col:
                render_pick(idx, pick)
        st.info(
            "Before heading out, verify today's opening hours, menu prices, "
            "reservation availability, and dietary requirements."
        )

with st.expander("Explore the current restaurant dataset"):
    st.dataframe(restaurants, use_container_width=True, hide_index=True)

st.markdown(
    '<div class="page-footer">PUNE DECISION COPILOT · A SMALL GUIDE FOR BETTER GROUP PLANS</div>',
    unsafe_allow_html=True,
)
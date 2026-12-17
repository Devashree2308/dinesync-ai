from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from cards import inject_extra_css, render_pick, render_results_heading
from recommender import recommend_with_gemini
from ui import inject_css, render_hero

load_dotenv()
DATA_PATH = Path(__file__).parent / "restaurants.csv"

st.set_page_config(
    page_title="DineSync | Pune group dining",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
inject_extra_css()


@st.cache_data(ttl=300)
def load_restaurants():
    """Load the curated restaurant catalogue and normalise its columns."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Could not find {DATA_PATH.name}. Keep restaurants.csv beside app.py."
        )

    df = pd.read_csv(DATA_PATH)
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].fillna("").astype(str)

    if "price_per_person" not in df.columns:
        raise ValueError("restaurants.csv must contain price_per_person.")

    df["price_per_person"] = pd.to_numeric(
        df["price_per_person"], errors="coerce"
    )
    return df


try:
    restaurants = load_restaurants()
except Exception as error:
    st.error(f"Could not load the restaurant dataset: {error}")
    st.stop()


with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-mark">✳</div>
            <div>
                <div class="brand-name">DineSync</div>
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
    outing = st.selectbox(
        "Type of outing", ["Any", "Full meal", "Coffee & cafe", "Dessert"]
    )
    st.markdown(
        """
        <div class="sidebar-tip">
            <div class="tip-heading">✦ A little tip</div>
            <p>Mention the occasion, cuisine, distance, noise level, dietary needs,
            and anything you'd rather avoid.</p>
        </div>
        <div class="sidebar-footer">POWERED BY GEMINI · PUNE</div>
        """,
        unsafe_allow_html=True,
    )


render_hero()

request = st.text_area(
    "Describe the plan in your own words",
    placeholder="5 friends, near FC Road, one vegetarian, around ₹600 each, somewhere quiet where we can talk.",
    height=100,
)
st.markdown(
    '<div class="input-hint">Describe the occasion, area, cuisine, budget, '
    'dietary needs, and atmosphere. Add individual preferences below.</div>',
    unsafe_allow_html=True,
)

st.markdown("### Let's find a place everyone can agree on")
st.caption("Gemini compares the restaurant catalogue against each person's preferences.")

group_count = st.number_input(
    "How many people are deciding?",
    min_value=1,
    max_value=10,
    value=4,
    step=1,
    key="group_count",
)

group_profiles = []
for person_no in range(1, int(group_count) + 1):
    with st.expander(
        f"Person {person_no}'s preferences",
        expanded=(person_no == 1),
    ):
        col1, col2 = st.columns(2)
        with col1:
            person_budget = st.number_input(
                "Budget per person (₹)",
                min_value=100,
                max_value=10000,
                value=600,
                step=50,
                key=f"person_budget_{person_no}",
            )
            person_diet = st.selectbox(
                "Dietary preference",
                ["No restriction", "Vegetarian required"],
                key=f"person_diet_{person_no}",
            )
        with col2:
            person_mood = st.selectbox(
                "Preferred atmosphere",
                ["Any", "Quiet", "Relaxed", "Lively"],
                key=f"person_mood_{person_no}",
            )
            person_priority = st.selectbox(
                "Main priority",
                [
                    "No preference", "Affordable",
                    "Good for groups", "Good for conversation",
                ],
                key=f"person_priority_{person_no}",
            )

        group_profiles.append({
            "name": f"Person {person_no}",
            "budget": int(person_budget),
            "diet": person_diet,
            "mood": person_mood,
            "priority": person_priority,
        })


if st.button("✦  Ask Gemini for our top 3", type="primary", use_container_width=True):
    if not request.strip():
        st.warning("Describe your group's plan first.")
    else:
        with st.spinner("Gemini is comparing the restaurants for your group..."):
            try:
                picks, metadata = recommend_with_gemini(
                    restaurants,
                    request,
                    area,
                    group_profiles,
                    outing,
                )
                st.session_state["dinesync_result"] = {
                    "picks": picks,
                    "metadata": metadata,
                    "error": None,
                }
            except Exception as error:
                st.session_state["dinesync_result"] = {
                    "picks": [],
                    "metadata": {},
                    "error": f"{type(error).__name__}: {error}",
                }


result = st.session_state.get("dinesync_result")
if result:
    if result.get("error"):
        st.error(
            "Gemini could not generate recommendations. "
            "No Python ranking fallback was used."
        )
        st.code(result["error"])
        st.caption(
            "Check your API key, model access, internet connection, and Gemini quota."
        )
    elif result.get("picks"):
        metadata = result.get("metadata", {})
        render_results_heading(len(result["picks"]))

        if metadata.get("overall_note"):
            st.info(metadata["overall_note"])

        st.caption(
            f"Recommendations ranked by Gemini · Model: {metadata.get('model', 'configured model')}"
        )

        for note in metadata.get("validation_notes", []):
            st.warning(note)

        cols = st.columns(len(result["picks"]), gap="medium")
        for idx, (col, pick) in enumerate(zip(cols, result["picks"])):
            with col:
                render_pick(idx, pick)

        st.info(
            "Restaurant facts such as names, prices, cuisine and links are taken "
            "from the CSV. Verify current menus, prices, opening hours and "
            "reservation availability before visiting."
        )
    else:
        st.warning("Gemini did not return any valid recommendations.")


with st.expander("Explore the restaurant catalogue"):
    st.caption(
        "This is a curated prototype dataset. Some prices, noise levels and "
        "restaurant notes are estimates and need independent verification."
    )
    st.dataframe(restaurants, use_container_width=True, hide_index=True)

st.markdown(
    '<div class="page-footer">DINESYNC · GROUP DINING, DECIDED WITH GEMINI</div>',
    unsafe_allow_html=True,
)

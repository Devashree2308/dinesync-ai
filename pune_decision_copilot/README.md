# DineSync — Gemini-powered group dining recommendations

DineSync helps a group compare Pune restaurants using individual budgets,
dietary requirements, atmosphere preferences, priorities, and a natural-language
description of the outing.

## What makes the recommendation

**Gemini performs the recommendation and ranking.** It reads the group's request
and the restaurant catalogue, compares trade-offs, selects up to three options,
and explains the ranking.

Python is used for data loading, prompt construction, output validation, and
restoring factual restaurant fields from the CSV. Python does not calculate a
recommendation score or silently rank restaurants if Gemini fails.

## Project files

- `app.py` — Streamlit interface and user inputs.
- `recommender.py` — Gemini prompt, recommendation call, JSON parsing, validation.
- `cards.py` — recommendation cards.
- `ui.py` — styling and hero section.
- `restaurants.csv` — curated restaurant catalogue.
- `requirements.txt` — Python dependencies.
- `.env.example` — example environment configuration.

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your own Gemini API key:

```text
GEMINI_API_KEY=your_actual_key
GEMINI_MODEL=gemini-3.8-flash
```

Then run:

```powershell
streamlit run app.py
```

If your account does not have access to the default model, set `GEMINI_MODEL`
to a model ID enabled for your Google AI Studio/API project.

## How the recommendation flow works

1. The user describes the outing and enters individual group preferences.
2. Python serializes the catalogue and preferences into a structured prompt.
3. Gemini compares the options, ranks up to three restaurants, and returns JSON.
4. Python validates that each selected restaurant exists in `restaurants.csv`.
5. Python rejects a recommendation if someone requires vegetarian food but the
   dataset does not confirm that venue as `yes`, `many`, or `fully vegetarian`.
6. Names, areas, cuisines, prices, notes, photos and links displayed in the cards
   are restored from the CSV, not trusted from the model response.
7. Gemini's order is preserved. Python does not re-score or re-rank the picks.

## Important limitations

- The CSV is a curated prototype dataset, not a live restaurant database.
- Prices, vegetarian labels, noise levels and notes may be estimates. Verify them.
- The app does not check live opening hours, menus, table availability or bookings.
- Gemini reasoning can still be imperfect. Validate recommendations with real
  scenarios and user feedback before presenting the system as production-ready.
- If Gemini fails, the app displays an error. It does not pretend that Python
  generated AI recommendations.

## Keep secrets safe

Never commit `.env`, API keys, or Streamlit secrets. The `.gitignore` should
contain `.env` and `.streamlit/secrets.toml`.

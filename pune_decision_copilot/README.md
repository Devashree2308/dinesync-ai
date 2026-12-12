# Pune "Where Should We Go?" Decision Copilot

A small Streamlit prototype that ranks a curated list of Pune restaurants against a group's dining preferences and explains the fit and trade-offs.

## Current version
- Natural-language request input
- Quick preferences for budget, area, vegetarian options, and quietness
- Transparent rule-based ranking (no API key required)
- Three recommendation cards with reasons and trade-offs
- CSV dataset that you can curate

## Important limitation
The included CSV contains **illustrative sample rows**, not verified restaurant recommendations. Replace them with real venues and verify prices, menus, dietary suitability, opening hours, noise levels, and map links before testing with friends. The app does not check live availability.

## Run locally (Windows)
1. Install Python 3.11+ and VS Code.
2. Open this folder in VS Code.
3. In Terminal > New Terminal, run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   streamlit run app.py
   ```

4. The app should open in your browser, usually at `http://localhost:8501`.

If PowerShell blocks environment activation, open Command Prompt in VS Code and run:

   ```bat
   py -m venv .venv
   .venv\Scripts\activate.bat
   python -m pip install -r requirements.txt
   streamlit run app.py
   ```

## Dataset columns
- `name`: restaurant name
- `area`: Pune area/neighbourhood
- `cuisine`: cuisine or food style
- `price_per_person`: approximate expected spend in INR
- `vegetarian_options`: use `yes`, `many`, `fully vegetarian`, or `limited`
- `noise_level`: use `quiet`, `moderate`, or `lively`
- `good_for`: pipe-separated tags, e.g. `groups|coffee|talk`
- `website_or_maps`: a verified public restaurant or map URL
- `notes`: short, verified caveat or useful detail

## Next steps
1. Replace all sample rows with 30–40 restaurants you know.
2. Validate 10–15 real requests from friends.
3. Log whether the top three respected hard constraints.
4. Add an LLM layer after the data and baseline ranking are reliable.
5. Deploy to Streamlit Community Cloud and keep secrets out of Git.

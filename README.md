# 🌍 Travel Planner v3

Live Google Flights and Google Hotels prices, a plan built around your preferences, and chat follow-ups.
It is built with Streamlit and Gemini, and runs on your laptop or as a password-protected link for family and friends.

## What changed from v2
| | v2 | v3 |
|---|---|---|
| Prices | AI guesses | **Live** flights and hotels (Google, via SerpApi), labelled live |
| After the plan | – | **Chat follow-ups** (cheaper hotel? visa? 2-day itinerary?) |
| About you | – | **Preferences** sidebar: home city, passport, currency (₹/€/$), budget, class, stops, diet, airlines, style. You can save and load them as a file |
| Sharing | Key in code | **Keys in secrets**, **password** gate |
| Output | Screen only | Live price tables, Google Flights link, **download plan** (Markdown) |

If there is no SerpApi key, the app still works and shows prices as clearly marked AI estimates.

## 1. Keys you need (≈10 min)
1. **Gemini**: create a **new** key at https://aistudio.google.com/apikey and delete the old ones that were written into v1/v2.
2. **SerpApi**: sign up at https://serpapi.com. The free plan gives 250 searches a month. Each trip plan uses 2 searches (flights + hotels), so that is about 125 plans a month. Repeat searches within an hour are cached and free.
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste the keys in, along with a password of your choice.

## 2. Run on your laptop
```bash
cd "AI Projects/TRAVEL_AGENT_BOT/v3"
pip install -r requirements.txt
streamlit run app.py
```

## 3. Share with family and friends (free, ≈15 min)
1. Create a **private** GitHub repo and upload `app.py`, `requirements.txt` and `.gitignore`. Do **not** upload `secrets.toml`.
2. Go to https://share.streamlit.io, choose **New app**, pick the repo, set the main file to `app.py`, and click **Deploy**.
3. In the app's **Settings → Secrets**, paste the three lines from your `secrets.toml`.
4. Share the link, for example `your-trip-planner.streamlit.app`, together with the password.

## Good to know
- Prices are live at the time of the search, but airlines and hotels change them. Book from the Google Flights link or the hotel site.
- Flight prices are round-trip totals for the number of travellers you set. Hotel prices are per room.
- Airport codes are filled in automatically. Set them yourself under "Airport codes" for cities with several airports (London LHR/LGW, Delhi DEL, Amritsar ATQ for Jalandhar…).
- What you type is sent to Google (Gemini) and SerpApi. Don't enter passport numbers or payment details.
- Everyone with the link uses your keys. If usage grows, set a usage limit in Google AI Studio and keep the password private.

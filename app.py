# ─────────────────────────────────────────────────────────────────────────────
# 🌍 Personal Travel Agent — v3.1
# Streamlit + Google Gemini + live Google Flights / Google Hotels prices (SerpApi)
#
#   • City dropdowns with type-to-search (cities.py) – airport codes come with the city
#   • Popular-trip shortcuts and a swap button
#   • Summary bar: cheapest flight, hotel from / night, ≈ trip total
#   • Flight cards (airline logo, times, stops, duration, best / cheapest / fastest badges)
#   • Hotel cards (photo, stars, rating, per night, total, website)
#   • Chat follow-ups, preferences sidebar, password gate, keys in secrets
# Written for Streamlit 1.30+ (no newer-only options).
# ─────────────────────────────────────────────────────────────────────────────

import json
import time
import html
import re
import datetime as dt

import requests
import streamlit as st
from google import genai
from google.genai import types

from cities import CITIES, LABELS, OTHER, parse

st.set_page_config(page_title="AI Travel Planner", page_icon="🌍", layout="wide")

# ── Settings ─────────────────────────────────────────────────────────────────
MODEL_CANDIDATES = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-2.5-flash-lite", "gemini-3.5-flash"]
SERPAPI_URL = "https://serpapi.com/search"
CURRENCIES = ["INR", "EUR", "USD", "GBP", "AED", "SGD"]
SYMBOL = {"INR": "₹", "EUR": "€", "USD": "$", "GBP": "£", "AED": "AED ", "SGD": "S$"}


def secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


GEMINI_KEY = secret("GEMINI_API_KEY")
SERPAPI_KEY = secret("SERPAPI_API_KEY")
APP_PASSWORD = secret("APP_PASSWORD")

# ── Styling ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
  .stApp { background: linear-gradient(160deg, #e8f0fe 0%, #f3f6ff 45%, #ffffff 100%); }
  .block-container { padding-top: 1.2rem; max-width: 1200px; }

  .hero { border-radius: 22px; padding: 30px 34px; margin-bottom: 18px; color: #fff;
          background: linear-gradient(120deg, #1a56db 0%, #3b82f6 55%, #60a5fa 100%);
          box-shadow: 0 10px 30px rgba(26,86,219,.25); }
  .hero h1 { font-family: 'Playfair Display', serif; font-size: 42px; margin: 0; color: #fff; }
  .hero p  { margin: 6px 0 0; font-size: 16px; opacity: .92; }

  .stat { background:#fff; border-radius:16px; padding:16px 18px; box-shadow:0 2px 14px rgba(15,23,42,.06); }
  .stat .lbl { color:#6b7280; font-size:12px; font-weight:600; letter-spacing:.06em; text-transform:uppercase; }
  .stat .val { color:#111827; font-size:26px; font-weight:700; margin-top:2px; }
  .stat .sub { color:#6b7280; font-size:13px; }

  .card { background:#fff; border-radius:16px; padding:16px 18px; margin-bottom:12px;
          box-shadow:0 2px 14px rgba(15,23,42,.06); border:1px solid #eef2f7; }
  .card:hover { box-shadow:0 6px 22px rgba(26,86,219,.14); }
  .fl { display:flex; align-items:center; gap:16px; }
  .fl img.logo { width:36px; height:36px; object-fit:contain; }
  .fl .air { font-weight:600; color:#111827; }
  .fl .num { color:#9ca3af; font-size:12px; }
  .fl .times { font-size:20px; font-weight:700; color:#111827; white-space:nowrap; }
  .fl .route { color:#6b7280; font-size:13px; }
  .fl .price { margin-left:auto; text-align:right; }
  .fl .price b { font-size:22px; color:#1a56db; }
  .badge { display:inline-block; font-size:11px; font-weight:700; padding:3px 9px; border-radius:20px; margin-right:6px; }
  .b-best { background:#dbeafe; color:#1e40af; } .b-cheap { background:#dcfce7; color:#166534; }
  .b-fast { background:#f3e8ff; color:#6b21a8; } .b-stop { background:#f1f5f9; color:#334155; }

  .hotel { display:flex; gap:14px; }
  .hotel img { width:120px; height:92px; object-fit:cover; border-radius:12px; flex-shrink:0; }
  .hotel .nm { font-weight:700; color:#111827; font-size:16px; }
  .hotel .meta { color:#6b7280; font-size:13px; margin:2px 0 6px; }
  .hotel .pr b { font-size:20px; color:#1a56db; }
  .hotel a { font-size:13px; color:#1a56db; text-decoration:none; font-weight:600; }
  .tag { display:inline-block; font-size:12px; font-weight:600; padding:3px 10px; border-radius:12px; }
  .live { background:#dcfce7; color:#166534; } .est { background:#fef3c7; color:#92400e; }
  div.stButton > button { border-radius: 12px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


def card_html(s):
    """Flatten HTML to one line so Markdown never turns indented lines into code blocks."""
    return re.sub(r"\n\s*", " ", s)


def hero(sub):
    st.markdown(f"<div class='hero'><h1>🌍 Travel Planner</h1><p>{sub}</p></div>", unsafe_allow_html=True)


# ── 1. Password gate ─────────────────────────────────────────────────────────
if APP_PASSWORD and not st.session_state.get("auth_ok"):
    hero("Family & friends edition")
    pw = st.text_input("Password", type="password")
    if pw:
        if pw == APP_PASSWORD:
            st.session_state.auth_ok = True
            st.rerun()
        st.error("Wrong password.")
    st.stop()

if not GEMINI_KEY:
    st.error("GEMINI_API_KEY is missing. Add it to .streamlit/secrets.toml (see README).")
    st.stop()


# ── 2. Gemini ────────────────────────────────────────────────────────────────
@st.cache_resource
def gemini_client(key):
    return genai.Client(api_key=key)


client = gemini_client(GEMINI_KEY)


@st.cache_resource
def pick_model(key, wanted):
    """Use GEMINI_MODEL from secrets if set, else the first candidate this key can use."""
    if wanted:
        return wanted
    try:
        names = {m.name.split("/")[-1] for m in gemini_client(key).models.list()}
        for m in MODEL_CANDIDATES:
            if m in names:
                return m
    except Exception:
        pass
    return MODEL_CANDIDATES[0]


MODEL = pick_model(GEMINI_KEY, secret("GEMINI_MODEL"))

SYSTEM_PROMPT = """You are an expert personal travel agent who plans like a knowledgeable friend.

You may receive LIVE PRICE DATA (real Google Flights / Google Hotels results fetched minutes ago).
The traveller already sees the live flight and hotel lists as cards next to your answer, so:
- Do NOT repeat the full lists. Recommend the 1–2 best flights and 2–3 best hotels from them, by name, with price and why.
- Anything not in the live data (trains, activities, other hotels) is an estimate – label it "≈".
- Never invent a flight number or a price you were not given. Use the traveller's currency.

Always respect the TRAVELLER PREFERENCES (budget, diet, airlines, style, needs).

First plan of a trip – sections:
✈️ FLIGHTS – the pick(s) and why; best time to book.
🏨 WHERE TO STAY – 2–3 safe, well-connected areas; hotel picks.
🗺️ DAY BY DAY – a short plan per day (morning / afternoon / evening), matched to the travel style.
🍽️ FOOD – places and dishes that fit the diet.
🧾 PRACTICAL – visa for the traveller's passport, local transport, money, weather for those dates.
💰 BUDGET – flight + hotel (live) + ≈ daily spend = ≈ total.

Follow-ups: answer briefly and directly, same trip context.
Tone: warm, expert, concise. Headings and bullets. Emojis sparingly."""


def new_chat(model=None, history=None):
    return client.chats.create(model=model or MODEL, history=history or [], config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT, temperature=0.6))


def busy(e):
    t = str(e)
    return any(k in t for k in ("503", "UNAVAILABLE", "overloaded", "high demand", "429", "RESOURCE_EXHAUSTED"))


def ask(text):
    """Send to Gemini. If the model is busy (503/429): wait and retry, then switch to a backup model
    with the same conversation, so the user rarely sees an error."""
    for wait in (0, 2, 5):
        time.sleep(wait)
        try:
            reply = ss.chat.send_message(text).text
            ss.turns += [("user", text), ("model", reply)]
            return reply
        except Exception as e:
            if not busy(e):
                raise
    history = [types.Content(role=r, parts=[types.Part(text=t)]) for r, t in ss.turns]
    for backup in [m for m in MODEL_CANDIDATES if m != MODEL]:
        try:
            ss.chat = new_chat(backup, history)
            reply = ss.chat.send_message(text).text
            ss.turns += [("user", text), ("model", reply)]
            ss.model_used = backup
            return reply
        except Exception as e:
            if not busy(e) and "NOT_FOUND" not in str(e) and "404" not in str(e):
                raise
    raise RuntimeError("Gemini is busy right now – please try again in a minute.")


# ── 3. Session state ─────────────────────────────────────────────────────────
DEFAULT_PREFS = {"home_city": "New Delhi, India", "passport": "Indian", "currency": "INR", "budget": "Mid-range",
                 "travellers": 1, "travel_class": "Economy", "max_stops": "Any", "diet": "", "airlines": "",
                 "style": [], "notes": ""}
ss = st.session_state
ss.setdefault("prefs", DEFAULT_PREFS.copy())
ss.setdefault("messages", [])
ss.setdefault("chat", None)
ss.setdefault("live", None)
ss.setdefault("trip", None)
ss.setdefault("turns", [])          # full conversation sent to Gemini (for switching to a backup model)
ss.setdefault("model_used", None)


def label_for(city):
    code = CITIES.get(city)
    return f"{city}  ·  {code}" if code else None


ss.setdefault("from_box", label_for(ss.prefs["home_city"]) or LABELS[0])
ss.setdefault("to_box", None)


def swap_cities():
    ss.from_box, ss.to_box = ss.to_box, ss.from_box


def set_dest(city):
    ss.to_box = label_for(city)

# ── 4. Sidebar: preferences ──────────────────────────────────────────────────
CLASSES = ["Economy", "Premium economy", "Business", "First"]
STOPS = ["Any", "Non-stop only", "1 stop or fewer"]
with st.sidebar:
    st.markdown("### 🧳 My preferences")
    p = ss.prefs
    home_opts = sorted(CITIES)
    p["home_city"] = st.selectbox("Home city", home_opts,
                                  home_opts.index(p["home_city"]) if p["home_city"] in home_opts else 0)
    p["passport"] = st.text_input("Passport (for visa tips)", p["passport"])
    c1, c2 = st.columns(2)
    p["currency"] = c1.selectbox("Currency", CURRENCIES, CURRENCIES.index(p["currency"]))
    p["travellers"] = c2.number_input("Travellers", 1, 9, int(p["travellers"]))
    p["budget"] = st.select_slider("Budget", ["Budget", "Mid-range", "Comfort", "Luxury"], p["budget"])
    p["travel_class"] = st.selectbox("Flight class", CLASSES, CLASSES.index(p["travel_class"]))
    p["max_stops"] = st.selectbox("Stops", STOPS, STOPS.index(p["max_stops"]))
    p["diet"] = st.text_input("Food / diet", p["diet"], placeholder="e.g. vegetarian, no beef")
    p["airlines"] = st.text_input("Preferred airlines / loyalty", p["airlines"], placeholder="e.g. Air India, Star Alliance")
    p["style"] = st.multiselect("Travel style", ["Culture & history", "Food", "Nature", "Shopping", "Nightlife",
                                                  "Relaxed pace", "Family / kids", "Business trip"], p["style"])
    p["notes"] = st.text_area("Anything else", p["notes"], placeholder="e.g. avoid long walks", height=70)
    with st.expander("💾 Save / load preferences"):
        st.download_button("Download my preferences", json.dumps(p, indent=2), "travel_prefs.json", "application/json")
        up = st.file_uploader("Load a saved file", type="json")
        if up is not None and st.button("Load"):
            ss.prefs = {**DEFAULT_PREFS, **json.load(up)}
            st.rerun()
    st.caption(("🟢 Live prices on" if SERPAPI_KEY else "🟡 Live prices off – add SERPAPI_API_KEY") + f" · {ss.get('model_used') or MODEL}")

cur = SYMBOL.get(ss.prefs["currency"], "")


def money(v):
    if v is None:
        return "–"
    if ss.prefs["currency"] == "INR":                     # Indian grouping: 1,23,456
        s = f"{int(round(v))}"
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        return "₹" + ",".join(parts + [tail]) if parts else "₹" + tail
    return f"{cur}{v:,.0f}"


def prefs_text(p):
    return (f"Home: {p['home_city']} · Passport: {p['passport']} · Currency: {p['currency']} · "
            f"Travellers: {p['travellers']} · Budget: {p['budget']} · Class: {p['travel_class']} · "
            f"Stops: {p['max_stops']} · Diet: {p['diet'] or '-'} · Airlines: {p['airlines'] or '-'} · "
            f"Style: {', '.join(p['style']) or '-'} · Notes: {p['notes'] or '-'}")


# ── 5. Live data ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def airport_code(city, key):
    c = genai.Client(api_key=key)
    r = c.models.generate_content(model=MODEL, contents=f"Main international airport IATA code for {city}. "
                                  'Reply JSON only: {"code": "XXX"}',
                                  config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0))
    return json.loads(r.text)["code"].upper()[:3]


@st.cache_data(ttl=3600, show_spinner=False)
def serpapi(params, key):
    r = requests.get(SERPAPI_URL, params={**params, "api_key": key}, timeout=40)
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data


def hhmm(t):
    return t[-5:] if t else ""


def get_flights(dep, arr, out_date, ret_date, p):
    base = {"engine": "google_flights", "departure_id": dep, "arrival_id": arr,
            "outbound_date": out_date.isoformat(), "return_date": ret_date.isoformat(), "type": 1,
            "currency": p["currency"], "adults": p["travellers"], "hl": "en", "gl": "in"}
    filters = {}
    if p["travel_class"] != "Economy":
        filters["travel_class"] = CLASSES.index(p["travel_class"]) + 1
    if p["max_stops"] != "Any":
        filters["stops"] = STOPS.index(p["max_stops"])
    # Google Flights sometimes returns nothing on the first try – retry once with deep search
    # (slower but mirrors the browser). Costs one extra search only when the first one is empty.
    try:
        data = serpapi({**base, **filters}, SERPAPI_KEY)
    except RuntimeError as e:
        if "hasn't returned any results" not in str(e):
            raise
        data = serpapi({**base, **filters, "deep_search": "true"}, SERPAPI_KEY)
    best = data.get("best_flights") or []
    out = []
    for i, opt in enumerate(best + (data.get("other_flights") or [])):
        legs = opt.get("flights") or []
        if not legs or not opt.get("price"):
            continue
        out.append({
            "price": opt["price"], "minutes": opt.get("total_duration", 0), "best": i < len(best),
            "airlines": " + ".join(dict.fromkeys(l.get("airline", "?") for l in legs)),
            "logo": opt.get("airline_logo") or legs[0].get("airline_logo", ""),
            "dep": hhmm(legs[0]["departure_airport"].get("time")), "arr": hhmm(legs[-1]["arrival_airport"].get("time")),
            "next_day": legs[-1]["arrival_airport"].get("time", "")[:10] != legs[0]["departure_airport"].get("time", "")[:10],
            "route": " → ".join([legs[0]["departure_airport"]["id"]] + [l["arrival_airport"]["id"] for l in legs]),
            "stops": len(legs) - 1, "numbers": ", ".join(l.get("flight_number", "") for l in legs),
            "layovers": ", ".join(f"{l.get('id', '')} {l.get('duration', 0) // 60}h{l.get('duration', 0) % 60:02d}"
                                  for l in opt.get("layovers") or []),
        })
    out.sort(key=lambda f: f["price"])
    return out[:8], data.get("search_metadata", {}).get("google_flights_url")


def get_hotels(destination, check_in, check_out, p):
    data = serpapi({"engine": "google_hotels", "q": f"hotels in {destination}",
                    "check_in_date": check_in.isoformat(), "check_out_date": check_out.isoformat(),
                    "adults": max(1, min(p["travellers"], 4)), "currency": p["currency"], "hl": "en",
                    "sort_by": 8 if p["budget"] in ("Comfort", "Luxury") else 3}, SERPAPI_KEY)
    out = []
    for h in data.get("properties") or []:
        rate = (h.get("rate_per_night") or {}).get("extracted_lowest")
        if rate is None:
            continue
        imgs = h.get("images") or []
        out.append({"name": h.get("name"), "night": rate, "total": (h.get("total_rate") or {}).get("extracted_lowest"),
                    "rating": h.get("overall_rating"), "reviews": h.get("reviews"),
                    "class": h.get("extracted_hotel_class") or h.get("hotel_class", ""),
                    "img": imgs[0].get("thumbnail", "") if imgs else "", "link": h.get("link", "")})
    return out[:10]


# ── 6. Trip picker ───────────────────────────────────────────────────────────
hero("Live flight & hotel prices · a plan made for you · ask anything after")

POPULAR = [("🇩🇪 Munich", "Munich, Germany"), ("🇦🇪 Dubai", "Dubai, UAE"), ("🇸🇬 Singapore", "Singapore, Singapore"),
           ("🇹🇭 Bangkok", "Bangkok, Thailand"), ("🇬🇧 London", "London, UK"), ("🇯🇵 Tokyo", "Tokyo, Japan")]
st.caption("Popular trips")
pc = st.columns(len(POPULAR))
for col, (lab, city) in zip(pc, POPULAR):
    col.button(lab, key=f"pop_{city}", on_click=set_dest, args=(city,))

opts = LABELS + [OTHER]
with st.container(border=True):
    c1, cs, c2, c3, c4 = st.columns([4, 0.9, 4, 2.2, 2.2])
    from_sel = c1.selectbox("From 📍", opts, index=None, placeholder="Type a city…", key="from_box")
    cs.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    cs.button("⇄", help="Swap", on_click=swap_cities)
    to_sel = c2.selectbox("To 🌍", opts, index=None, placeholder="Type a city… e.g. Munich", key="to_box")
    today = dt.date.today()
    depart = c3.date_input("Depart 🗓️", today + dt.timedelta(days=30), min_value=today)
    ret = c4.date_input("Return 🗓️", depart + dt.timedelta(days=7), min_value=depart + dt.timedelta(days=1))

    other_from = other_to = ""
    if from_sel == OTHER or to_sel == OTHER:
        o1, o2 = st.columns(2)
        if from_sel == OTHER:
            other_from = o1.text_input("From city", placeholder="e.g. Ludhiana, India")
        if to_sel == OTHER:
            other_to = o2.text_input("To city", placeholder="e.g. Hallstatt, Austria")

    nights = (ret - depart).days
    st.caption(f"🌙 {nights} night{'s' if nights != 1 else ''} · {ss.prefs['travellers']} traveller(s) · "
               f"{ss.prefs['travel_class']} · {ss.prefs['budget']}")
    go = st.button("🌍  Plan my trip", type="primary", use_container_width=True)


def resolve(sel, typed):
    if sel == OTHER:
        return (typed.strip(), airport_code(typed.strip(), GEMINI_KEY)) if typed.strip() else (None, None)
    return parse(sel) if sel else (None, None)


if go:
    try:
        origin, dep = resolve(from_sel, other_from)
        destination, arr = resolve(to_sel, other_to)
    except Exception as e:
        origin = destination = None
        st.error(f"Couldn't find the airport: {e}")
    if not origin or not destination:
        st.warning("Please choose both cities.")
    elif dep == arr:
        st.warning("From and To are the same.")
    else:
        p = ss.prefs
        live = {"flights": [], "hotels": [], "errors": [], "url": None}
        if SERPAPI_KEY:
            with st.status("Finding live prices…", expanded=False) as status:
                st.write(f"✈️ Flights {dep} → {arr}")
                try:
                    live["flights"], live["url"] = get_flights(dep, arr, depart, ret, p)
                except Exception as e:
                    live["errors"].append(f"Flights: {e}")
                st.write(f"🏨 Hotels in {destination}")
                try:
                    live["hotels"] = get_hotels(destination, depart, ret, p)
                except Exception as e:
                    live["errors"].append(f"Hotels: {e}")
                status.update(label="Live prices found", state="complete")
        ss.live = live
        ss.trip = {"origin": origin, "destination": destination, "dep": dep, "arr": arr,
                   "depart": depart, "ret": ret, "nights": nights}

        live_txt = []
        if live["flights"]:
            live_txt.append("LIVE FLIGHTS (round trip, total for all travellers):\n" + json.dumps(
                [{k: f[k] for k in ("price", "airlines", "route", "dep", "arr", "stops", "minutes", "numbers", "layovers")}
                 for f in live["flights"]], ensure_ascii=False))
        if live["hotels"]:
            live_txt.append("LIVE HOTELS (per night / total stay):\n" + json.dumps(
                [{k: h[k] for k in ("name", "night", "total", "rating", "class")} for h in live["hotels"]], ensure_ascii=False))
        prompt = (f"Plan this trip.\nFROM: {origin} ({dep})\nTO: {destination} ({arr})\n"
                  f"DATES: {depart:%a %d %b %Y} → {ret:%a %d %b %Y} ({nights} nights)\n"
                  f"TRAVELLER PREFERENCES: {prefs_text(p)}\nFetched: {dt.datetime.now():%d %b %Y %H:%M}\n\n"
                  + ("\n\n".join(live_txt) if live_txt else "NO LIVE PRICE DATA – give estimates marked ≈."))
        ss.chat = new_chat()
        ss.messages, ss.turns, ss.model_used = [], [], None
        with st.spinner("🌍 Your travel agent is planning…"):
            try:
                reply = ask(prompt)
            except Exception as e:
                reply = f"⚠️ Gemini error: {e}"
        ss.messages.append({"role": "assistant", "content": reply})

# ── 7. Results ───────────────────────────────────────────────────────────────
trip, live = ss.trip, ss.live
if trip:
    fl, ho = (live or {}).get("flights", []), (live or {}).get("hotels", [])
    cheapest = min((f["price"] for f in fl), default=None)
    hotel_from = min((h["night"] for h in ho), default=None)
    total = (cheapest or 0) + (hotel_from or 0) * trip["nights"] if (cheapest or hotel_from) else None

    st.markdown(f"#### {trip['origin']} → {trip['destination']}  "
                f"<span style='color:#6b7280;font-size:15px;font-weight:500'>· {trip['depart']:%d %b} – {trip['ret']:%d %b %Y} "
                f"· {trip['nights']} nights</span>", unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    for col, lbl, val, sub in ((s1, "Cheapest flight", money(cheapest), "return, all travellers"),
                               (s2, "Hotels from", money(hotel_from), "per night"),
                               (s3, "Flight + hotel", money(total), f"cheapest options, {trip['nights']} nights")):
        col.markdown(f"<div class='stat'><div class='lbl'>{lbl}</div><div class='val'>{val}</div>"
                     f"<div class='sub'>{sub}</div></div>", unsafe_allow_html=True)
    st.markdown("<span class='tag live'>LIVE PRICES – can change at booking</span>" if (fl or ho) else
                "<span class='tag est'>ESTIMATES – live prices are off</span>", unsafe_allow_html=True)

    tab_plan, tab_fl, tab_ho = st.tabs(["🗺️  Your plan", f"✈️  Flights ({len(fl)})", f"🏨  Hotels ({len(ho)})"])

    with tab_fl:
        if fl:
            fastest = min(f["minutes"] for f in fl)
            for f in fl:
                badges = ""
                if f["best"]:
                    badges += "<span class='badge b-best'>BEST</span>"
                if f["price"] == cheapest:
                    badges += "<span class='badge b-cheap'>CHEAPEST</span>"
                if f["minutes"] == fastest:
                    badges += "<span class='badge b-fast'>FASTEST</span>"
                stop = "Non-stop" if f["stops"] == 0 else f"{f['stops']} stop{'s' if f['stops'] > 1 else ''}"
                logo = f"<img class='logo' src='{html.escape(f['logo'])}'>" if f["logo"] else "✈️"
                st.markdown(card_html(f"""<div class='card'><div class='fl'>{logo}
                  <div><div class='air'>{html.escape(f['airlines'])}</div><div class='num'>{html.escape(f['numbers'])}</div></div>
                  <div style='margin-left:18px'><div class='times'>{f['dep']} → {f['arr']}{' <sup>+1</sup>' if f['next_day'] else ''}</div>
                    <div class='route'>{f['route']} · {f['minutes'] // 60}h {f['minutes'] % 60:02d}m
                    {(' · via ' + html.escape(f['layovers'])) if f['layovers'] else ''}</div></div>
                  <div class='price'><b>{money(f['price'])}</b><br><span class='badge b-stop'>{stop}</span>{badges}</div>
                </div></div>"""), unsafe_allow_html=True)
            if live.get("url"):
                st.link_button("Book on Google Flights ↗", live["url"])
        else:
            st.info("No live flights for these airports and dates. Try a nearby bigger airport or other dates.")

    with tab_ho:
        if ho:
            hc = st.columns(2)
            for i, h in enumerate(ho):
                stars = f"{'★' * int(h['class'])} · " if isinstance(h["class"], int) else ""
                rating = f"⭐ {h['rating']} ({h['reviews']:,} reviews)" if h["rating"] and h["reviews"] else ""
                img = f"<img src='{html.escape(h['img'])}'>" if h["img"] else ""
                link = f"<a href='{html.escape(h['link'])}' target='_blank'>Website ↗</a>" if h["link"] else ""
                hc[i % 2].markdown(card_html(f"""<div class='card'><div class='hotel'>{img}<div>
                    <div class='nm'>{html.escape(h['name'] or '')}</div><div class='meta'>{stars}{rating}</div>
                    <div class='pr'><b>{money(h['night'])}</b> / night{(' · ' + money(h['total']) + ' total') if h['total'] else ''}</div>{link}
                  </div></div></div>"""), unsafe_allow_html=True)
        else:
            st.info("No live hotels found.")

    with tab_plan:
        for m in ss.messages:
            with st.chat_message(m["role"], avatar="🧳" if m["role"] == "user" else "🌍"):
                st.markdown(m["content"])
        st.caption("Ask a follow-up in the box at the bottom.")

    for err in (live or {}).get("errors", []):
        st.caption(f"⚠️ {err}")

# ── 8. Follow-ups ────────────────────────────────────────────────────────────
if ss.chat is not None:
    q = st.chat_input("Ask a follow-up – cheaper hotel near the old town? visa documents? rainy-day ideas?")
    if q:
        ss.messages.append({"role": "user", "content": q})
        with st.spinner("Thinking…"):
            try:
                a = ask(q)
            except Exception as e:
                a = f"⚠️ Gemini error: {e}"
        ss.messages.append({"role": "assistant", "content": a})
        st.rerun()

    with st.sidebar:
        st.divider()
        plan_md = "\n\n".join(f"**{'You' if m['role'] == 'user' else 'Travel agent'}:**\n\n{m['content']}" for m in ss.messages)
        st.download_button("⬇️ Download plan", plan_md, "travel_plan.md", "text/markdown")
else:
    st.markdown("<div style='text-align:center;color:#6b7280;margin-top:30px'>Pick where you're going above – "
                "or tap a popular trip – then <b>Plan my trip</b>.</div>", unsafe_allow_html=True)

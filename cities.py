# City list for the From / To dropdowns: "City, Country" -> main airport IATA code.
# Type in the dropdown to search. Add your own lines anytime.

CITIES = {
    # ── India ──
    "Amritsar, India": "ATQ", "Chandigarh, India": "IXC", "New Delhi, India": "DEL", "Mumbai, India": "BOM",
    "Bengaluru, India": "BLR", "Chennai, India": "MAA", "Hyderabad, India": "HYD", "Kolkata, India": "CCU",
    "Pune, India": "PNQ", "Ahmedabad, India": "AMD", "Goa, India": "GOX", "Jaipur, India": "JAI",
    "Kochi, India": "COK", "Udaipur, India": "UDR", "Varanasi, India": "VNS", "Srinagar, India": "SXR",
    "Leh, India": "IXL", "Dehradun, India": "DED", "Lucknow, India": "LKO", "Bhubaneswar, India": "BBI",
    "Guwahati, India": "GAU", "Thiruvananthapuram, India": "TRV", "Port Blair, India": "IXZ",
    "Dharamshala, India": "DHM", "Indore, India": "IDR", "Coimbatore, India": "CJB",
    # ── Europe ──
    "Munich, Germany": "MUC", "Frankfurt, Germany": "FRA", "Berlin, Germany": "BER", "Düsseldorf, Germany": "DUS",
    "Cologne, Germany": "CGN", "Dortmund, Germany": "DTM", "Hamburg, Germany": "HAM", "Stuttgart, Germany": "STR",
    "Paris, France": "CDG", "Nice, France": "NCE", "Lyon, France": "LYS", "London, UK": "LHR",
    "Manchester, UK": "MAN", "Birmingham, UK": "BHX", "Edinburgh, UK": "EDI", "Amsterdam, Netherlands": "AMS",
    "Brussels, Belgium": "BRU", "Zurich, Switzerland": "ZRH", "Geneva, Switzerland": "GVA", "Vienna, Austria": "VIE",
    "Salzburg, Austria": "SZG", "Prague, Czech Republic": "PRG", "Budapest, Hungary": "BUD", "Warsaw, Poland": "WAW",
    "Krakow, Poland": "KRK", "Rome, Italy": "FCO", "Milan, Italy": "MXP", "Venice, Italy": "VCE",
    "Florence, Italy": "FLR", "Naples, Italy": "NAP", "Madrid, Spain": "MAD", "Barcelona, Spain": "BCN",
    "Seville, Spain": "SVQ", "Malaga, Spain": "AGP", "Lisbon, Portugal": "LIS", "Porto, Portugal": "OPO",
    "Athens, Greece": "ATH", "Santorini, Greece": "JTR", "Istanbul, Turkey": "IST", "Antalya, Turkey": "AYT",
    "Copenhagen, Denmark": "CPH", "Stockholm, Sweden": "ARN", "Oslo, Norway": "OSL", "Helsinki, Finland": "HEL",
    "Reykjavik, Iceland": "KEF", "Dublin, Ireland": "DUB", "Dubrovnik, Croatia": "DBV", "Split, Croatia": "SPU",
    "Moscow, Russia": "SVO", "Tbilisi, Georgia": "TBS", "Baku, Azerbaijan": "GYD", "Almaty, Kazakhstan": "ALA",
    "Tashkent, Uzbekistan": "TAS",
    # ── Middle East & Africa ──
    "Dubai, UAE": "DXB", "Abu Dhabi, UAE": "AUH", "Doha, Qatar": "DOH", "Muscat, Oman": "MCT",
    "Riyadh, Saudi Arabia": "RUH", "Jeddah, Saudi Arabia": "JED", "Bahrain, Bahrain": "BAH", "Kuwait City, Kuwait": "KWI",
    "Amman, Jordan": "AMM", "Tel Aviv, Israel": "TLV", "Cairo, Egypt": "CAI", "Marrakech, Morocco": "RAK",
    "Nairobi, Kenya": "NBO", "Cape Town, South Africa": "CPT", "Johannesburg, South Africa": "JNB",
    "Zanzibar, Tanzania": "ZNZ", "Mauritius, Mauritius": "MRU", "Seychelles, Seychelles": "SEZ",
    # ── Asia ──
    "Singapore, Singapore": "SIN", "Bangkok, Thailand": "BKK", "Phuket, Thailand": "HKT", "Krabi, Thailand": "KBV",
    "Kuala Lumpur, Malaysia": "KUL", "Langkawi, Malaysia": "LGK", "Bali, Indonesia": "DPS", "Jakarta, Indonesia": "CGK",
    "Hanoi, Vietnam": "HAN", "Ho Chi Minh City, Vietnam": "SGN", "Da Nang, Vietnam": "DAD", "Phnom Penh, Cambodia": "PNH",
    "Siem Reap, Cambodia": "SAI", "Manila, Philippines": "MNL", "Hong Kong, China": "HKG", "Shanghai, China": "PVG",
    "Beijing, China": "PEK", "Guangzhou, China": "CAN", "Shenzhen, China": "SZX", "Taipei, Taiwan": "TPE",
    "Tokyo, Japan": "HND", "Osaka, Japan": "KIX", "Seoul, South Korea": "ICN", "Busan, South Korea": "PUS",
    "Kathmandu, Nepal": "KTM", "Colombo, Sri Lanka": "CMB", "Malé, Maldives": "MLE", "Dhaka, Bangladesh": "DAC",
    "Thimphu (Paro), Bhutan": "PBH",
    # ── Americas ──
    "New York, USA": "JFK", "Newark, USA": "EWR", "Boston, USA": "BOS", "Washington D.C., USA": "IAD",
    "Chicago, USA": "ORD", "Atlanta, USA": "ATL", "Miami, USA": "MIA", "Orlando, USA": "MCO", "Dallas, USA": "DFW",
    "Houston, USA": "IAH", "Austin, USA": "AUS", "Denver, USA": "DEN", "Las Vegas, USA": "LAS",
    "Los Angeles, USA": "LAX", "San Francisco, USA": "SFO", "Seattle, USA": "SEA", "Phoenix, USA": "PHX",
    "Charleston, USA": "CHS", "Detroit, USA": "DTW", "Honolulu, USA": "HNL", "Toronto, Canada": "YYZ",
    "Vancouver, Canada": "YVR", "Montreal, Canada": "YUL", "Calgary, Canada": "YYC", "Mexico City, Mexico": "MEX",
    "Cancún, Mexico": "CUN", "São Paulo, Brazil": "GRU", "Rio de Janeiro, Brazil": "GIG", "Buenos Aires, Argentina": "EZE",
    "Lima, Peru": "LIM", "Bogotá, Colombia": "BOG", "Santiago, Chile": "SCL",
    # ── Oceania ──
    "Sydney, Australia": "SYD", "Melbourne, Australia": "MEL", "Brisbane, Australia": "BNE", "Perth, Australia": "PER",
    "Auckland, New Zealand": "AKL", "Queenstown, New Zealand": "ZQN", "Fiji (Nadi), Fiji": "NAN",
}

LABELS = sorted(f"{c}  ·  {code}" for c, code in CITIES.items())
OTHER = "✏️ Other – type a city"


def parse(label):
    """'Munich, Germany  ·  MUC' -> ('Munich, Germany', 'MUC')"""
    city, _, code = label.partition("  ·  ")
    return city, code or None

"""Turning provider vocabulary into ours. Anything not in these tables is sent to review, never guessed."""
from app.core.text import slugify

# Scento concentration ids → our Concentration enum. Missing key = unmapped (review). Empty = not recorded.
CONCENTRATIONS = {
    "eau-de-parfum": "edp", "eau-de-toilette": "edt", "eau-de-cologne": "edc", "extrait": "extrait",
    "parfum": "parfum", "cologne": "cologne", "body-mist": "body_mist", "perfume-oil": "oil",
}

COUNTRIES = {
    "France": "FR", "United States": "US", "Italy": "IT", "United Kingdom": "GB", "United Arab Emirates": "AE",
    "Germany": "DE", "Sweden": "SE", "Spain": "ES", "Japan": "JP", "Switzerland": "CH", "India": "IN", "Oman": "OM",
    "Saudi Arabia": "SA", "Lebanon": "LB", "Turkey": "TR", "Netherlands": "NL", "Canada": "CA",
}

# Scento house type → our segment. Affordable is not a Scento type: it comes from the manifest (owner's call).
SEGMENTS = {"designer": "designer", "niche": "niche", "heritage": "niche", "artisan": "niche",
            "arabian": "middle_eastern"}

# Scento's 14 families → our 8 (an editorial mapping, documented in ADR 0008).
FAMILIES = {
    "Sunlit Citrus": "fresh", "Green Leaf": "fresh", "Salt & Mineral": "fresh",
    "Petal Garden": "floral", "White Bloom": "floral", "Powder Veil": "floral", "Orchard Fruit": "floral",
    "Skin Musk": "floral", "Spice Route": "amber", "Amber & Resin": "amber", "Oud Court": "amber",
    "Wood & Root": "woody", "Velvet Sweet": "gourmand", "Smoke & Leather": "leather",
}

# Scento material families → (our note family, accord keys the material contributes to). Used for new notes and
# for deriving accords; existing reference notes keep their own, more specific accord weights.
MATERIAL_FAMILIES = {
    "Citrus": ("citrus", {"citrus": 1.0}), "Fruit": ("fruity", {"fruity": 1.0}), "Green": ("green", {"green": 1.0}),
    "Aromatic herb": ("aromatic", {"aromatic": 1.0}), "Floral": ("floral", {"floral": 1.0}),
    "White floral": ("white floral", {"white_floral": 1.0}), "Powdery": ("powdery", {"powdery": 1.0}),
    "Spice": ("spicy", {"spicy": 1.0}), "Wood": ("woody", {"woody": 1.0}),
    "Earth & moss": ("earthy", {"earthy": 1.0}), "Resin & incense": ("amber", {"amber": 0.6, "smoky": 0.4}),
    "Amber": ("amber", {"amber": 1.0}), "Musk": ("musk", {"musky": 1.0}), "Gourmand": ("gourmand", {"gourmand": 1.0}),
    "Smoke & leather": ("leather", {"leather": 0.6, "smoky": 0.4}), "Marine & mineral": ("aquatic", {"aquatic": 1.0}),
    "Oud": ("woody", {"woody": 0.7, "smoky": 0.3}),
}


def split_list(value: str) -> list[str]:
    return [v.strip() for v in (value or "").split(";") if v.strip()]


def name_key(name: str) -> str:
    """Comparison key for names: accents, case and punctuation folded ("Caffè" == "caffe")."""
    return slugify(name)


def year(value: str) -> int | None:
    v = (value or "").strip()
    return int(v) if v.isdigit() and 1700 <= int(v) <= 2100 else None

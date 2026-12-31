"""Fixed translations for English sound descriptions (SDH), checked before machine translation.

A glossary entry matches the whole text inside one pair of brackets, ignoring case, spacing and a
trailing "." or "!": "[Pants]", "(PANTS.)" and "[ pants ]" all match "pants". Dialogue is never matched.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping

MAX_TEXT = 100
MAX_ENTRIES = 500
MAX_LANGUAGES = 50
GLOSSARY_LANG_PATTERN = r"^[a-z]{2,3}$"

_BRACKETS = (("[", "]"), ("(", ")"))

# Third person present, without a subject, as French and Dutch SDH usually write it.
BUILTIN: dict[str, dict[str, str]] = {
    "fr": {
        "pants": "halète",
        "panting": "halète",
        "gasps": "a le souffle coupé",
        "gasping": "a le souffle coupé",
        "chuckles": "rit doucement",
        "chuckles softly": "rit doucement",
        "chuckling": "rit doucement",
        "sighs": "soupire",
        "sighing": "soupire",
        "sobs": "sanglote",
        "sobbing": "sanglote",
        "laughs": "rit",
        "laughing": "rit",
        "laughter": "rires",
        "screams": "hurle",
        "screaming": "hurle",
        "all scream": "tous crient",
        "all laugh": "tous rient",
        "all laughing": "tous rient",
        "both laugh": "rient tous les deux",
        "all cheer": "tous applaudissent",
        "cheering": "acclamations",
        "grunts": "grogne",
        "groans": "gémit",
        "moans": "gémit",
        "whimpers": "gémit",
        "whispers": "chuchote",
        "murmurs": "murmure",
        "coughs": "tousse",
        "coughing": "tousse",
        "sniffles": "renifle",
        "sniffs": "renifle",
        "clears throat": "s'éclaircit la gorge",
        "snores": "ronfle",
        "yells": "hurle",
        "shouts": "crie",
        "crying": "pleure",
        "breathing heavily": "respire bruyamment",
        "inhales sharply": "inspire brusquement",
        "exhales": "expire",
        "hums": "fredonne",
        "clicks tongue": "fait claquer sa langue",
        "scoffs": "se moque",
        "door slams": "une porte claque",
        "door opens": "une porte s'ouvre",
        "door closes": "une porte se ferme",
        "footsteps": "bruits de pas",
        "knocking": "on frappe",
        "knocking on door": "on frappe à la porte",
        "knock on door": "on frappe à la porte",
        "phone ringing": "le téléphone sonne",
        "phone rings": "le téléphone sonne",
        "phone buzzing": "le téléphone vibre",
        "phone vibrating": "le téléphone vibre",
        "music playing": "musique",
        "applause": "applaudissements",
        "gunshot": "coup de feu",
        "gunshots": "coups de feu",
        "explosion": "explosion",
        "thunder": "tonnerre",
        "thunder rumbles": "le tonnerre gronde",
        "dog barks": "un chien aboie",
        "dog barking": "un chien aboie",
        "dogs barking": "des chiens aboient",
        "siren wailing": "une sirène hurle",
        "sirens wailing": "des sirènes hurlent",
        "tires screeching": "crissement de pneus",
        "tires screech": "crissement de pneus",
        "engine starts": "le moteur démarre",
        "glass shatters": "du verre se brise",
        "glass shattering": "du verre se brise",
        "birds chirping": "gazouillis d'oiseaux",
        "indistinct chatter": "bavardages indistincts",
        "crowd murmuring": "murmures de la foule",
        "silence": "silence",
        "static": "grésillements",
        "beeping": "bips",
        "alarm blaring": "l'alarme retentit",
        "metallic click": "clic métallique",
    },
    "nl": {
        "pants": "hijgt",
        "panting": "hijgt",
        "gasps": "snakt naar adem",
        "gasping": "snakt naar adem",
        "chuckles": "grinnikt",
        "chuckles softly": "grinnikt zachtjes",
        "chuckling": "grinnikt",
        "sighs": "zucht",
        "sighing": "zucht",
        "sobs": "snikt",
        "sobbing": "snikt",
        "laughs": "lacht",
        "laughing": "lacht",
        "laughter": "gelach",
        "screams": "schreeuwt",
        "screaming": "schreeuwt",
        "all scream": "iedereen schreeuwt",
        "all laugh": "iedereen lacht",
        "all laughing": "iedereen lacht",
        "both laugh": "lachen allebei",
        "all cheer": "iedereen juicht",
        "cheering": "gejuich",
        "grunts": "gromt",
        "groans": "kreunt",
        "moans": "kreunt",
        "whimpers": "jammert",
        "whispers": "fluistert",
        "murmurs": "mompelt",
        "coughs": "hoest",
        "coughing": "hoest",
        "sniffles": "snottert",
        "sniffs": "snuift",
        "clears throat": "schraapt de keel",
        "snores": "snurkt",
        "yells": "schreeuwt",
        "shouts": "roept",
        "crying": "huilt",
        "breathing heavily": "ademt zwaar",
        "inhales sharply": "ademt scherp in",
        "exhales": "ademt uit",
        "hums": "neuriet",
        "clicks tongue": "klakt met de tong",
        "scoffs": "snuift minachtend",
        "door slams": "deur slaat dicht",
        "door opens": "deur gaat open",
        "door closes": "deur gaat dicht",
        "footsteps": "voetstappen",
        "knocking": "geklop",
        "knocking on door": "er wordt op de deur geklopt",
        "knock on door": "er wordt op de deur geklopt",
        "phone ringing": "telefoon gaat over",
        "phone rings": "telefoon gaat over",
        "phone buzzing": "telefoon trilt",
        "phone vibrating": "telefoon trilt",
        "music playing": "muziek speelt",
        "applause": "applaus",
        "gunshot": "schot",
        "gunshots": "schoten",
        "explosion": "explosie",
        "thunder": "donder",
        "thunder rumbles": "donder rommelt",
        "dog barks": "hond blaft",
        "dog barking": "hond blaft",
        "dogs barking": "honden blaffen",
        "siren wailing": "sirene loeit",
        "sirens wailing": "sirenes loeien",
        "tires screeching": "piepende banden",
        "tires screech": "piepende banden",
        "engine starts": "motor start",
        "glass shatters": "glas versplintert",
        "glass shattering": "glas versplintert",
        "birds chirping": "vogels fluiten",
        "indistinct chatter": "onverstaanbaar geroezemoes",
        "crowd murmuring": "geroezemoes van de menigte",
        "silence": "stilte",
        "static": "ruis",
        "beeping": "gepiep",
        "alarm blaring": "alarm loeit",
        "metallic click": "metalen klik",
    },
}


def _unbracket(text: str) -> str:
    text = text.strip()
    for o, c in _BRACKETS:
        if len(text) >= 2 and text.startswith(o) and text.endswith(c):
            return text[1:-1].strip()
    return text


_BRACKET_CHARS = re.compile(r"[\[\]()]")


def normalize_key(text: str) -> str:
    """Lookup form of a sound description: lowercase, single spaces, no brackets or trailing "." / "!"."""
    text = " ".join(_unbracket(text).lower().split())
    return text.rstrip(".!").rstrip()


def clean_value(text: str) -> str:
    return " ".join(_unbracket(text).split())


def has_control_chars(text: str) -> bool:
    return any(unicodedata.category(ch) in {"Cc", "Cf", "Zl", "Zp"} for ch in text)


def base_language(code: str) -> str:
    return code.split("-")[0].lower()


def glossary_for(target: str, user_entries: Mapping[str, Mapping[str, str]] | None = None) -> dict[str, str]:
    """Built-in entries for the target language, overridden by the user's entries."""
    lang = base_language(target)
    merged = dict(BUILTIN.get(lang, {}))
    merged.update((user_entries or {}).get(lang, {}))
    return merged


def validate_entries(value: Mapping[str, Mapping[str, str]]) -> dict[str, dict[str, str]]:
    """Normalise and check user glossary entries; raises ValueError on bad input."""
    if len(value) > MAX_LANGUAGES:
        raise ValueError(f"At most {MAX_LANGUAGES} glossary languages")
    out: dict[str, dict[str, str]] = {}
    for lang, entries in value.items():
        if not re.fullmatch(GLOSSARY_LANG_PATTERN, lang):
            raise ValueError("Glossary language must be a 2 or 3 letter code")
        if len(entries) > MAX_ENTRIES:
            raise ValueError(f"At most {MAX_ENTRIES} glossary entries per language")
        cleaned: dict[str, str] = {}
        for src, dst in entries.items():
            if not isinstance(src, str) or not isinstance(dst, str):
                raise ValueError("Glossary entries must be text")
            if has_control_chars(src) or has_control_chars(dst):
                raise ValueError("Glossary entries must not contain control characters or line breaks")
            key, text = normalize_key(src), clean_value(dst)
            if not key or not text or len(src) > MAX_TEXT or len(dst) > MAX_TEXT:
                raise ValueError(f"Glossary entries must be 1 to {MAX_TEXT} characters")
            # Only one outer bracket pair is stripped; leftovers would make normalisation non-idempotent.
            if _BRACKET_CHARS.search(key) or _BRACKET_CHARS.search(text):
                raise ValueError("Glossary entries must not contain nested brackets")
            cleaned[key] = text
        if cleaned:
            out[lang] = cleaned
    return out

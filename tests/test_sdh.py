"""Sound descriptions (SDH): framing as an English sentence and removing the added subject."""

import pytest

from app.config import Settings, load_settings, save_settings
from app.sdh_glossary import BUILTIN, glossary_for, normalize_key, validate_entries
from app.subtitles import SdhFrame, sdh_frame, sdh_unframe
from tests.test_grouping import _run


@pytest.mark.parametrize(
    ("core", "query"),
    [
        ("pants", "He pants."),
        ("sighs", "He sighs."),
        ("chuckles softly", "He chuckles softly."),
        ("clears throat", "He clears his throat."),
        ("all scream", "They all scream."),
        ("ALL SCREAM", "They all scream."),
        ("both laugh", "They both laugh."),
        ("all laughing", "They are all laughing."),
        ("breathing heavily", "He is breathing heavily."),
        ("Laughing", "He is laughing."),
        ("cheers", "He cheers."),
        ("cries out", "He cries out."),
        ("inhales sharply", "He inhales sharply."),
        ("knocks on door", "He knocks on door."),
    ],
)
def test_frame_verb_phrases(core, query):
    assert sdh_frame(core).query == query


@pytest.mark.parametrize(
    "core",
    [
        "door slams",  # noun first
        "music playing",
        "applause",
        "footsteps",  # plural sound nouns
        "gunshots",
        "sirens wailing",  # noun + participle
        "birds chirping",
        "tires screech",  # noun + verb
        "planes fly overhead",  # noun + verb ending in -ly
        "doors slam",
        "ringing",  # -ing sound noun
        "glass",  # -ss
        "nervous",
        "in French",
        "John's phone rings",  # not a plain phrase
        "Sighs.",
        "sighs and then sighs again very loudly",  # longer than six words
        "all",
        "both hands",
    ],
)
def test_not_framed(core):
    assert sdh_frame(core) is None


def test_unframe_french_and_dutch():
    he, they, ing = SdhFrame("He pants.", False), SdhFrame("They all scream.", False), SdhFrame("x", True)
    assert sdh_unframe("Il halète.", he, "fr", "pants") == "halète"
    assert sdh_unframe("Ils crient tous.", they, "fr", "all scream") == "crient tous"
    assert sdh_unframe("Il s'éclaircit la gorge.", he, "fr", "clears throat") == "s'éclaircit la gorge"
    assert sdh_unframe("Il est en train de rire.", ing, "fr", "laughing") == "en train de rire"
    assert sdh_unframe("Hij hijgt.", he, "nl", "pants") == "hijgt"
    assert sdh_unframe("Ze schreeuwen allemaal.", they, "nl", "all scream") == "schreeuwen allemaal"
    assert sdh_unframe("Hij is aan het hijgen.", ing, "nl", "panting") == "aan het hijgen"
    # the auxiliary is only removed for frames that added one
    assert sdh_unframe("Hij is moe.", he, "nl", "tired") == "is moe"
    # case follows the source
    assert sdh_unframe("Il soupire.", he, "fr", "Sighs") == "Soupire"
    assert sdh_unframe("Il soupire.", he, "fr-CA", "SIGHS") == "Soupire"


def test_unframe_safety_net():
    he = SdhFrame("He pants.", False)
    assert sdh_unframe("C'est un pantalon.", he, "fr", "pants") is None  # no pronoun
    assert sdh_unframe("Il.", he, "fr", "pants") is None  # nothing left
    assert sdh_unframe("Er keucht.", he, "ja", "pants") is None  # no table for the language
    assert sdh_unframe("Jadea.", he, "es", "pants") == "jadea"  # pro-drop language
    assert sdh_unframe("Él jadea.", he, "es", "pants") == "jadea"
    assert sdh_unframe("He tuts.", he, "es", "tuts") is None  # came back untranslated
    assert sdh_unframe("They all scream.", he, "it", "all scream") is None
    assert sdh_unframe("Está respirando.", SdhFrame("x", True), "es", "breathing") == "respirando"


FR = {
    "He pants.": "Il halète.",
    "They all scream.": "Ils crient tous.",
    "He sighs.": "C'est un soupir.",  # unexpected shape -> bare retry
    "sighs": "soupirs",
    "Hello there.": "Bonjour.",
}


async def test_end_to_end_framing():
    cues = [
        (1.0, 2.0, "[pants]"),
        (3.0, 4.0, '<font color="#ffff00">[ALL SCREAM]</font>'),
        (5.0, 6.0, "- (sighs)\n- Hello there."),
        (7.0, 8.0, "[door slams]"),
    ]
    out, sent = await _run(cues, FR, sdh_target="fr")
    assert out == [
        "[halète]",
        '<font color="#ffff00">[CRIENT TOUS]</font>',
        "- (soupirs)\\N- Bonjour.",
        "[door slams]",
    ]
    # framed queries share the first batch; only the failed one is retried bare
    assert sent == ["He pants.", "They all scream.", "He sighs.", "Hello there.", "door slams", "sighs"]


async def test_framing_off_or_unsupported_language_sends_bare_text():
    cues = [(1.0, 2.0, "[pants]"), (3.0, 4.0, "(all scream)")]
    for kwargs in ({}, {"sdh_target": None}, {"sdh_target": "ja"}):
        _, sent = await _run(cues, **kwargs)
        assert sent == ["pants", "all scream"]


async def test_glossary_before_framing():
    cues = [
        (1.0, 2.0, "[pants]"),
        (3.0, 4.0, '<font color="#ffff00">(PANTS.)</font>'),
        (5.0, 6.0, "[ Chuckles  softly! ]"),
        (7.0, 8.0, "- [gasps]\n- My pants are wet."),
        (9.0, 10.0, "[tuts]"),
    ]
    out, sent = await _run(cues, FR, sdh_target="fr", glossary=glossary_for("fr"))
    assert out == [
        "[halète]",
        '<font color="#ffff00">(HALÈTE)</font>',
        "[ Rit doucement ]",
        "- [a le souffle coupé]\\N- My pants are wet.",
        "[tuts]",
    ]
    # only the dialogue and the miss reach the translator; the miss is still framed
    assert sent == ["My pants are wet.", "He tuts.", "tuts"]


async def test_glossary_nl_user_override_and_new_language():
    cues = [(1.0, 2.0, "[pants]"), (3.0, 4.0, "[sighs]")]
    out, sent = await _run(cues, glossary=glossary_for("nl-BE"))
    assert out == ["[hijgt]", "[zucht]"] and sent == []
    out, _ = await _run(cues, glossary=glossary_for("fr", {"fr": {"pants": "souffle fort"}}))
    assert out == ["[souffle fort]", "[soupire]"]
    out, sent = await _run(cues, glossary=glossary_for("de", {"de": {"pants": "keucht"}}))
    assert out == ["[keucht]", "[sighs]"] and sent == ["sighs"]


async def test_glossary_never_matches_dialogue_or_partial_text():
    cues = [(1.0, 2.0, "pants"), (3.0, 4.0, "[pants heavily]"), (5.0, 6.0, "[pants] and more")]
    _, sent = await _run(cues, glossary=glossary_for("fr"))
    assert sent == ["pants", "pants heavily", "[pants] and more"]


def test_builtin_glossary_is_normalised():
    assert set(BUILTIN) == {"fr", "nl"} and BUILTIN["fr"].keys() == BUILTIN["nl"].keys()
    for entries in BUILTIN.values():
        assert all(normalize_key(k) == k and v.strip() == v and v for k, v in entries.items())


@pytest.mark.parametrize("entries", [{"fr": {"[[[]]]": "x"}}, {"fr": {"pants": "[[[]]]"}}, {"fr": {"[([x])]": "y"}}])
def test_glossary_rejects_nested_brackets(entries):
    with pytest.raises(ValueError, match="nested brackets"):
        validate_entries(entries)


def test_glossary_validation_is_idempotent_and_survives_reload(tmp_path):
    entries = validate_entries({"fr": {"[Pants!]": "(halète)", " door  slams ": "une porte claque"}})
    assert validate_entries(entries) == entries == {"fr": {"pants": "halète", "door slams": "une porte claque"}}
    path = tmp_path / "config.json"
    settings = Settings(
        username="u", password_hash="h", libretranslate_url="http://lt:5000", media_root="/media",
        sdh_glossary_entries=entries,
    )
    save_settings(path, settings)
    assert load_settings(path).sdh_glossary_entries == entries

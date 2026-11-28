"""The arc measure: darkness -> longing -> light.

Every word list below is taken from the book's
own vocabulary (Mead's English). The score is:

    (light - dark) / (dark + longing + light)

so it runs from -1 (all darkness) to +1 (all
light). Longing words pull a passage toward 0.
"O Light" and "Light of lights" are left out of
the light count: they are names Sophia calls
out to, not a sign she is in the light.
"""
import re

DARK = [
    "darkness", "darknesses", "dark", "chaos",
    "matter", "material", "fear", "afraid",
    "terror", "oppressed", "oppress",
    "oppression", "squeezed", "transgression",
    "transgressed", "wrath", "wrathful",
    "affliction", "afflicted", "tribulation",
    "tribulations", "lion-faced", "self-willed",
    "descended", "abandoned", "below",
]
LONGING = [
    "save", "help", "hearken", "forgive",
    "cry", "cried", "crieth", "repentance",
    "trusted", "faith", "turn", "wait",
    "remember", "deliver",
]
LIGHT = [
    "light", "lights", "mystery", "mysteries",
    "treasury", "praise", "praises", "praising",
    "sing", "singing", "song", "rejoice",
    "rejoiced", "joy", "saved", "salvation",
    "forgiveness", "height", "heights", "glory",
    "righteousness", "purified", "delivered",
]

# Everyday feeling words -> the book's words.
# Shown in "See the pattern" whenever used.
BRIDGE = {
    "scared": "fear", "afraid": "fear",
    "anxious": "fear", "terrified": "fear terror",
    "panic": "fear terror", "worried": "fear",
    "overwhelmed": "oppressed",
    "crushed": "oppressed squeezed",
    "stressed": "oppressed",
    "pressured": "oppressed squeezed",
    "lost": "chaos darkness",
    "confused": "chaos", "stuck": "chaos matter",
    "numb": "matter", "empty": "light taken",
    "drained": "light-power taken",
    "exhausted": "light-power taken",
    "tired": "light-power taken",
    "alone": "abandoned", "lonely": "abandoned",
    "abandoned": "abandoned",
    "sad": "darkness", "grief": "darkness",
    "grieving": "darkness",
    "depressed": "darkness chaos",
    "hopeless": "darkness chaos",
    "guilty": "transgression forgive",
    "ashamed": "transgression forgive",
    "regret": "transgression repentance",
    "sorry": "repentance forgive",
    "angry": "wrath", "furious": "wrath",
    "hopeful": "light save",
    "healing": "light saved",
    "better": "light", "longing": "longing",
    "yearning": "longing",
    "grateful": "praise", "thankful": "praise",
    "happy": "rejoice joy", "joy": "rejoice joy",
    "peace": "light rest", "free": "saved",
    "trust": "trusted faith",
    "believe": "faith",
    "help": "help save", "rescued": "saved",
}

TOKEN_RE = re.compile(r"[a-z]+(?:-[a-z]+)*")
VOCATIVE_RE = re.compile(
    r"\bO Light\b|\bLight of (?:the )?lights\b"
)
_D, _G, _L = set(DARK), set(LONGING), set(LIGHT)


def tokens(text):
    return TOKEN_RE.findall(text.lower())


def counts(text):
    text = VOCATIVE_RE.sub(" ", text)
    d = g = li = 0
    for t in tokens(text):
        if t in _D:
            d += 1
        elif t in _G:
            g += 1
        elif t in _L:
            li += 1
    return {"dark": d, "longing": g, "light": li}


def score(c):
    """Arc position, or None if no arc words."""
    hits = c["dark"] + c["longing"] + c["light"]
    if hits == 0:
        return None
    return round((c["light"] - c["dark"]) / hits, 3)


def bridge(text):
    """Add the book's words for everyday words."""
    used = []
    extra = []
    for t in tokens(text):
        if t in BRIDGE:
            used.append((t, BRIDGE[t]))
            extra.append(BRIDGE[t])
    return " ".join([text] + extra), used

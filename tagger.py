"""Split chapters into passages and tag each one.

Roles:
  cry       Sophia's words (Jesus retells them)
  echo      a disciple interprets, with a Psalm/Ode
  response  Jesus answers or praises the disciple
  narration everything else
Tags come from rules on Mead's wording, so a few
may be wrong. "See the pattern" shows the counts.
"""
import re

import arc

# ---- number words and Psalm numbers ----
# Mead numbers the Psalms the Greek way.
# hebrew_psalm() gives the usual English number.

UNITS = {
    "first": 1, "second": 2, "third": 3,
    "fourth": 4, "fifth": 5, "sixth": 6,
    "seventh": 7, "eighth": 8, "ninth": 9,
    "tenth": 10, "eleventh": 11, "twelfth": 12,
    "thirteenth": 13, "fourteenth": 14,
    "fifteenth": 15, "sixteenth": 16,
    "seventeenth": 17, "eighteenth": 18,
    "nineteenth": 19,
}
TENS = {
    "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90,
}
TENS_ORD = {
    "twentieth": 20, "thirtieth": 30,
    "fortieth": 40, "fiftieth": 50,
    "sixtieth": 60, "seventieth": 70,
    "eightieth": 80, "ninetieth": 90,
    "hundredth": 100,
}
ALL_WORDS = (
    list(UNITS) + list(TENS) + list(TENS_ORD)
    + ["hundred", "and"]
)
# longest first so the regex prefers full words
ORD_ALT = "|".join(
    sorted(ALL_WORDS, key=len, reverse=True)
)
ORD13 = [
    "first", "second", "third", "fourth", "fifth",
    "sixth", "seventh", "eighth", "ninth", "tenth",
    "eleventh", "twelfth", "thirteenth",
]
ROMAN = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}


def words_to_num(phrase):
    total = 0
    found = False
    for tok in re.split(r"[\s\-]+", phrase.lower()):
        if not tok or tok == "and":
            continue
        if tok == "hundred":
            total += 100
        elif tok in TENS:
            total += TENS[tok]
        elif tok in TENS_ORD:
            total += TENS_ORD[tok]
        elif tok in UNITS:
            total += UNITS[tok]
        else:
            return None
        found = True
    return total if found else None


def roman_to_int(s):
    s = s.lower()
    total = 0
    prev = 0
    for ch in reversed(s):
        val = ROMAN.get(ch)
        if val is None:
            return None
        if val < prev:
            total -= val
        else:
            total += val
            prev = val
    return total or None


def hebrew_psalm(n):
    """Greek Psalm number -> Hebrew/English number."""
    if n < 9 or n >= 148:
        return str(n)
    if n == 9:
        return "9-10"
    if n <= 112:
        return str(n + 1)
    if n == 113:
        return "114-115"
    if n in (114, 115):
        return "116"
    if n <= 145:
        return str(n + 1)
    return "147"


# ---- tagging ----

DISCIPLES = [
    "Mary Magdalene", "Mary", "Peter", "Martha",
    "John", "Philip", "Andrew", "Thomas",
    "Matthew", "James", "Salome", "Bartholomew",
    "Simon",
]
NAME_RE = re.compile(
    r"\b(" + "|".join(DISCIPLES) + r")\b"
)
SPOKE_RE = re.compile(
    r"\b(said|saith|answered|came forward|"
    r"interpret\w*|spake|spoke)\b"
)
REP_RE = re.compile(
    r"\bThe (" + "|".join(ORD13) + r") "
    r"repentance of (?:Pistis )?Sophia\."
)
SONG_RE = re.compile(
    r"\bsong of praise\b|\bsingeth\b|"
    r"\bsang praises\b",
    re.I,
)
CRY_INTRO_RE = re.compile(
    r"\b(cried|crieth|uttered|sang|singeth|"
    r"said)\b"
)
VERSE_RE = re.compile(
    r"(?:^|[\s\"'‘“])\d{1,2}\.\s+[A-Z\"'‘“]"
)
INTERP_RE = re.compile(
    r"\b(interpret\w*|prophesied|Psalm|Odes?)\b"
)
RESP_RE = re.compile(
    r"\b(Well said|well said|Jesus said unto|"
    r"he said unto (?:her|him|them)|"
    r"the Saviour said|Jesus answered)"
)
PHRASE = (
    r"((?:(?:" + ORD_ALT + r")[\s\-]+)*"
    r"(?:" + ORD_ALT + r"))"
)
PS_WORD = re.compile(
    r"\b" + PHRASE + r"\s+Psalm\b", re.I
)
PS_ROMAN = re.compile(r"\bPsalm\s+([lxvic]+)\b")
PS_NUM = re.compile(r"\bPsalm\s+(\d{1,3})\b")
ODE_WORD = re.compile(
    r"\b" + PHRASE + r"\s+Ode\b", re.I
)
ODE_NUM = re.compile(r"\bOde\s+(\d{1,2})\b")
MIN_LEN = 25


def find_ref(text):
    """The Psalm or Ode a passage quotes, or None."""
    if "Solomon" in text and re.search(
        r"\bOdes?\b", text
    ):
        n = None
        m = ODE_WORD.search(text)
        if m:
            n = words_to_num(m.group(1))
        m2 = ODE_NUM.search(text)
        if n is None and m2:
            n = int(m2.group(1))
        lab = "Ode of Solomon"
        return f"{lab} {n}" if n else lab
    n = None
    m = PS_WORD.search(text)
    if m:
        n = words_to_num(m.group(1))
    if n is None:
        m = PS_ROMAN.search(text)
        if m:
            n = roman_to_int(m.group(1))
    if n is None:
        m = PS_NUM.search(text)
        if m:
            n = int(m.group(1))
    if not n or n > 151:
        return None
    heb = hebrew_psalm(n)
    if heb == str(n):
        return f"Psalm {n}"
    return f"Psalm {n} (Greek) = Psalm {heb} (Hebrew)"


def speaker_in(head):
    """A disciple who speaks at the start, or None."""
    if not SPOKE_RE.search(head):
        return None
    for m in NAME_RE.finditer(head):
        name = m.group(1)
        after = head[m.end():m.end() + 40]
        if name == "John" and "Baptist" in after:
            continue
        if name == "Mary" and "mother" in after:
            return "Mary (his mother)"
        return name
    return None


def merge_short(paras):
    out = []
    carry = ""
    for p in paras:
        p = (carry + " " + p).strip()
        if len(p) < MIN_LEN:
            carry = p
            continue
        out.append(p)
        carry = ""
    if carry:
        out.append(carry)
    return out


def tag_passages(chapters):
    passages = []
    state = None
    phase = "cry"
    rep = None
    echo_by = None
    for ch in chapters:
        paras = merge_short(ch["paras"])
        for i, t in enumerate(paras, 1):
            head = t[:250]
            ref = find_ref(t)
            name = speaker_in(head)
            has_v = bool(VERSE_RE.search(t))
            role = "narration"
            who = "Jesus (narrating)"
            m = REP_RE.search(t)
            if m:
                rep = ORD13.index(m.group(1)) + 1
                phase = "repentance"
                role, state = "cry", "cry"
            elif name and (ref or INTERP_RE.search(head)):
                role, state = "echo", "echo"
                who = echo_by = name
            elif RESP_RE.search(head) and not ref:
                role, state = "response", "response"
                who = "Jesus"
            elif has_v and state == "echo":
                role, who = "echo", echo_by or "?"
            elif "Sophia" in t and CRY_INTRO_RE.search(t):
                state = "intro"
                if SONG_RE.search(t):
                    phase = "song"
                elif phase == "repentance" and rep == 13:
                    phase = "cry"
                if has_v:
                    role, state = "cry", "cry"
            elif has_v and state in ("cry", "intro"):
                role, state = "cry", "cry"
            if role == "narration" and name:
                who = name
            if role == "cry":
                who = "Pistis Sophia (told by Jesus)"
            c = arc.counts(t)
            passages.append({
                "id": len(passages),
                "book": ch["book"],
                "chapter": ch["chapter"],
                "para": i,
                "text": t,
                "role": role,
                "speaker": who,
                "ref": ref if role == "echo" else None,
                "rep": rep if phase == "repentance"
                and role == "cry" else None,
                "phase": phase if role == "cry" else None,
                "dark": c["dark"],
                "longing": c["longing"],
                "light": c["light"],
                "arc": arc.score(c),
                "cycle": None,
            })
    return passages


def ref_label(p):
    return (
        f"Book {p['book']}, Ch. {p['chapter']}, "
        f"¶{p['para']}"
    )
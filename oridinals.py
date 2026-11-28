"""Turn ordinal words and Roman numerals into numbers.

Mead numbers the Psalms the Greek (Septuagint) way.
hebrew_psalm() gives the number most English Bibles use.
"""
import re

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

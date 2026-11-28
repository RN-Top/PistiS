"""The written reading, via the Anthropic API."""
import anthropic

DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_CHARS = 2500

SYSTEM = """You write a short, warm reading for a \
person who has described how they feel.

You are given passages from G.R.S. Mead's 1921 \
English translation of the Pistis Sophia. Each has \
a reference and a role: the cry (Sophia's words, \
retold by Jesus), the echo (a disciple's \
interpretation), the response (Jesus), and what \
comes next in the book.

Rules:
- Use only the passages given. Do not bring in \
other texts or outside claims about the book.
- Any words in quotation marks must be copied \
exactly from a passage, followed by its reference \
in brackets. Never reword, blend or invent text \
inside quotation marks.
- Do not predict the future. Do not claim divine \
or spiritual authority, and do not say the book, \
God or the universe is speaking to them.
- Do not diagnose or give medical advice.
- Speak to how they feel now, through where this \
moment sits in Sophia's journey: her cry, how it \
was echoed, how it was answered, and how the book \
moves on.
- Write in warm, plain, flowing paragraphs, as \
if felt, not argued. No headings, no lists. \
About 250 to 400 words."""


def client(key):
    return anthropic.Anthropic(api_key=key)


def check(key, model):
    """Return (ok, message)."""
    if not key:
        return False, "No ANTHROPIC_API_KEY in Secrets"
    try:
        client(key).messages.create(
            model=model, max_tokens=5,
            messages=[{"role": "user",
                       "content": "ping"}],
        )
    except Exception as e:  # noqa: BLE001
        return False, f"API error: {e}"
    return True, f"Connected ({model})"


def _block(title, ps):
    lines = [f"## {title}"]
    if not ps:
        lines.append("(none in this part of the book)")
    for p in ps:
        txt = p["text"]
        if len(txt) > MAX_CHARS:
            txt = txt[:MAX_CHARS] + " [...]"
        ref = (
            f"Book {p['book']}, Ch. {p['chapter']}, "
            f"para {p['para']}"
        )
        extra = f"; quotes {p['ref']}" if p["ref"] else ""
        lines.append(
            f"[{ref} | {p['speaker']}{extra}]\n{txt}"
        )
    return "\n\n".join(lines)


def build_prompt(feeling, label, parts):
    body = [
        f"How I feel, in my words:\n{feeling}",
        f"Where this lands: {label}",
    ]
    for title, ps in parts:
        body.append(_block(title, ps))
    return "\n\n".join(body)


def write(key, model, feeling, label, parts):
    msg = client(key).messages.create(
        model=model,
        max_tokens=2000,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": build_prompt(
                feeling, label, parts
            ),
        }],
    )
    out = [
        b.text for b in msg.content
        if getattr(b, "type", "") == "text"
    ]
    return "\n\n".join(out).strip()

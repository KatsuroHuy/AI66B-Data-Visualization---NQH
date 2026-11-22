"""Shared helpers for loading and preprocessing the Vietnam IT job postings.

Used by the notebooks so that every step uses exactly the same definitions.
"""
import json
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

SEED = 42
DATA_PATH = Path("../data/step-07-jev-extracted.jsonl")
TARGET_CATEGORY = "Data / AI / ML"

# Sections that describe the company or perks, not the skills required.
DROP_SECTIONS = {"company", "details", "benefits", "ben"}

# Generic job-ad words that carry no skill information (our own choice: document
# every addition in the report's methodology section).
DOMAIN_STOPWORDS = set(
    """experience work working years year team ability strong knowledge skills skill
    requirements responsibilities job company will etc including also well new good
    must using use related relevant position role candidates candidate benefits
    salary insurance leave bonus month vietnam ho chi minh hanoi city office time
    full part need needs plus preferred required least degree bachelor university
    such able within across various like""".split()
)
STOPWORDS = set(ENGLISH_STOP_WORDS) | DOMAIN_STOPWORDS

_VI_CHARS = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợ"
    r"ùúủũụưừứửữựỳýỷỹỵđ]",
    re.I,
)


def load_jobs(path=DATA_PATH):
    """Read the JSONL file into a flat DataFrame (nested fields become a.b columns)."""
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    return pd.json_normalize(rows)


def vietnamese_share(text):
    """Share of alphabetic characters that carry Vietnamese diacritics."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if _VI_CHARS.match(c)) / len(letters)


def keep_skill_sections(text):
    """Drop company / details / benefits sections, keep responsibilities and requirements.

    Descriptions are markdown with '## Heading' sections. Text before the first
    heading is kept. Headings we do not recognise are kept (safer than dropping).
    """
    parts = re.split(r"^(#{1,4}\s*.+?)\s*$", text, flags=re.M)
    kept = [parts[0]]
    for i in range(1, len(parts), 2):
        name = parts[i].lstrip("#").strip().lower()
        body = parts[i + 1] if i + 1 < len(parts) else ""
        if name not in DROP_SECTIONS:
            kept.append(body)
    return "\n".join(kept)


def tokenize(text):
    """Lower-case, keep word-like tokens (incl. c++, c#, .net style), remove stopwords."""
    text = re.sub(r"https?://\S+", " ", text.lower())
    words = re.findall(r"[a-z][a-z+#\.]{1,}", text)
    words = [w.strip(".") for w in words]
    return [w for w in words if len(w) > 2 and w not in STOPWORDS]


def tokens_from_extracted(row):
    """Tokens from the LLM-extracted tech_stack + keywords (multiword -> underscore)."""
    items = list(row["extracted_info.tech_stack"]) + list(row["extracted_info.keywords"])
    return [re.sub(r"\s+", "_", x.strip().lower()) for x in items]


def parse_date_posted(series):
    """Parse date_posted, which mixes ISO dates, ISO datetimes and epoch milliseconds."""
    num = pd.to_numeric(series, errors="coerce")
    from_ms = pd.to_datetime(num, unit="ms", utc=True, errors="coerce")
    from_iso = pd.to_datetime(
        series.where(num.isna()), errors="coerce", format="mixed", utc=True
    )
    return from_ms.combine_first(from_iso)

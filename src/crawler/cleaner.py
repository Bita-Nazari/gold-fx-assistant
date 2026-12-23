
import json
import re
import html
import unicodedata


def clean_text(text):

    if not text:
        return ""

    # Unicode normalization
    text = unicodedata.normalize("NFKC", text)

    # HTML entities
    text = html.unescape(text)

    # Persian character normalization
    text = text.replace("ي", "ی")
    text = text.replace("ى", "ی")
    text = text.replace("ك", "ک")

    # Remove Arabic diacritics
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)

    # Remove tatweel
    text = text.replace("ـ", "")

    # Remove zero-width characters except ZWNJ
    text = re.sub(r"[\u200B\u200C\u200D\uFEFF]", lambda m: "" if m.group() != "\u200C" else m.group(), text)

    # Normalize whitespace
    text = re.sub(r"[ \t]+", " ", text)

    # Normalize newlines
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()


def clean_page(data):

    if not data:
        return None

    if isinstance(data, str):
        data = json.loads(data)

    cleaned_data = data.copy()

    # Clean text fields
    for field in ["title", "author", "description", "sitename", "text"]:
        if isinstance(cleaned_data.get(field), str):
            cleaned_data[field] = clean_text(cleaned_data[field])

    return cleaned_data

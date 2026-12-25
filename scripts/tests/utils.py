import os
import re
from html.parser import HTMLParser

# Paths relative to project root (parent of scripts/)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROUTES_FILE = os.path.join(_PROJECT_ROOT, 'data', 'routes.json')
STATIONS_FILE = os.path.join(_PROJECT_ROOT, 'data', 'stations.json')
STATION_META_FILE = os.path.join(_PROJECT_ROOT, 'data', 'station_meta.json')
PRICES_FILE = os.path.join(_PROJECT_ROOT, 'data', 'prices.yaml')
ROUTE_DESCRIPTIONS_FILE = os.path.join(_PROJECT_ROOT, 'data', 'route_descriptions.yaml')
STATION_DESCRIPTIONS_FILE = os.path.join(_PROJECT_ROOT, 'data', 'station_descriptions.yaml')
STATION_PHOTOS_FILE = os.path.join(_PROJECT_ROOT, 'data', 'station_photos.yaml')
STATION_PHOTOS_DIR = os.path.join(_PROJECT_ROOT, 'assets', 'images', 'stations')
POI_FILE = os.path.join(_PROJECT_ROOT, 'data', 'poi.yaml')
TICKETS_FILE = os.path.join(_PROJECT_ROOT, 'data', 'tickets.yaml')
TRAIN_NAMES_FILE = os.path.join(_PROJECT_ROOT, 'data', 'train_names.yaml')

REQUIRED_FILES = [
    ROUTES_FILE,
    STATIONS_FILE,
]

def time_string_to_minutes(time_string):
    """Преобразует строку времени в формате HH:MM в минуты"""
    try:
        hours, minutes = map(int, time_string.split(":"))
        return hours * 60 + minutes
    except ValueError:
        raise ValueError(f"Неверный формат времени: {time_string}, ожидается HH:MM")


LANGUAGES = {'ru', 'en', 'ka'}
VOID_TAGS = {'br', 'hr', 'img', 'input', 'source', 'wbr', 'col', 'embed', 'track'}


class TagChecker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.open_tags = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.open_tags.append(tag)

    def handle_startendtag(self, tag, attrs):
        # Browsers ignore the slash in <div/> (but not inside svg), so the tag stays open
        if 'svg' not in self.open_tags:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self.open_tags and self.open_tags[-1] == tag:
            self.open_tags.pop()
        else:
            self.errors.append(f"unexpected </{tag}>")


def find_html_errors(text):
    checker = TagChecker()
    # Markdown autolinks (<https://...>) are not tags
    checker.feed(re.sub(r'<https?://[^>\s]*>', '', text))
    checker.close()
    return checker.errors + [f"<{tag}> is not closed" for tag in checker.open_tags]


def find_text_errors(texts):
    """Errors in a description: {language: markdown with optional HTML}."""
    if not isinstance(texts, dict) or set(texts) != LANGUAGES:
        return [f"expected a text in each of {sorted(LANGUAGES)}"]
    errors = []
    for lang, text in texts.items():
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{lang}: empty text")
        else:
            errors += [f"{lang}: {e}" for e in find_html_errors(text)]
    return errors

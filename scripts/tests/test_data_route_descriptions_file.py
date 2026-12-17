"""Tests for data/route_descriptions.yaml: the Hugo template trusts the file, so typos must be caught here."""

import re
from html.parser import HTMLParser

import pytest
import yaml
from utils import ROUTE_DESCRIPTIONS_FILE

LANGUAGES = {'ru', 'en', 'ka'}
TEXT_FIELDS = {'short', 'full'}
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


def find_errors(data):
    errors = []
    seen = set()
    for entry in data:
        refs = entry.get('routes')
        if not isinstance(refs, list) or not refs:
            errors.append(f"routes must be a non-empty list, got {refs!r}")
            refs = []
        for ref in refs:
            if type(ref) is not int:
                errors.append(f"train number {ref!r} is not a number")
            if ref in seen:
                errors.append(f"train {ref} is listed more than once")
            seen.add(ref)

        if unknown := set(entry) - TEXT_FIELDS - {'routes'}:
            errors.append(f"{refs}: unknown fields {sorted(unknown)}")
        if not TEXT_FIELDS & set(entry):
            errors.append(f"{refs}: no text")
        for field in sorted(TEXT_FIELDS & set(entry)):
            texts = entry[field]
            if not isinstance(texts, dict) or set(texts) != LANGUAGES:
                errors.append(f"{refs}, {field}: expected a text in each of {sorted(LANGUAGES)}")
                continue
            for lang, text in texts.items():
                if not isinstance(text, str) or not text.strip():
                    errors.append(f"{refs}, {field}, {lang}: empty text")
                else:
                    errors += [f"{refs}, {field}, {lang}: {e}" for e in find_html_errors(text)]
    return errors


def texts(text='a'):
    return {'ru': text, 'en': 'a', 'ka': 'a'}


@pytest.mark.data
class TestDataRouteDescriptionsFile:
    def test_file_is_valid(self):
        with open(ROUTE_DESCRIPTIONS_FILE, encoding='utf-8') as f:
            errors = find_errors(yaml.safe_load(f))
        assert not errors, '\n'.join(errors)

    @pytest.mark.parametrize('text', [
        'a<br>b', 'a<br/>b', '<div class="x"><b>a</b></div>', '<https://example.com>', '5 < 6', '[a](/b/)',
    ])
    def test_accepts_correct_text(self, text):
        assert find_errors([{'routes': [1], 'full': texts(text)}]) == []

    @pytest.mark.parametrize('entries', [
        [{'routes': [], 'short': texts()}],
        [{'routes': ['1'], 'short': texts()}],
        [{'routes': [1], 'short': texts()}, {'routes': [1], 'full': texts()}],
        [{'routes': [1]}],
        [{'routes': [1], 'shrot': texts(), 'full': texts()}],
        [{'routes': [1], 'short': {'ru': 'a', 'en': 'a'}}],
        [{'routes': [1], 'short': texts(' ')}],
        [{'routes': [1], 'short': texts('<b>a')}],
        [{'routes': [1], 'short': texts('<b><i>a</b></i>')}],
    ])
    def test_finds_errors(self, entries):
        assert find_errors(entries)

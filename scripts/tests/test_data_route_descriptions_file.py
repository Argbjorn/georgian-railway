"""Tests for data/route_descriptions.yaml: the Hugo template trusts the file, so typos must be caught here."""

import pytest
import yaml
from utils import ROUTE_DESCRIPTIONS_FILE, find_text_errors

TEXT_FIELDS = {'short', 'full'}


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
            errors += [f"{refs}, {field}, {e}" for e in find_text_errors(entry[field])]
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

"""Tests for data/train_names.yaml: the Hugo templates trust the file, so typos must be caught here."""

import pytest
import yaml
from utils import TRAIN_NAMES_FILE, find_text_errors

FIELDS = {'routes', 'name'}


def find_errors(data):
    errors = []
    seen = set()
    for entry in data:
        refs = entry.get('routes') or []
        if not refs:
            errors.append("an entry lists no trains")
        if set(entry) != FIELDS:
            errors.append(f"{refs}: expected fields {sorted(FIELDS)}")
        for ref in refs:
            if type(ref) is not int:
                errors.append(f"train number {ref!r} is not a number")
            if ref in seen:
                errors.append(f"train {ref} is listed more than once")
            seen.add(ref)
        errors += [f"{refs}, name, {e}" for e in find_text_errors(entry.get('name'))]
    return errors


NAME = {'ru': 'а', 'en': 'a', 'ka': 'ა'}


@pytest.mark.data
class TestDataTrainNamesFile:

    def test_train_names_file(self):
        with open(TRAIN_NAMES_FILE, encoding='utf-8') as f:
            errors = find_errors(yaml.safe_load(f))
        assert not errors, "data/train_names.yaml: " + "; ".join(errors)

    @pytest.mark.parametrize('entry, message', [
        ({'routes': [1, 1], 'name': NAME}, 'more than once'),
        ({'routes': ['1'], 'name': NAME}, 'not a number'),
        ({'routes': [], 'name': NAME}, 'no trains'),
        ({'routes': [1], 'name': {'ru': 'а'}}, 'expected a text'),
        ({'routes': [1], 'name': NAME, 'nmae': NAME}, 'expected fields'),
    ])
    def test_invalid(self, entry, message):
        errors = find_errors([entry])
        assert len(errors) == 1 and message in errors[0]

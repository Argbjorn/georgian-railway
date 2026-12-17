"""Tests for data/tickets.yaml: the Hugo template trusts the file, so typos must be caught here."""

import pytest
import yaml
from utils import TICKETS_FILE, find_text_errors

SITE_FIELDS = {'url', 'name'}
TRAIN_FIELDS = {'routes', 'sites', 'note'}


def find_errors(data):
    errors = []
    sites = data['sites']
    for code, site in sites.items():
        if set(site) != SITE_FIELDS:
            errors.append(f"site {code}: expected fields {sorted(SITE_FIELDS)}")
        if not str(site.get('url')).startswith('https://'):
            errors.append(f"site {code}: url must start with https://")
        errors += [f"site {code}, name, {e}" for e in find_text_errors(site.get('name'))]

    seen = set()
    for group in data['trains']:
        refs = group.get('routes') or []
        if not refs:
            errors.append("a group lists no trains")
        for ref in refs:
            if type(ref) is not int:
                errors.append(f"train number {ref!r} is not a number")
            if ref in seen:
                errors.append(f"train {ref} is listed more than once")
            seen.add(ref)
        if unknown := set(group) - TRAIN_FIELDS:
            errors.append(f"{refs}: unknown fields {sorted(unknown)}")
        if not group.get('sites'):
            errors.append(f"{refs}: no sites")
        if unknown := set(group.get('sites') or []) - set(sites):
            errors.append(f"{refs}: unknown sites {sorted(unknown)}")
        if 'note' in group:
            errors += [f"{refs}, note, {e}" for e in find_text_errors(group['note'])]
    return errors


def make_data(**group):
    name = {'ru': 'а', 'en': 'a', 'ka': 'ა'}
    return {'sites': {'gr': {'url': 'https://gr.com.ge/', 'name': name}},
            'trains': [{'routes': [1], 'sites': ['gr'], **group}]}


@pytest.mark.data
class TestDataTicketsFile:
    def test_file_is_valid(self):
        with open(TICKETS_FILE, encoding='utf-8') as f:
            errors = find_errors(yaml.safe_load(f))
        assert not errors, '\n'.join(errors)

    def test_accepts_correct_data(self):
        assert find_errors(make_data()) == []

    @pytest.mark.parametrize('group', [
        {'routes': []}, {'routes': ['1']}, {'routes': [1, 1]}, {'sites': []}, {'sites': ['rg']},
        {'note': {'ru': 'a'}}, {'notes': {}},
    ])
    def test_finds_errors(self, group):
        assert find_errors(make_data(**group))

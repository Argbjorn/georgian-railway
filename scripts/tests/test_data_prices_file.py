"""Tests for data/prices.yaml: the Hugo template trusts the file, so typos must be caught here."""

import datetime

import pytest
import yaml
from utils import PRICES_FILE

CURRENCIES = {'GEL', 'AZN', 'AMD'}  # signs: layouts/partials/route-price.html
LANGUAGES = {'ru', 'en', 'ka'}
TARIFF_KEYS = {'id', 'routes', 'currency', 'dynamic', 'from_price', 'class_details', 'history'}
RESIDENCIES = {'citizen', 'foreigner'}
RECORD_KEYS = {'since', 'since_approx', 'prices', 'source'}


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_price(value):
    return is_number(value) and value > 0


def is_passenger_price(value):
    # 0 means free
    return isinstance(value, dict) and set(value) == RESIDENCIES and all(is_number(v) and v >= 0 for v in value.values())


def find_errors(data):
    errors = []
    classes = data['classes']
    passengers = data['passengers']
    for kind, items in (('class', classes), ('passenger category', passengers)):
        for code, names in items.items():
            if set(names) != LANGUAGES or not all(isinstance(n, str) and n.strip() for n in names.values()):
                errors.append(f"{kind} {code}: expected a name in each of {sorted(LANGUAGES)}")

    ids, refs = set(), set()
    for tariff in data['tariffs']:
        tariff_id = tariff.get('id')
        if not tariff_id or tariff_id in ids:
            errors.append(f"missing or duplicate id {tariff_id!r}")
        ids.add(tariff_id)
        if unknown := set(tariff) - TARIFF_KEYS:
            errors.append(f"{tariff_id}: unknown fields {sorted(unknown)}")
        for flag in ('dynamic', 'from_price', 'class_details'):
            if not isinstance(tariff.get(flag, False), bool):
                errors.append(f"{tariff_id}: {flag} must be true or false")
        for ref in tariff.get('routes') or []:
            if not isinstance(ref, int):
                errors.append(f"{tariff_id}: train number {ref!r} is not a number")
            if ref in refs:
                errors.append(f"{tariff_id}: train {ref} is listed more than once")
            refs.add(ref)

        history = tariff.get('history')
        if not isinstance(history, list):
            errors.append(f"{tariff_id}: history must be a list ([] if the price is unknown)")
            continue
        if history and tariff.get('currency') not in CURRENCIES:
            errors.append(f"{tariff_id}: currency must be one of {sorted(CURRENCIES)}")
        previous = None
        for record in history:
            since = record.get('since')
            if unknown := set(record) - RECORD_KEYS:
                errors.append(f"{tariff_id}, {since}: unknown fields {sorted(unknown)}")
            if not isinstance(record.get('since_approx', False), bool):
                errors.append(f"{tariff_id}, {since}: since_approx must be true or false")
            if type(since) is not datetime.date:
                errors.append(f"{tariff_id}: since {since!r} is not a YYYY-MM-DD date")
            else:
                if previous and since <= previous:
                    errors.append(f"{tariff_id}: {since} must be later than {previous}")
                previous = since
            prices = record.get('prices')
            if isinstance(prices, dict) and any(isinstance(v, dict) for v in prices.values()):
                if unknown := set(prices) - set(passengers):
                    errors.append(f"{tariff_id}, {since}: unknown passenger categories {sorted(map(str, unknown))}")
                if not all(is_passenger_price(v) for v in prices.values()):
                    errors.append(f"{tariff_id}, {since}: each passenger category needs prices for {sorted(RESIDENCIES)}")
                continue
            if isinstance(prices, dict):
                if not prices:
                    errors.append(f"{tariff_id}, {since}: no prices")
                if unknown := set(prices) - set(classes):
                    errors.append(f"{tariff_id}, {since}: unknown classes {sorted(map(str, unknown))}")
                values = prices.values()
            else:
                values = [prices]
            if not all(is_price(v) for v in values):
                errors.append(f"{tariff_id}, {since}: prices must be positive numbers")

    return errors


def make_data(**tariff):
    return {
        'classes': {'first': {'ru': 'а', 'en': 'a', 'ka': 'ა'}},
        'passengers': {'adult': {'ru': 'а', 'en': 'a', 'ka': 'ა'}},
        'tariffs': [{'id': 'a', 'routes': [1], 'currency': 'GEL', 'history': [], **tariff}],
    }


def record(day, prices=2):
    return {'since': datetime.date(2026, 1, day), 'prices': prices}


@pytest.mark.data
class TestDataPricesFile:

    def test_prices_file(self):
        with open(PRICES_FILE, encoding='utf-8') as f:
            data = yaml.safe_load(f)
        errors = find_errors(data)
        assert not errors, "data/prices.yaml: " + "; ".join(errors)

    @pytest.mark.parametrize('tariff', [
        {'history': []},
        {'history': [record(1), record(2, {'first': 2.5})]},
        {'history': [record(1, {'adult': {'citizen': 0, 'foreigner': 30}})]},
    ])
    def test_valid(self, tariff):
        assert find_errors(make_data(**tariff)) == []

    @pytest.mark.parametrize('tariff, message', [
        ({'history': [record(2), record(1)]}, 'must be later'),
        ({'history': [record(1, {'frist': 2})]}, 'unknown classes'),
        ({'history': [record(1, '2')]}, 'positive numbers'),
        ({'history': [record(1, {'adlut': {'citizen': 1, 'foreigner': 3}})]}, 'unknown passenger categories'),
        ({'history': [record(1, {'adult': {'citizen': 1}})]}, 'needs prices for'),
        ({'history': [record(1)], 'currency': 'USD'}, 'currency'),
        ({'routes': [1, 1]}, 'more than once'),
        ({'class_detials': True}, 'unknown fields'),
    ])
    def test_invalid(self, tariff, message):
        errors = find_errors(make_data(**tariff))
        assert len(errors) == 1 and message in errors[0]

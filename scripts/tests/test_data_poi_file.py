"""Tests for data/poi.yaml: the Hugo template trusts the file, so typos must be caught here."""

import pytest
import yaml
from utils import POI_FILE, find_text_errors

FIELDS = {'id', 'coords', 'title', 'text'}


def is_coords(value):
    """[latitude, longitude] within Georgia"""
    return (isinstance(value, list) and len(value) == 2 and all(type(v) in (int, float) for v in value)
            and 41 < value[0] < 43.7 and 39.9 < value[1] < 46.8)


def find_errors(data):
    errors = []
    ids = set()
    for poi in data:
        poi_id = poi.get('id')
        if not poi_id or poi_id in ids:
            errors.append(f"missing or duplicate id {poi_id!r}")
        ids.add(poi_id)
        if unknown := set(poi) - FIELDS:
            errors.append(f"{poi_id}: unknown fields {sorted(unknown)}")
        if not is_coords(poi.get('coords')):
            errors.append(f"{poi_id}: coords must be [latitude, longitude], got {poi.get('coords')!r}")
        for field in ('title', 'text'):
            errors += [f"{poi_id}, {field}, {e}" for e in find_text_errors(poi.get(field))]
    return errors


@pytest.mark.data
def test_poi_file_is_valid():
    with open(POI_FILE, encoding='utf-8') as f:
        errors = find_errors(yaml.safe_load(f))
    assert not errors, '\n'.join(errors)

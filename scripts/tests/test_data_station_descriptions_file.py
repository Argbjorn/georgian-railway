"""Tests for data/station_descriptions.yaml: the Hugo template trusts the file, so typos must be caught here."""

import json

import pytest
import yaml
from utils import STATION_DESCRIPTIONS_FILE, STATIONS_FILE, find_text_errors


@pytest.mark.data
class TestDataStationDescriptionsFile:
    @pytest.fixture(scope='class')
    def descriptions(self):
        with open(STATION_DESCRIPTIONS_FILE, encoding='utf-8') as f:
            return yaml.safe_load(f)

    def test_texts_are_valid(self, descriptions):
        errors = [f"{code}, {e}" for code, texts in descriptions.items() for e in find_text_errors(texts)]
        assert not errors, '\n'.join(errors)

    def test_codes_exist(self, descriptions):
        """A typo or a code changed in OSM would silently leave the station without its description"""
        with open(STATIONS_FILE, encoding='utf-8') as f:
            unknown = sorted(set(descriptions) - set(json.load(f)))
        assert not unknown, f"Codes from station_descriptions.yaml missing from stations.json: {unknown}"

"""Tests for data/station_photos.yaml: a typo would only be a warning in the Hugo build, so it is caught here."""

import json
import os

import pytest
import yaml
from utils import STATION_PHOTOS_DIR, STATION_PHOTOS_FILE, STATIONS_FILE, find_text_errors

REQUIRED_FIELDS = {'src', 'alt', 'copyright'}
OPTIONAL_FIELDS = {'copyright_link'}


@pytest.mark.data
class TestDataStationPhotosFile:
    @pytest.fixture(scope='class')
    def photos(self):
        with open(STATION_PHOTOS_FILE, encoding='utf-8') as f:
            return yaml.safe_load(f)

    def test_codes_exist(self, photos):
        with open(STATIONS_FILE, encoding='utf-8') as f:
            unknown = sorted(set(photos) - set(json.load(f)))
        assert not unknown, f"Codes from station_photos.yaml missing from stations.json: {unknown}"

    def test_photos_are_valid(self, photos):
        errors = []
        for code, items in photos.items():
            for photo in items:
                fields = set(photo)
                if not REQUIRED_FIELDS <= fields <= REQUIRED_FIELDS | OPTIONAL_FIELDS:
                    errors.append(f"{code}: unexpected set of fields {sorted(fields)}")
                    continue
                if not os.path.isfile(os.path.join(STATION_PHOTOS_DIR, photo['src'])):
                    errors.append(f"{code}: no file {photo['src']}")
                errors += [f"{code}, alt, {e}" for e in find_text_errors(photo['alt'])]
                if isinstance(photo['copyright'], dict):
                    errors += [f"{code}, copyright, {e}" for e in find_text_errors(photo['copyright'])]
        assert not errors, '\n'.join(errors)

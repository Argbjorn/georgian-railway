"""Loading and filtering of the site data files that the GTFS feed is built from."""

import json

import yaml


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def load_stations(stations_path, descriptions_path):
    """stations.json with the `description` of each station added from station_descriptions.yaml."""
    with open(descriptions_path, encoding='utf-8') as f:
        descriptions = yaml.safe_load(f)
    return {code: {**station, 'description': descriptions.get(code)}
            for code, station in load_json(stations_path).items()}


def select_routes(routes):
    """Routes included in the feed: active ones with a schedule (upcoming routes included)."""
    return [route for route in routes if route.get('active') and route.get('stations')]

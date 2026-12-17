import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LOCAL_SCHEDULE_PATH = os.path.join(PROJECT_ROOT, 'data', 'local_schedule.json')
ROUTES_LIST_JS_PATH = os.path.join(PROJECT_ROOT, 'static', 'js', 'components', 'route', 'routes-list.js')
ROUTES_JSON_PATH = os.path.join(PROJECT_ROOT, 'data', 'routes.json')
STATIONS_LIST_JS_PATH = os.path.join(PROJECT_ROOT, 'static', 'js', 'components', 'station', 'stations-list.js')
STATIONS_JSON_PATH = os.path.join(PROJECT_ROOT, 'data', 'stations.json')
STATION_DESCRIPTIONS_PATH = os.path.join(PROJECT_ROOT, 'data', 'station_descriptions.yaml')
ROUTES_GEODATA_DIR = os.path.join(PROJECT_ROOT, 'static', 'data', 'routes_geodata')
ROUTES_REFS_FOR_PARSING = []
GTFS_BUILD_DIR =os.path.join(PROJECT_ROOT, 'build', 'gtfs')
GTFS_ZIP_PATH = os.path.join(PROJECT_ROOT, 'static', 'gtfs', 'georgian-railway.zip')
RAILWAY_NETWORK_JS_PATH =os.path.join(PROJECT_ROOT, 'static', 'js', 'components', 'railway-network', 'railway-network-data.js')
SHARE_IMAGES_DIR = os.path.join(PROJECT_ROOT, 'static', 'images', 'share')
TRAINS_PHOTOS_DIR = os.path.join(PROJECT_ROOT, 'assets', 'images', 'trains')
TRAINS_CONTENT_DIR = os.path.join(PROJECT_ROOT, 'content', 'trains')

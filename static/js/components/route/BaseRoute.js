import { routes } from "./routes-list.js";
import { fitBoundsClearOfSidebar } from "../../utils/utils.js";
import { getMapLineColors, onThemeChange } from "../../services/theme.js";
import { RAILWAY_LINE_WIDTH } from "../../constants.js";

// Line coordinates of the route's ways from a routes_geodata file (Overpass JSON)
export function extractWayLines(routeJSONData) {
    return routeJSONData.members
        .filter(member => member.type === 'way' && member.geometry && member.geometry.length > 0)
        .map(way => way.geometry.map(point => [point.lon, point.lat]));
}

export class BaseRoute {
    constructor(map, ref) {
        this.ref = parseInt(ref);
        this.map = map;
        this.routeData = routes.find(route => route.ref === this.ref);
        this.layer = null;
        this.bounds = null;

        onThemeChange(() => {
            if (this.layer) {
                this.map.setPaintProperty(`route-${this.ref}`, 'line-color', getMapLineColors().route);
            }
        });
    }

    async createLayer() {
        try {
            // Load route geodata from file
            const response = await fetch(`/data/routes_geodata/${this.routeData.id}.json`);
            const routeJSONData = await response.json();
            
            // Save bounds from JSON data
            this.bounds = [
                [routeJSONData.bounds.minlon, routeJSONData.bounds.minlat],
                [routeJSONData.bounds.maxlon, routeJSONData.bounds.maxlat]
            ];
            
            // Create GeoJSON from route data
            const geojson = this.createGeoJSON(routeJSONData);
            
            // Add route layer to map
            this.layer = this.map.addLayer({
                id: `route-${this.ref}`,
                type: 'line',
                source: {
                    type: 'geojson',
                    data: geojson
                },
                paint: {
                    'line-color': getMapLineColors().route,
                    'line-width': RAILWAY_LINE_WIDTH,
                },
                layout: {
                    'visibility': 'none'
                }
            });
        } catch (error) {
            console.error('Error loading route:', error);
        }
    }

    // Data files are in json format, directly from overpass-turbo, we should convert them to geojson
    createGeoJSON(routeJSONData) {
        const lines = extractWayLines(routeJSONData);

        return {
            type: 'Feature',
            geometry: {
                type: 'MultiLineString',
                coordinates: lines
            },
            properties: {
                name: routeJSONData.tags?.name || `Route ${this.ref}`
            }
        };
    }

    show() {
        if (this.layer && this.map.getLayoutProperty(`route-${this.ref}`, 'visibility') !== 'visible') {
            this.map.setLayoutProperty(`route-${this.ref}`, 'visibility', 'visible');
            this.fitBounds();
        }
    }

    hide() {
        if (this.layer) {
            this.map.setLayoutProperty(`route-${this.ref}`, 'visibility', 'none');
        }
    }

    fitBounds() {
        if (this.bounds) {
            fitBoundsClearOfSidebar(this.map, this.bounds);
        }
    }
}
import { DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM, GLOBAL_MAP_BOUNDS } from "../../constants.js"
import { LanguageService } from "../../services/LanguageService.js"
import { isDarkTheme, onThemeChange } from "../../services/theme.js"

// Without this setStyle would drop everything we have added over the map style: the network and the routes
function keepOwnLayers(previousStyle, nextStyle) {
    if (!previousStyle) return nextStyle;
    const isOwnSource = id => !(id in nextStyle.sources);
    const ownSources = Object.entries(previousStyle.sources).filter(([id]) => isOwnSource(id));
    const ownLayers = previousStyle.layers.filter(layer => layer.source && isOwnSource(layer.source));
    return {
        ...nextStyle,
        sources: { ...nextStyle.sources, ...Object.fromEntries(ownSources) },
        layers: [...nextStyle.layers, ...ownLayers]
    };
}

export class BaseMap {
    constructor(container) {
        this.map = new maplibregl.Map({
            container: container,
            style: this.getStyleUrl(),
            center: DEFAULT_MAP_CENTER,
            zoom: DEFAULT_MAP_ZOOM,
            maxBounds: GLOBAL_MAP_BOUNDS,
            attributionControl: false
        })
        // Same control as MapLibre's default one, added by hand so that subclasses can choose the corner
        this.map.addControl(new maplibregl.AttributionControl(), this.getAttributionControlPosition())
        onThemeChange(() => this.map.setStyle(this.getStyleUrl(), { transformStyle: keepOwnLayers }))
    }

    getAttributionControlPosition() {
        return 'bottom-right';
    }

    initialize() {
        this.map.addControl(new maplibregl.NavigationControl(), this.getNavigationControlPosition());
        this.map.on('load', () => {
            this.onMapLoad();
        })
    }

    getNavigationControlPosition() {
        return 'top-left';
    }

    onMapLoad() {
    }

    getStyleUrl() {
        const lang = LanguageService.getCurrentLanguage();
        const styleLang = ['en', 'ru', 'ka'].includes(lang) ? lang : 'en';
        const theme = isDarkTheme() ? 'night' : 'light';
        return `/map_styles/georailway_${theme}_${styleLang}_v1.json`;
    }
}

export default BaseMap
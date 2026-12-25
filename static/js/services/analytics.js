// Google Analytics events of the home page map. gtag exists in production only
// (layouts/partials/components/analytics/analytics.html), elsewhere nothing is sent.
// Item keys don't depend on the page language, so the reports cover all languages at once.
function trackEvent(name, params) {
    window.gtag?.('event', name, params);
}

// Called from click handlers and not from a stateManager subscription: there the browser's and
// the panel's "back" would count as new selections.
// itemType: station | route | line | poi; selectSource: map | panel.
// Not named "source": GA uses that parameter for the traffic source.
export function trackSelection(itemType, itemKey, selectSource) {
    trackEvent('map_select', { item_type: itemType, item_key: String(itemKey), select_source: selectSource });
}

export function trackDetailsClick(itemType, itemKey) {
    trackEvent('map_details_click', { item_type: itemType, item_key: String(itemKey) });
}

// Each method (drag, zoom) is sent once per page view: the question is who moves the map, not how much
export function trackMapMoves(map) {
    ['drag', 'zoom'].forEach(method => {
        let sent = false;
        map.on(`${method}start`, e => {
            // Camera moves started by code (fitBounds, easeTo) have no originalEvent
            if (sent || !e.originalEvent) return;
            sent = true;
            trackEvent('map_move', { method });
        });
    });
}

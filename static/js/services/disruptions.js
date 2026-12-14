// Temporary disruptions from data/disruptions.yaml. Hugo renders them into #disruptions on the home
// page (layouts/partials/disruptions-json.html) with the labels and text in the page language.
const element = document.getElementById('disruptions');
const parsed = element ? JSON.parse(element.textContent) : null;
export const disruptions = Array.isArray(parsed) ? parsed : [];

export function disruptionForRoute(ref) {
    return disruptions.find(disruption => disruption.routes.includes(Number(ref)));
}

// The home page banner can be closed for good; dismissal is kept per entry id, so a new entry shows again
const DISMISSED_KEY = 'dismissedDisruptions';

function readDismissed() {
    try {
        return JSON.parse(localStorage.getItem(DISMISSED_KEY)) || [];
    } catch {
        return [];
    }
}

export function bannerDisruptions() {
    const dismissed = readDismissed();
    return disruptions.filter(disruption => disruption.showBanner && !dismissed.includes(disruption.id));
}

export function dismissDisruption(id) {
    // Ids of entries removed from the data are dropped, so the list does not grow forever
    const ids = new Set(disruptions.map(disruption => disruption.id));
    const dismissed = readDismissed().filter(dismissedId => ids.has(dismissedId) && dismissedId !== id);
    dismissed.push(id);
    try {
        localStorage.setItem(DISMISSED_KEY, JSON.stringify(dismissed));
    } catch {
        // Storage may be unavailable (private mode): the banner just comes back on the next visit
    }
}

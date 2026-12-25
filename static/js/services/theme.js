// Hextra keeps the current theme as the "dark" / "light" class of <html> and has no change event

export function isDarkTheme() {
    return document.documentElement.classList.contains('dark');
}

export function onThemeChange(callback) {
    let wasDark = isDarkTheme();
    new MutationObserver(() => {
        if (isDarkTheme() === wasDark) return;
        wasDark = isDarkTheme();
        callback();
    }).observe(document.documentElement, { attributeFilter: ['class'] });
}

// Colors of the lines drawn over the map style. route is the same red as the station markers
// (--gr-marker in custom.css), networkDashes in the dark theme is the background
// of the night map style
const MAP_LINE_COLORS = {
    light: { network: '#454F5B', networkDashes: '#FFFFFF', kukushka: '#1F5FBF', shadow: '#808080', route: '#C8102E' },
    dark: { network: '#AEB6BF', networkDashes: '#1E2227', kukushka: '#6FA8FF', shadow: '#646C75', route: '#EE3348' },
};

export function getMapLineColors() {
    return isDarkTheme() ? MAP_LINE_COLORS.dark : MAP_LINE_COLORS.light;
}

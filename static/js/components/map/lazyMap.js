// The map of a station or route page is far down the page and heavy, so it is loaded only when the
// visitor scrolls close to it.

// The tags of MapLibre are in <template id="maplibre"> next to the map. A script inside a template does
// not run; its copy runs once it is added to the page
function loadMapLibre() {
    const tags = document.getElementById('maplibre').content.cloneNode(true);
    const script = tags.querySelector('script');
    const stylesheet = tags.querySelector('link');
    const loaded = Promise.all([
        new Promise((resolve, reject) => {
            script.addEventListener('load', resolve);
            script.addEventListener('error', reject);
        }),
        new Promise(resolve => {
            stylesheet.addEventListener('load', resolve);
            stylesheet.addEventListener('error', resolve);
        }),
    ]);
    document.head.append(stylesheet, script);
    return loaded;
}

export function showMapWhenNear(container, importMap, createMap) {
    const observer = new IntersectionObserver(async entries => {
        if (!entries.some(entry => entry.isIntersecting)) return;
        observer.disconnect();
        const [mapModule] = await Promise.all([importMap(), loadMapLibre()]);
        createMap(mapModule);
    }, { rootMargin: '200px 0px' });
    observer.observe(container);
}

import stateManager from "../../state/mapStateManager.js";
import { SidebarContent } from "./SidebarContent.js";
import { InteractiveRoute } from "../route/InteractiveRoute.js";
import { BottomSheet } from "./BottomSheet.js";
import { routes } from "../route/routes-list.js";
import { findLine } from "../route/routeLines.js";
import { dismissDisruption } from "../../services/disruptions.js";
import { trackDetailsClick, trackSelection } from "../../services/analytics.js";

class Sidebar {
    constructor(map, container, stationsGroup) {
        this.map = map;
        this.container = container;
        this.stationsGroup = stationsGroup;
        this.sidebar = null;

        // Only user gestures have originalEvent; camera moves started by code (fitBounds, easeTo) don't
        this.map.on('movestart', e => {
            if (e.originalEvent) {
                this.sheet?.collapse();
            }
        });

        stateManager.subscribe(state => this.onStateChange(state));
        // The device type is set before the map is created, so render the initial state explicitly
        this.onStateChange(stateManager.state);
    }

    // The panel is always on screen: with nothing selected it shows the default content.
    // On mobile it is a draggable bottom sheet, on desktop a column on the left
    onStateChange(state) {
        if (!state.deviceType) return;
        this.show();
        this.updateContent();
        if (state.deviceType === 'mobile') {
            this.sheet.enable();
            this.sheet.refresh();
        } else {
            this.sheet.disable();
        }
    }

    show() {
        if (!this.sidebar) {
            this.create();
        }
    }

    // Update sidebar content
    updateContent() {
        if (!this.sidebar) return;
        let sidebarContent;
        if (stateManager.selectedRoute) {
            sidebarContent = new SidebarContent(stateManager.selectedRoute, 'route');
        } else if (stateManager.selectedStation) {
            sidebarContent = new SidebarContent(stateManager.selectedStation, 'station');
        } else if (stateManager.selectedLine) {
            sidebarContent = new SidebarContent(stateManager.selectedLine, 'line');
        } else if (stateManager.selectedPoi) {
            sidebarContent = new SidebarContent(stateManager.selectedPoi, 'poi');
        } else {
            sidebarContent = new SidebarContent(this.defaultContent, 'default');
        }
        this.sidebar.classList.toggle('is-default', sidebarContent.type === 'default');
        this.sidebar.querySelector('.sidebar-back-slot').innerHTML = sidebarContent.getBackButton();
        this.sidebar.querySelector('.sidebar-title').innerHTML = sidebarContent.getTitle();
        this.sidebar.querySelector('.sidebar-subtitle').innerHTML = sidebarContent.getSubtitle();
        const body = this.sidebar.querySelector('.sidebar-body');
        body.innerHTML = '';
        body.appendChild(sidebarContent.getBody());

        // Content is re-rendered on every state change, so keep the scroll unless something else is shown
        const shownEntity = stateManager.selectedRoute || stateManager.selectedStation
            || stateManager.selectedLine || stateManager.selectedPoi;
        if (shownEntity !== this.shownEntity) {
            this.shownEntity = shownEntity;
            body.scrollTop = 0;
            // The map padding for selected objects assumes this position (see getBoundsPadding)
            if (shownEntity) {
                this.sheet?.moveTo('half');
            }
        }
    }

    // Create sidebar
    create() {
        // Rendered by Hugo with the default content (layouts/partials/home-panel.html); it is replaced when
        // something is selected, so keep it to come back to
        this.sidebar = document.getElementById('sidebar');
        this.defaultContent = {
            title: this.sidebar.querySelector('.sidebar-title').innerHTML,
            subtitle: this.sidebar.querySelector('.sidebar-subtitle').innerHTML,
            top: this.sidebar.querySelector('.sidebar-default-top')
        };
        this.setupEvents();
        this.sheet = new BottomSheet(this.sidebar);
    }

    // Setup event listeners
    setupEvents() {
        const sidebarBody = this.sidebar.querySelector('.sidebar-body');
        const sidebarHeader = this.sidebar.querySelector('.sidebar-header');
        const closeButton = this.sidebar.querySelector('#sidebar-close-btn');

        // Clearing the selection returns the panel to the default content
        closeButton.addEventListener('click', () => {
            stateManager.clearSelectedRouteAndStation();
        });

        sidebarHeader.addEventListener('click', (e) => {
            if (e.target.closest('[data-action="back-to-train-list"]')) {
                stateManager.clearSelectedRoute();
            }
            if (e.target.closest('.sidebar-subtitle-link')) {
                // The same order as in updateContent: a train opened from a station keeps the station selected
                const { selectedRoute, selectedStation } = stateManager;
                if (selectedRoute) {
                    trackDetailsClick('route', selectedRoute.ref);
                } else if (selectedStation) {
                    trackDetailsClick('station', selectedStation.code);
                }
            }
        });

        // Route click handler
        sidebarBody.addEventListener('click', async (e) => {
            const dismissButton = e.target.closest('[data-action="dismiss-disruption"]');
            if (dismissButton) {
                const banner = dismissButton.closest('[data-disruption-id]');
                dismissDisruption(banner.dataset.disruptionId);
                banner.remove();
                this.defaultContent.top.querySelector(`[data-disruption-id="${banner.dataset.disruptionId}"]`)?.remove();
                return;
            }

            const lineCard = e.target.closest('.route-line-card');
            if (lineCard) {
                const line = findLine(routes, lineCard.dataset.lineKey);
                if (line) {
                    trackSelection('line', line.key, 'panel');
                    stateManager.selectLine(line);
                }
                return;
            }

            const stationChip = e.target.closest('.station-chip');
            if (stationChip) {
                const station = this.stationsGroup.stations.find(s => s.code === stationChip.dataset.stationCode);
                if (station) {
                    trackSelection('station', station.code, 'panel');
                    stateManager.selectStation(station);
                }
                return;
            }

            // Find the route-link element (could be the clicked element or a parent)
            const routeLink = e.target.closest('.route-link');
            if (routeLink) {
                const routeRef = routeLink.getAttribute('data-route-ref');
                if (routeRef) {
                    trackSelection('route', routeRef, 'panel');
                    if (stateManager.createdRoutes.find(route => route.ref === parseInt(routeRef))) {
                        stateManager.selectRoute(stateManager.createdRoutes.find(route => route.ref === parseInt(routeRef)));
                        return;
                    }
                    const route = new InteractiveRoute(this.map, routeRef);
                    stateManager.createRoute(route);
                    stateManager.selectRoute(route);
                    await route.createLayer();
                    route.show();
                }
            }
        });
    }
}

export { Sidebar }
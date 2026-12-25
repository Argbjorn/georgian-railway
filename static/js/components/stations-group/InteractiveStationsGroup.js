import { BaseStationsGroup } from "./BaseStationsGroup.js"
import stateManager from "../../state/mapStateManager.js"
import { InteractiveStation } from "../station/InteractiveStation.js"
import { stations } from "../station/stations-list.js"
import { HALTS_MIN_ZOOM } from "../../constants.js"

export class InteractiveStationsGroup extends BaseStationsGroup {
    constructor(map) {
        super(map)
        this.stations = Object.values(stations).map(stationData => new InteractiveStation(this.map, stationData));
        this.showingAllStations = true;

        stateManager.subscribe((data) => {
            this.showingAllStations = !data.selectedRoute && !data.selectedLine;
            if (data.selectedRoute) {
                this.showOnlyRouteStations(data.selectedRoute.routeData);
            } else if (data.selectedLine) {
                // Trains of one line may stop at different stations, so only the terminals are shown
                this.showOnlyStations(data.selectedLine.terminals);
            } else {
                this.show();
            }
            this.updateMapClasses();
        });
        this.map.on('zoom', () => this.updateMapClasses());
        this.updateMapClasses();
    }

    // Classes for the marker styles in custom.css: zoomed out, the stations are smaller and the overview has no
    // halts. A selected route shows its halts at any zoom
    updateMapClasses() {
        const { classList } = this.map.getContainer();
        classList.toggle('network-overview', this.showingAllStations);
        classList.toggle('zoomed-out', this.map.getZoom() < HALTS_MIN_ZOOM);
    }
}

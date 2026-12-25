import { railwayNetworkData } from "./railway-network-data.js"
import stateManager from "../../state/mapStateManager.js"
import { getMapLineColors, onThemeChange } from "../../services/theme.js"

export class RailwayNetwork {
    constructor(map) {
        this.map = map;
        this.isShadow = false;
        onThemeChange(() => this.updateColor());

        stateManager.subscribe((data) => {
            if (data.selectedRoute) {
                this.showShadow();
            } else {
                this.showBright();
            }
        });
    }

    show() {
        if (this.map.getSource('railwayNetwork')) {
            return
        }
        this.map.addSource('railwayNetwork', { type: 'geojson', data: railwayNetworkData });
        this.map.addLayer({
                  id: 'railwayNetwork',
                  type: 'line',
                  source: 'railwayNetwork',
                  paint: {
                      'line-color': this.getLineColor(),
                      'line-width': 3
                  }
              });
    }

    showBright() {
        this.setShadow(false);
    }

    showShadow() {
        this.setShadow(true);
    }

    setShadow(isShadow) {
        if (this.isShadow === isShadow) {
            return
        }
        this.isShadow = isShadow;
        this.updateColor();
    }

    updateColor() {
        if (this.map.getLayer('railwayNetwork')) {
            this.map.setPaintProperty('railwayNetwork', 'line-color', this.getLineColor());
        }
    }

    // The Kukushka line is a separate feature with kind=kukushka (see make_railway_network_file.py);
    // in the shadow state it is greyed out together with the rest of the network
    getLineColor() {
        const { network, kukushka, shadow } = getMapLineColors();
        return this.isShadow ? shadow : ['case', ['==', ['get', 'kind'], 'kukushka'], kukushka, network];
    }
}

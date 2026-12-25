import stateManager from "../../state/mapStateManager.js";
import { getBoundsPadding } from "../../utils/utils.js";
import { ANIMATION_DURATION } from "../../constants.js";
import { trackSelection } from "../../services/analytics.js";

// Points from data/poi.yaml. Hugo renders them into #poi on the home page (layouts/partials/poi-json.html)
// with the title and text in the page language.
const element = document.getElementById("poi");
const parsed = element ? JSON.parse(element.textContent) : null;
export const poiInfo = Array.isArray(parsed) ? parsed : [];

export class Poi {
  constructor(map, poiData, id) {
    this.map = map;
    this.title = poiData.title;
    this.description = poiData.html;
    this.coords = poiData.coords;
    this.id = id;
    this.createMarker();
    this.show();

    stateManager.subscribe((data) => {
      this.marker.getElement().classList.toggle("active", data.selectedPoi === this);
    });
  }

  createMarker() {
    const markerEl = document.createElement("div");
    markerEl.className = "poi-marker";
    markerEl.setAttribute("data-testid", `poi-${this.id}`);
    markerEl.innerHTML = `<div class="poi-icon">?</div>`;

    markerEl.addEventListener("click", (e) => {
      e.stopPropagation();
      if (stateManager.selectedPoi !== this) {
        trackSelection("poi", this.id, "map");
      }
      stateManager.selectPoi(this);
      this.map.easeTo({
        center: [this.coords[1], this.coords[0]],
        padding: getBoundsPadding(),
        duration: ANIMATION_DURATION
      });
    });

    this.marker = new maplibregl.Marker({ element: markerEl })
      .setLngLat([this.coords[1], this.coords[0]]);
  }

  show() {
    this.marker.addTo(this.map);
  }

  hide() {
    this.marker.remove();
  }
}

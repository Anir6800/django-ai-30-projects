// Draws the map described by the JSON in "map-data". Any page can use this file.
const mapData = JSON.parse(document.getElementById("map-data").textContent);
const mapBox = document.getElementById("map");

function makePin(marker) {
  const pin = document.createElement("div");
  pin.className = "pin " + (marker.kind || "");
  pin.textContent = marker.label || "";
  return L.divIcon({ html: pin, className: "", iconSize: [30, 30] });
}

function makePopup(marker) {
  // textContent shows user text as plain text, so nobody can add a script here.
  const popup = document.createElement("div");
  const title = document.createElement("strong");
  title.textContent = marker.title;
  popup.append(title, document.createElement("br"), marker.text || "");
  return popup;
}

function drawMap() {
  const map = L.map(mapBox).setView(mapData.center, mapData.zoom || 12);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  const points = mapData.markers.map((marker) => {
    const point = [marker.lat, marker.lng];
    const pin = L.marker(point, { icon: makePin(marker), title: marker.title });
    pin.bindPopup(makePopup(marker)).addTo(map);
    return point;
  });
  if (mapData.line) L.polyline(points, { color: "#334155", weight: 3 }).addTo(map);
  if (points.length > 1) map.fitBounds(points, { padding: [30, 30], maxZoom: 14 });
  return map;
}

function allowPicking(map) {
  // A click on the map fills the latitude and longitude boxes of the form.
  const latBox = document.getElementById(mapData.pick[0]);
  const lngBox = document.getElementById(mapData.pick[1]);
  let pin = null;
  function choose(lat, lng) {
    latBox.value = lat.toFixed(4);
    lngBox.value = lng.toFixed(4);
    if (pin) pin.remove();
    pin = L.marker([lat, lng], { icon: makePin({ kind: "me", label: "You" }) }).addTo(map);
  }
  if (latBox.value && lngBox.value) choose(Number(latBox.value), Number(lngBox.value));
  map.on("click", (event) => choose(event.latlng.lat, event.latlng.lng));
  const button = document.getElementById("use-my-location");
  if (button) button.addEventListener("click", () => {
    navigator.geolocation.getCurrentPosition(
      (place) => { choose(place.coords.latitude, place.coords.longitude); map.panTo([place.coords.latitude, place.coords.longitude]); },
      () => { button.textContent = "Location not allowed. Click the map."; },
    );
  });
}

if (window.L) {
  const map = drawMap();
  if (mapData.pick) allowPicking(map);
} else {
  mapBox.textContent = "The map could not load. Please use the list on this page.";
}

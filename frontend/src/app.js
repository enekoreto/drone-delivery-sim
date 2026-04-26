const apiBase = new URLSearchParams(window.location.search).get("api") || "http://localhost:8000";

const elements = {
  form: document.querySelector("#deliveryForm"),
  health: document.querySelector("#healthStatus"),
  requestList: document.querySelector("#requestList"),
  refreshButton: document.querySelector("#refreshButton"),
  telemetryMode: document.querySelector("#telemetryMode"),
  telemetryMission: document.querySelector("#telemetryMission"),
  telemetryBattery: document.querySelector("#telemetryBattery"),
  telemetryAltitude: document.querySelector("#telemetryAltitude"),
  telemetrySpeed: document.querySelector("#telemetrySpeed"),
  telemetryArmed: document.querySelector("#telemetryArmed"),
  telemetryPosition: document.querySelector("#telemetryPosition"),
};

async function request(path, options = {}) {
  const response = await fetch(`${apiBase}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with ${response.status}`);
  }

  return response.json();
}

async function loadHealth() {
  try {
    const health = await request("/health");
    elements.health.textContent = `${health.adapter_mode.toUpperCase()} adapter`;
  } catch {
    elements.health.textContent = "API offline";
  }
}

async function loadTelemetry() {
  try {
    const telemetry = await request("/telemetry/latest");
    elements.telemetryMode.textContent = telemetry.flight_mode;
    elements.telemetryMission.textContent = telemetry.current_mission_status || "-";
    elements.telemetryBattery.textContent = `${telemetry.battery_percent.toFixed(1)}%`;
    elements.telemetryAltitude.textContent = `${telemetry.altitude_m.toFixed(1)} m`;
    elements.telemetrySpeed.textContent = `${telemetry.ground_speed_mps.toFixed(1)} m/s`;
    elements.telemetryArmed.textContent = telemetry.armed ? "Yes" : "No";
    elements.telemetryPosition.textContent = `${telemetry.latitude.toFixed(6)}, ${telemetry.longitude.toFixed(6)}`;
  } catch {
    elements.telemetryMode.textContent = "Unavailable";
  }
}

async function loadRequests() {
  const requests = await request("/delivery-requests");
  elements.requestList.innerHTML = "";

  if (requests.length === 0) {
    elements.requestList.textContent = "No delivery requests yet.";
    return;
  }

  for (const item of requests) {
    const card = document.createElement("article");
    card.className = "request-card";
    card.innerHTML = `
      <div class="request-actions">
        <strong>${item.id}</strong>
        <span class="badge">${item.status}</span>
      </div>
      <div class="request-meta">
        Pickup ${item.pickup_latitude.toFixed(6)}, ${item.pickup_longitude.toFixed(6)}
        to ${item.delivery_latitude.toFixed(6)}, ${item.delivery_longitude.toFixed(6)}
      </div>
      <div class="request-meta">
        ${item.package_weight_kg} kg · ${item.priority} · ${item.notes || "No notes"}
      </div>
      <div class="request-actions">
        <button data-action="start" data-id="${item.id}">Start</button>
        <button class="secondary" data-action="cancel" data-id="${item.id}">Cancel</button>
      </div>
    `;
    elements.requestList.appendChild(card);
  }
}

elements.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(elements.form);
  const payload = Object.fromEntries(formData.entries());
  for (const key of ["pickup_latitude", "pickup_longitude", "delivery_latitude", "delivery_longitude", "package_weight_kg"]) {
    payload[key] = Number(payload[key]);
  }
  await request("/delivery-requests", { method: "POST", body: JSON.stringify(payload) });
  await loadRequests();
});

elements.requestList.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  await request(`/delivery-requests/${button.dataset.id}/${button.dataset.action}`, { method: "POST" });
  await loadRequests();
});

elements.refreshButton.addEventListener("click", loadRequests);

loadHealth();
loadTelemetry();
loadRequests().catch(() => {
  elements.requestList.textContent = "Could not load requests.";
});
setInterval(loadTelemetry, 1500);

"use strict";

const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

const PORT = Number(process.env.WEB_PORT || 3000);
const PUBLIC_DIR = path.join(__dirname, "public");

const TIDE_BONUS = {
  NORMAL: 0.0,
  UNKNOWN: 5.0,
  HIGH_TIDE: 15.0,
  KING_TIDE: 22.0,
  FLOOD_STAGE: 30.0,
};

const dispatchedAlerts = new Map();

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
};

function sanitize(val, fallback, maxLen) {
  const s = String(val ?? "").replace(/[\r\n\x00-\x1f\x7f]/g, " ").trim();
  return (s || fallback).slice(0, maxLen);
}

function evaluateAndDispatch(body) {
  const rawRain = Number(body.rainfall_mm_per_hr ?? 0);
  const rain = Number.isFinite(rawRain) && rawRain >= 0 ? Math.min(500, rawRain) : 0;
  const tideUpper = String(body.tide_status || "UNKNOWN").trim().toUpperCase();
  const tide = Object.prototype.hasOwnProperty.call(TIDE_BONUS, tideUpper) ? tideUpper : "UNKNOWN";

  const alertId = sanitize(body.alert_id, "BWK-MARSH-001", 64);
  const zone = sanitize(body.zone, "Marsh corridor", 160);
  const origin = sanitize(body.origin, "Origin", 160);
  const destination = sanitize(body.destination, "Destination", 160);

  const effectiveLoad = Number((rain + TIDE_BONUS[tide]).toFixed(2));
  const floodedZones = effectiveLoad >= 35.0 || tide === "FLOOD_STAGE" || rain >= 35.0;
  const backflow = tide === "HIGH_TIDE" || tide === "KING_TIDE" || tide === "FLOOD_STAGE";
  const hydroplaning = rain >= 15.0 || effectiveLoad >= 20.0;

  let securityStatus = "SAFE";
  let extraMin = 0;
  let flagged = [];
  let avoid = [];
  let hazards = ["Low load for entered values; maintain wet-road caution and verify official local alerts."];
  let route = `From ${origin} to ${destination}: primary corridor via ${zone}.`;

  if (effectiveLoad >= 40.0 || tide === "FLOOD_STAGE") {
    securityStatus = "FLOODED_CLOSED";
    extraMin = Math.min(45, 20 + Math.round(Math.max(0, effectiveLoad - 40) * 0.4));
    flagged = [
      `${zone} — low-lying / marsh-edge segment (flooding & backflow risk)`,
      "Low-lying drainage trough / standing-water spur",
    ];
    avoid = [...flagged];
    hazards = [
      "Flooded zones / standing water risk: never drive or walk through floodwater.",
      backflow ? `Tidal backflow / restricted drainage possible (${tide}).` : "Heavy rainfall runoff risk.",
      "High hydroplaning / slick surface risk; reduce speed and verify official local orders.",
    ];
    route = `From ${origin} to ${destination}: use higher-elevation / main arterial roads and bypass low-lying segments in ${zone}.`;
  } else if (effectiveLoad >= 15.0 || rain >= 15.0) {
    securityStatus = "CAUTION";
    extraMin = Math.min(20, 8 + Math.round(Math.max(0, effectiveLoad - 15) * 0.25));
    flagged = [`${zone} — marsh-adjacent / runoff-prone roadway`];
    avoid = [`${zone} — low-lying margin / ponding lane`];
    hazards = [
      backflow ? `Tidal backflow / slower drainage possible near ${tide}.` : "Surface runoff and localized ponding risk.",
      "Hydroplaning risk on wet pavement; add travel buffer before departure.",
    ];
    route = `From ${origin} to ${destination}: favor primary / higher-crown arterial corridors over low-lying lanes near ${zone}.`;
  }

  if (tide === "UNKNOWN") {
    hazards = [...hazards, "Tide status is UNKNOWN: apply extra caution near low-lying coastal/marsh drainage."];
  }

  const key = crypto.createHash("sha256").update(alertId).digest("hex");
  const dedup = dispatchedAlerts.has(key);
  if (!dedup) {
    dispatchedAlerts.set(key, Date.now());
  }

  return {
    alert_id: alertId,
    zone,
    origin,
    destination,
    rainfall_mm_per_hr: rain,
    tide_status: tide,
    effective_load: effectiveLoad,
    security_status: securityStatus,
    diagnostics: {
      flooded_zones: floodedZones,
      backflow,
      hydroplaning,
      tide_unknown: tide === "UNKNOWN",
    },
    flagged_segments: flagged,
    hazards,
    recommended_route: route,
    avoid_segments: avoid,
    estimated_extra_minutes: extraMin,
    dual_dispatch: {
      alert_id: alertId,
      transport: "simulated",
      push_notification: { status: "ok", delivered: true, deduplicated: dedup },
      email: { status: "ok", delivered: true, deduplicated: dedup },
    },
    engine: "gemma-adk-zerocost",
    cost_usd: 0.0,
    governance: "CA-NB-RTIPPA-PIPEDA",
  };
}

const server = http.createServer((req, res) => {
  const urlPath = (req.url || "/").split("?")[0];

  if (urlPath === "/health") {
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
    res.end(JSON.stringify({ status: "ok", service: "marshwatch-node-ui", governance: "CA-NB-RTIPPA-PIPEDA" }));
    return;
  }

  if (urlPath === "/api/advisory" && req.method === "POST") {
    let raw = "";
    req.on("data", (chunk) => {
      raw += chunk;
      if (raw.length > 65536) req.destroy();
    });
    req.on("end", () => {
      try {
        const parsed = raw ? JSON.parse(raw) : {};
        res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify(evaluateAndDispatch(parsed)));
      } catch (_) {
        res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify({ error: "INVALID_JSON" }));
      }
    });
    return;
  }

  const relPath = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
  const filePath = path.resolve(PUBLIC_DIR, relPath);
  if (!filePath.startsWith(PUBLIC_DIR + path.sep) || !fs.existsSync(filePath)) {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Not Found");
    return;
  }

  res.writeHead(200, { "Content-Type": MIME[path.extname(filePath)] || "application/octet-stream" });
  fs.createReadStream(filePath).pipe(res);
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`MarshWatch Node UI listening on 0.0.0.0:${PORT}`);
});

import math
from typing import Any
import polars as pl
from schemas.contracts import error_payload, ok_payload

VALID_TIDE_STATUSES = {"NORMAL", "HIGH_TIDE", "KING_TIDE", "FLOOD_STAGE", "UNKNOWN"}
TIDE_LOAD_BONUS: dict[str, float] = {
    "NORMAL": 0.0,
    "UNKNOWN": 5.0,
    "HIGH_TIDE": 15.0,
    "KING_TIDE": 22.0,
    "FLOOD_STAGE": 30.0,
}


def _valid_non_neg(val: Any) -> bool:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    num = float(val)
    return math.isfinite(num) and num >= 0.0


def _effective_load(rain_mm_hr: float, tide_norm: str) -> float:
    bonus = TIDE_LOAD_BONUS.get(tide_norm, 5.0)
    df = pl.DataFrame([{"rain": float(rain_mm_hr), "bonus": float(bonus)}]).with_columns(
        (pl.col("rain") + pl.col("bonus")).alias("load")
    )
    return round(float(df["load"].item()), 2)


def assess_brunswick_road_security(
    zone: str,
    rainfall_mm_per_hr: float,
    tide_status: str = "UNKNOWN",
) -> dict[str, Any]:
    if not isinstance(zone, str) or not zone.strip():
        return error_payload("INVALID_ZONE", "zone must be a non-empty string.")
    if not _valid_non_neg(rainfall_mm_per_hr):
        return error_payload("INVALID_RAINFALL", "rainfall_mm_per_hr must be finite and >= 0.")

    tide_norm = tide_status.strip().upper() if isinstance(tide_status, str) else "UNKNOWN"
    if tide_norm not in VALID_TIDE_STATUSES:
        return error_payload("INVALID_TIDE_STATUS", f"tide_status must be one of {sorted(VALID_TIDE_STATUSES)}.")

    rain_val = float(rainfall_mm_per_hr)
    load = _effective_load(rain_val, tide_norm)
    clean_zone = " ".join(zone.strip().split())[:160]

    flooded_zones_risk = load >= 35.0 or tide_norm == "FLOOD_STAGE" or rain_val >= 35.0
    backflow_risk = tide_norm in {"HIGH_TIDE", "KING_TIDE", "FLOOD_STAGE"}
    hydroplaning_risk = rain_val >= 15.0 or load >= 20.0

    if load >= 40.0 or tide_norm == "FLOOD_STAGE":
        status = "FLOODED_CLOSED"
        flagged = [
            f"{clean_zone} — marsh-edge / low-lying segment (flooding & backflow risk)",
            "Low-lying drainage trough / spur road near marsh margin",
        ]
    elif load >= 15.0 or rain_val >= 15.0:
        status = "CAUTION"
        flagged = [
            f"{clean_zone} — marsh-adjacent / runoff-prone roadway",
        ]
    else:
        status = "SAFE"
        flagged = []

    diagnostics = {
        "flooded_zones": flooded_zones_risk,
        "backflow": backflow_risk,
        "hydroplaning": hydroplaning_risk,
        "tide_unknown": tide_norm == "UNKNOWN",
    }

    hazards: list[str] = []
    if flooded_zones_risk:
        hazards.append("Flooded zones / standing water risk on low-lying segments; never drive through water.")
    if backflow_risk:
        hazards.append(f"Tidal backflow / restricted drainage possible ({tide_norm}).")
    if hydroplaning_risk:
        hazards.append("Hydroplaning / slick pavement risk from rainfall; reduce speed and increase distance.")
    if tide_norm == "UNKNOWN":
        hazards.append("Tide status is UNKNOWN: treat coastal/marsh drainage margins with added caution.")
    if not hazards:
        hazards.append("Low load for entered parameters; maintain normal wet-road caution and check local updates.")

    return ok_payload(
        zone=clean_zone,
        rainfall_mm_per_hr=rain_val,
        tide_status=tide_norm,
        effective_load=load,
        security_status=status,
        diagnostics=diagnostics,
        flagged_segments=flagged,
        hazards=hazards,
        disclaimer="Based strictly on entered values and deterministic rules; verify official local authorities.",
    )


def recommend_practical_brunswick_route(
    origin: str,
    destination: str,
    zone: str,
    rainfall_mm_per_hr: float,
    tide_status: str = "UNKNOWN",
) -> dict[str, Any]:
    if not isinstance(origin, str) or not origin.strip() or not isinstance(destination, str) or not destination.strip():
        return error_payload("INVALID_ENDPOINTS", "origin and destination are required.")
    if not isinstance(zone, str) or not zone.strip():
        return error_payload("INVALID_ZONE", "zone is required.")
    if not _valid_non_neg(rainfall_mm_per_hr):
        return error_payload("INVALID_RAINFALL", "rainfall_mm_per_hr must be finite and >= 0.")

    tide_norm = tide_status.strip().upper() if isinstance(tide_status, str) else "UNKNOWN"
    if tide_norm not in VALID_TIDE_STATUSES:
        return error_payload("INVALID_TIDE_STATUS", f"tide_status must be one of {sorted(VALID_TIDE_STATUSES)}.")

    rain_val = float(rainfall_mm_per_hr)
    load = _effective_load(rain_val, tide_norm)
    clean_origin = " ".join(origin.strip().split())[:160]
    clean_dest = " ".join(destination.strip().split())[:160]
    clean_zone = " ".join(zone.strip().split())[:160]

    if load >= 40.0 or tide_norm == "FLOOD_STAGE":
        extra = min(45, 20 + int(round(max(0.0, load - 40.0) * 0.4)))
        return ok_payload(
            origin=clean_origin,
            destination=clean_dest,
            recommended_route=(
                f"From {clean_origin} to {clean_dest}: use higher-elevation / main arterial roads "
                f"and bypass low-lying segments in {clean_zone}."
            ),
            avoid_segments=[
                f"{clean_zone} low-lying / marsh-edge segments",
                "Standing-water / flood-prone spurs and low approaches",
            ],
            estimated_extra_minutes=extra,
            pre_departure_advice="Verify official road closures and add extra travel time before departing.",
        )

    if load >= 15.0 or rain_val >= 15.0:
        extra = min(20, 8 + int(round(max(0.0, load - 15.0) * 0.25)))
        return ok_payload(
            origin=clean_origin,
            destination=clean_dest,
            recommended_route=(
                f"From {clean_origin} to {clean_dest}: prefer primary / higher-crown arterial corridors "
                f"over low-lying margin lanes near {clean_zone}."
            ),
            avoid_segments=[
                f"{clean_zone} low-lying margin / ponding lanes",
            ],
            estimated_extra_minutes=extra,
            pre_departure_advice="Allow buffer time before departure and watch for runoff or ponding.",
        )

    return ok_payload(
        origin=clean_origin,
        destination=clean_dest,
        recommended_route=f"From {clean_origin} to {clean_dest}: primary corridor via {clean_zone}.",
        avoid_segments=[],
        estimated_extra_minutes=0,
        pre_departure_advice="Check current weather/tide updates before departure.",
    )

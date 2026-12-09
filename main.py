import argparse
from agents.coordinator import BrunswickCoordinator
from config.settings import SETTINGS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="MarshWatch & TideRoute Brunswick multi-agent CLI"
    )
    parser.add_argument("--alert-id", default="BWK-MARSH-001")
    parser.add_argument("--origin", default="Downtown Brunswick (Lanier Blvd)")
    parser.add_argument(
        "--destination", default="St. Simons Island (via Torras Causeway)"
    )
    parser.add_argument("--zone", default="F.J. Torras Causeway & Marsh Corridor")
    parser.add_argument("--rain", type=float, default=42.0)
    parser.add_argument(
        "--tide",
        default="HIGH_TIDE",
        choices=["NORMAL", "HIGH_TIDE", "KING_TIDE", "FLOOD_STAGE", "UNKNOWN"],
    )
    parser.add_argument("--recipient", default=SETTINGS.default_recipient)
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run deterministic mock round trips without calling Gemini API",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    coordinator = BrunswickCoordinator()
    result = coordinator.run(
        alert_id=args.alert_id,
        origin=args.origin,
        destination=args.destination,
        zone=args.zone,
        rainfall_mm_per_hr=args.rain,
        tide_status=args.tide,
        recipient=args.recipient,
        mock=args.mock,
    )
    print(f"Run ID: {result.run_id} | Turns: {result.turns_used} | Governance: {SETTINGS.compliance_regime}")
    print(result.summary)
    print(f"Traces written to: {SETTINGS.trace_path}")


if __name__ == "__main__":
    main()

from google.genai import types

TOOL_DECLARATIONS: list[types.FunctionDeclaration] = [
    types.FunctionDeclaration(
        name="assess_brunswick_road_security",
        description=(
            "Assess Brunswick marshes and coastal/causeway road security hazards, "
            "flood/caution risk, and flagged segments from rainfall (mm/hr) and "
            "optional tide context."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "zone": types.Schema(
                    type=types.Type.STRING,
                    description=(
                        "Brunswick marsh or corridor zone (e.g., 'Lanier Blvd & "
                        "Marsh Edge', 'F.J. Torras Causeway Corridor', "
                        "'Newcastle St Lowland')"
                    ),
                ),
                "rainfall_mm_per_hr": types.Schema(
                    type=types.Type.NUMBER,
                    description="Rainfall rate in millimeters per hour (>= 0).",
                ),
                "tide_status": types.Schema(
                    type=types.Type.STRING,
                    enum=[
                        "NORMAL",
                        "HIGH_TIDE",
                        "KING_TIDE",
                        "FLOOD_STAGE",
                        "UNKNOWN",
                    ],
                    description="Current coastal/marsh tide condition.",
                ),
            },
            required=["zone", "rainfall_mm_per_hr"],
        ),
    ),
    types.FunctionDeclaration(
        name="recommend_practical_brunswick_route",
        description=(
            "Recommend a practical, passable route between origin and "
            "destination while avoiding flooded or risky marsh/low-lying "
            "segments."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "origin": types.Schema(type=types.Type.STRING, description="Starting location"),
                "destination": types.Schema(type=types.Type.STRING, description="Destination location"),
                "zone": types.Schema(type=types.Type.STRING, description="Primary Brunswick marsh or corridor zone"),
                "rainfall_mm_per_hr": types.Schema(type=types.Type.NUMBER, description="Rainfall rate in mm/hour"),
                "tide_status": types.Schema(
                    type=types.Type.STRING,
                    enum=[
                        "NORMAL",
                        "HIGH_TIDE",
                        "KING_TIDE",
                        "FLOOD_STAGE",
                        "UNKNOWN",
                    ],
                    description="Current coastal/marsh tide condition.",
                ),
            },
            required=["origin", "destination", "zone", "rainfall_mm_per_hr"],
        ),
    ),
    types.FunctionDeclaration(
        name="send_push_notification",
        description=(
            "Send an idempotent push notification summarizing road security "
            "hazards and the practical route without storing personal data."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "alert_id": types.Schema(
                    type=types.Type.STRING,
                    description="Unique alert identifier for idempotency",
                ),
                "title": types.Schema(type=types.Type.STRING, description="Short alert title"),
                "body": types.Schema(
                    type=types.Type.STRING,
                    description=(
                        "Concise notification body covering security warning "
                        "and practical route"
                    ),
                ),
            },
            required=["alert_id", "title", "body"],
        ),
    ),
    types.FunctionDeclaration(
        name="send_advisory_email",
        description=(
            "Send an idempotent advisory email clearly separating SECURITY ROAD "
            "WARNINGS and PRACTICAL ROAD GUIDANCE."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "alert_id": types.Schema(
                    type=types.Type.STRING,
                    description="Unique alert identifier for idempotency",
                ),
                "recipient": types.Schema(type=types.Type.STRING, description="Recipient email address"),
                "subject": types.Schema(type=types.Type.STRING, description="Advisory email subject"),
                "body": types.Schema(
                    type=types.Type.STRING,
                    description=(
                        "Structured email body with Security Road Warnings and "
                        "Practical Road Guidance"
                    ),
                ),
            },
            required=["alert_id", "recipient", "subject", "body"],
        ),
    ),
]

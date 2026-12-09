# MarshWatch & TideRoute Brunswick

[Français](README.fr.md) | [English](README.md)

Multi-agent flood road-safety and practical route advisory system for marshy and low-lying corridors around Brunswick (Golden Isles, Glynn County), built with deterministic guardrails, PII redaction, and 24-hour retention (`RETENTION_HOURS=24`).

---

## Independence & Non-Affiliation Notice

- **Independent Submission:** This project is an independent community contribution. It is **not affiliated with, endorsed by, sponsored by, or officially connected to Google** (or its community programs) **or the Government of Canada** (or the Province of New Brunswick).
- **Community Context:** GDG Brunswick is referenced solely as a community context portal and is not an official emergency, weather, or public-safety authority.
- **Licensing & Compliance:** Licensed under the **Apache License, Version 2.0** (`LICENSE`). Designed to align with Canadian privacy principles (PIPEDA / LPRPDE, New Brunswick RTIPPA / LDIPVP), Côte d'Ivoire digital/data laws (Law No. 2013-450 & Law No. 2013-546), Google YMYL/transparency principles, and strict data minimization.
- **Official Authorities:** Always consult official emergency and public-safety authorities (**911**, **511 NB**, `weather.gc.ca`, `getprepared.gc.ca`, `tides.gc.ca`, `wateroffice.ec.gc.ca`).

---

## System Architecture

```mermaid
flowchart LR
    Client["Web Client (FR/EN i18n)"] -->|"HTTPS (TLS 1.3)"| Nginx["Nginx Reverse Proxy"]
    Nginx --> Web["Node.js 22 Gateway (POST /api/advisory)"]
    Web --> Coord["BrunswickCoordinator (MAX_TURNS=8)"]

    subgraph Agents["Specialized Tools & Guardrails"]
        RoadTool["assess_brunswick_road_security\n(rainfall, tide, effective_load)"]
        RouteTool["recommend_practical_brunswick_route\n(alternative routes & ETA delta)"]
        Dispatcher["AlertDispatcher\n(idempotent push/email, SSRF guard, PII redaction)"]
    end

    Coord --> RoadTool
    Coord --> RouteTool
    Coord --> Dispatcher

    Coord -->|"PII redacted"| Tracer["JSONL Tracer (logs/traces.jsonl)"]
    Coord -->|"24h retention"| DB[("SQLite (marshwatch.db)\ndb/schema.sql")]

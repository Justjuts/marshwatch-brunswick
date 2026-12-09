CREATE TABLE IF NOT EXISTS advisory_runs (
    run_id               VARCHAR(32)  PRIMARY KEY,
    alert_id             VARCHAR(64)  NOT NULL,
    zone                 VARCHAR(160) NOT NULL,
    origin               VARCHAR(160) NOT NULL,
    destination          VARCHAR(160) NOT NULL,
    rainfall_mm_per_hr   NUMERIC(6,2) NOT NULL CHECK (rainfall_mm_per_hr >= 0),
    tide_status          VARCHAR(24)  NOT NULL CHECK (tide_status IN ('NORMAL','HIGH_TIDE','KING_TIDE','FLOOD_STAGE','UNKNOWN')),
    effective_load       NUMERIC(6,2) NOT NULL CHECK (effective_load >= 0),
    security_status      VARCHAR(24)  NOT NULL CHECK (security_status IN ('SAFE','CAUTION','FLOODED_CLOSED')),
    recommended_route    TEXT         NOT NULL,
    estimated_extra_min  INTEGER      NOT NULL DEFAULT 0 CHECK (estimated_extra_min >= 0),
    model_name           VARCHAR(80)  NOT NULL DEFAULT 'gemma-3-4b-it',
    cost_usd             NUMERIC(6,2) NOT NULL DEFAULT 0.00,
    governance_regime    VARCHAR(32)  NOT NULL DEFAULT 'CA-NB-RTIPPA-PIPEDA',
    created_at           TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at           TIMESTAMP    NOT NULL
);

CREATE TABLE IF NOT EXISTS alert_dispatches (
    id                   INTEGER      PRIMARY KEY AUTOINCREMENT,
    run_id               VARCHAR(32)  NOT NULL REFERENCES advisory_runs(run_id) ON DELETE CASCADE,
    alert_id             VARCHAR(64)  NOT NULL,
    channel              VARCHAR(24)  NOT NULL CHECK (channel IN ('push_notification','email')),
    transport            VARCHAR(24)  NOT NULL CHECK (transport IN ('simulated','https_webhook','smtp_starttls')),
    recipient_hash       VARCHAR(128) NOT NULL DEFAULT 'default_ops',
    deduplicated         BOOLEAN      NOT NULL DEFAULT FALSE,
    delivery_status      VARCHAR(24)  NOT NULL CHECK (delivery_status IN ('ok','error')),
    error_code           VARCHAR(64),
    dispatched_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at           TIMESTAMP    NOT NULL,
    UNIQUE (alert_id, channel, recipient_hash)
);

CREATE INDEX IF NOT EXISTS idx_advisory_runs_expires_at ON advisory_runs(expires_at);
CREATE INDEX IF NOT EXISTS idx_alert_dispatches_expires_at ON alert_dispatches(expires_at);

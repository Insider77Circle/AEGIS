-- AEGIS asset-graph extension: baselines, observations, drift.
-- Extends (does not replace) ARTEX's SQLite state store: hosts,
-- endpoints and vulnerability records live in ARTEX's own tables;
-- AEGIS keys everything to the asset id used there.

-- Known-good state. Rows are written ONLY by a human, or by an approved
-- baseline-change proposal executed through guard.approvals. Observed
-- state is never promoted to baseline automatically.
CREATE TABLE IF NOT EXISTS baselines (
    asset_id                    TEXT NOT NULL,
    expected_open_ports         TEXT NOT NULL DEFAULT '[]',  -- JSON array of ints
    authorized_processes        TEXT NOT NULL DEFAULT '[]',  -- JSON array of names
    approved_cert_fingerprints  TEXT NOT NULL DEFAULT '[]',  -- JSON array of sha256 hex
    approved_config_digests     TEXT NOT NULL DEFAULT '{}',  -- JSON object name -> sha256 hex
    auth_boundary_state         TEXT NOT NULL DEFAULT 'unknown',
    patch_state                 TEXT NOT NULL DEFAULT '{}',  -- JSON object cve -> state
    set_by                      TEXT NOT NULL,               -- human id or approval receipt
    set_at                      TEXT NOT NULL,               -- ISO 8601 UTC
    PRIMARY KEY (asset_id)
);

-- Timestamped live-state reads from verification workers.
CREATE TABLE IF NOT EXISTS observations (
    id              INTEGER PRIMARY KEY,
    asset_id        TEXT NOT NULL,
    check_name      TEXT NOT NULL,   -- guard.workers.verify check name
    observed        TEXT NOT NULL,   -- JSON, shape depends on the check
    observed_at     TEXT NOT NULL,   -- ISO 8601 UTC
    worker_run_id   TEXT NOT NULL
);

-- Computed diffs. A drift event is what opens a planner remediation
-- cycle; a matching observation closes silently (no row written).
CREATE TABLE IF NOT EXISTS drift_events (
    id              INTEGER PRIMARY KEY,
    asset_id        TEXT NOT NULL,
    field           TEXT NOT NULL,   -- which baseline field diverged
    expected        TEXT NOT NULL,   -- JSON
    observed        TEXT NOT NULL,   -- JSON
    detected_at     TEXT NOT NULL,   -- ISO 8601 UTC
    observation_id  INTEGER NOT NULL REFERENCES observations(id),
    status          TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'proposed', 'remediated', 'accepted_risk'))
);

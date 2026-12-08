CREATE TABLE placement_retests (
    setup_id bigint PRIMARY KEY REFERENCES clip_setups,
    measured_by bigint NOT NULL REFERENCES users,
    disposition text NOT NULL CHECK (disposition IN ('repeatable','excessive_slip','wide_spread','edge_damage')),
    edge_mark text NOT NULL CHECK (edge_mark IN ('none','crease','tear')),
    inspection_note text NOT NULL,
    observed_at timestamptz NOT NULL DEFAULT now(),
    signed_by bigint REFERENCES users,
    signed_at timestamptz,
    sign_note text,
    CHECK ((signed_at IS NOT NULL) = (signed_by IS NOT NULL AND sign_note IS NOT NULL)),
    CHECK (signed_by IS NULL OR (signed_by <> measured_by AND disposition='repeatable' AND edge_mark='none'))
);
CREATE TABLE retest_readings (
    setup_id bigint NOT NULL REFERENCES placement_retests,
    replicate integer NOT NULL CHECK (replicate BETWEEN 1 AND 5),
    slip_mm double precision NOT NULL CHECK (slip_mm BETWEEN 0 AND 40),
    PRIMARY KEY (setup_id,replicate)
);

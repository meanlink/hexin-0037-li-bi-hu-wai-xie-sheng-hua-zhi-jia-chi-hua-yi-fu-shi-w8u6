CREATE TABLE clip_setups (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    setup_ref text NOT NULL UNIQUE,
    board_code text NOT NULL REFERENCES drawing_boards,
    pad_code text NOT NULL REFERENCES test_pads,
    paper_code text NOT NULL REFERENCES sketch_papers,
    wind_dial double precision NOT NULL CHECK (wind_dial BETWEEN 0.2 AND 3.0),
    slip_limit_mm double precision NOT NULL CHECK (slip_limit_mm BETWEEN 1 AND 15),
    job_id bigint UNIQUE REFERENCES jobs,
    created_by bigint NOT NULL REFERENCES users,
    state text NOT NULL DEFAULT 'queued'
        CHECK (state IN ('queued','shortlist','blocked','held','awaiting_signoff','retest_rejected','signed','issued','returned')),
    selected_pack text,
    model_digest text,
    model_mae double precision CHECK (model_mae >= 0),
    blocked_reason text,
    CHECK ((state = 'blocked') = (blocked_reason IS NOT NULL)),
    CHECK (state IN ('queued','shortlist','blocked') OR selected_pack IS NOT NULL)
);
CREATE TABLE pack_forecasts (
    setup_id bigint NOT NULL REFERENCES clip_setups,
    pack_code text NOT NULL REFERENCES clip_packs,
    slippage_mm double precision CHECK (slippage_mm >= 0),
    reasons text[] NOT NULL DEFAULT '{}',
    PRIMARY KEY (setup_id,pack_code),
    CHECK (slippage_mm IS NOT NULL OR cardinality(reasons) > 0)
);
ALTER TABLE clip_setups ADD FOREIGN KEY (id,selected_pack) REFERENCES pack_forecasts(setup_id,pack_code);

CREATE TABLE setup_allocations (
    setup_id bigint NOT NULL REFERENCES clip_setups,
    bin_code text NOT NULL REFERENCES clip_bins,
    quantity integer NOT NULL CHECK (quantity > 0),
    held_at timestamptz NOT NULL DEFAULT now(),
    released_at timestamptz,
    PRIMARY KEY (setup_id,bin_code)
);

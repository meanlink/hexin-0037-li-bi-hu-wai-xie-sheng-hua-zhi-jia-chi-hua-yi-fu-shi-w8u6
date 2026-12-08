CREATE TABLE slippage_trials (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trial_ref text NOT NULL UNIQUE,
    board_code text NOT NULL REFERENCES drawing_boards,
    pad_code text NOT NULL REFERENCES test_pads,
    paper_code text NOT NULL REFERENCES sketch_papers,
    pack_code text NOT NULL REFERENCES clip_packs,
    series integer NOT NULL CHECK (series BETWEEN 1 AND 100000),
    wind_dial double precision NOT NULL CHECK (wind_dial BETWEEN 0.2 AND 3.0),
    slip_mm double precision NOT NULL CHECK (slip_mm BETWEEN 0 AND 40)
);
CREATE INDEX trials_by_series ON slippage_trials(series,id);

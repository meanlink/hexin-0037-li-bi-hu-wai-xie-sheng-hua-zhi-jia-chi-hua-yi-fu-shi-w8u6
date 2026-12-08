CREATE TABLE drawing_boards (
    code text PRIMARY KEY,
    label text NOT NULL,
    board_span_cm integer NOT NULL CHECK (board_span_cm BETWEEN 18 AND 80),
    edge_margin_mm integer NOT NULL CHECK (edge_margin_mm BETWEEN 5 AND 30),
    grip_limit_cn integer NOT NULL CHECK (grip_limit_cn BETWEEN 100 AND 2000)
);
CREATE TABLE test_pads (
    code text PRIMARY KEY,
    label text NOT NULL,
    friction_index double precision NOT NULL CHECK (friction_index BETWEEN 0 AND 1)
);
CREATE TABLE sketch_papers (
    code text PRIMARY KEY,
    label text NOT NULL,
    caliper_um integer NOT NULL CHECK (caliper_um BETWEEN 65 AND 900),
    coating_index double precision NOT NULL CHECK (coating_index BETWEEN 0 AND 1),
    blank_edge_mm integer NOT NULL CHECK (blank_edge_mm BETWEEN 4 AND 30)
);
CREATE TABLE clip_bins (
    code text PRIMARY KEY,
    unit_grip_cn integer NOT NULL CHECK (unit_grip_cn BETWEEN 20 AND 1000),
    jaw_depth_mm integer NOT NULL CHECK (jaw_depth_mm BETWEEN 3 AND 35),
    total_count integer NOT NULL CHECK (total_count >= 0),
    held_count integer NOT NULL DEFAULT 0 CHECK (held_count BETWEEN 0 AND total_count)
);
CREATE TABLE clip_packs (
    code text PRIMARY KEY,
    label text NOT NULL
);
CREATE TABLE clip_components (
    pack_code text NOT NULL REFERENCES clip_packs,
    bin_code text NOT NULL REFERENCES clip_bins,
    quantity integer NOT NULL CHECK (quantity BETWEEN 1 AND 8),
    mount_span_mm integer NOT NULL CHECK (mount_span_mm BETWEEN 30 AND 500),
    PRIMARY KEY (pack_code,bin_code)
);

from itertools import product
from random import Random

BOARDS = (
    ("BOARD-SLIM", "窄幅便携画板", 30, 12, 750),
    ("BOARD-WIDE", "宽幅习作画板", 44, 21, 1100),
)
PADS = (
    ("PAD-CORK", "软木垫", 0.74), ("PAD-FELT", "绒布垫", 0.36), ("PAD-MESH", "格网垫", 0.58),
    ("PAD-NEW", "未复试样垫", 0.56),
)
PAPERS = (
    ("SHEET-GRAY", "灰纹薄稿纸", 135, 0.18, 9), ("SHEET-WHITE", "白色厚绘图纸", 290, 0.61, 16),
)
BINS = (
    ("CLIP-SHORT", 110, 5, 10), ("CLIP-GRIP", 220, 8, 2), ("CLIP-DEEP", 410, 15, 6),
)
PACKS = (
    ("PACK-NARROW", "短颚双夹", (("CLIP-SHORT", 2, 85),)),
    ("PACK-TWIN", "加衬双夹", (("CLIP-GRIP", 2, 180),)),
    ("PACK-MIX", "分布式混夹", (("CLIP-SHORT", 3, 140), ("CLIP-GRIP", 1, 160))),
    ("PACK-DEEP", "深颚双夹", (("CLIP-DEEP", 2, 210),)),
)
FAN_SETTINGS = (0.35, 0.78, 1.12, 1.55, 1.92, 2.65)


def seed(conn):
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO drawing_boards(code,label,board_span_cm,edge_margin_mm,grip_limit_cn) VALUES (%s,%s,%s,%s,%s) "
            "ON CONFLICT (code) DO NOTHING", BOARDS,
        )
        cursor.executemany(
            "INSERT INTO test_pads(code,label,friction_index) VALUES (%s,%s,%s) ON CONFLICT (code) DO NOTHING", PADS,
        )
        cursor.executemany(
            "INSERT INTO sketch_papers(code,label,caliper_um,coating_index,blank_edge_mm) VALUES (%s,%s,%s,%s,%s) "
            "ON CONFLICT (code) DO NOTHING", PAPERS,
        )
        cursor.executemany(
            "INSERT INTO clip_bins(code,unit_grip_cn,jaw_depth_mm,total_count) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT (code) DO NOTHING", BINS,
        )
        cursor.executemany(
            "INSERT INTO clip_packs(code,label) VALUES (%s,%s) ON CONFLICT (code) DO NOTHING",
            [(code, label) for code, label, _components in PACKS],
        )
        cursor.executemany(
            "INSERT INTO clip_components(pack_code,bin_code,quantity,mount_span_mm) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT (pack_code,bin_code) DO NOTHING",
            [(code, bin_code, qty, span) for code, _label, parts in PACKS for bin_code, qty, span in parts],
        )
        cursor.executemany(
            "INSERT INTO slippage_trials(trial_ref,board_code,pad_code,paper_code,pack_code,series,wind_dial,slip_mm) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (trial_ref) DO NOTHING", trial_samples(),
        )


def trial_samples():
    rng = Random(202637)
    grip_by_clip = {code: unit for code, unit, _, _ in BINS}
    cases = list(product(BOARDS, PADS[:3], PAPERS, PACKS))
    for series, dial in enumerate(FAN_SETTINGS, 1):
        for index, (board, pad, paper, pack) in enumerate(cases, 1):
            grip = sum(grip_by_clip[stock] * units for stock, units, _span in pack[2]) / 100
            span = max(distance for _stock, _units, distance in pack[2]) / 10
            base = (2.8 + dial * 2.3 + 0.4 * dial ** 2 + 0.045 * board[2] + 1.15 * paper[3]
                    - 1.6 * pad[2] - 0.52 * grip - 0.065 * span - 0.003 * paper[2]
                    + 0.23 * dial * paper[3])
            outlier = 8.5 if (series * 7 + index) % 21 == 0 else 0
            measured = max(0.12, base + rng.uniform(-0.30, 0.30) + outlier)
            yield f"SLIP-{series:02}-{index:03}", board[0], pad[0], paper[0], pack[0], series, dial, round(measured, 3)

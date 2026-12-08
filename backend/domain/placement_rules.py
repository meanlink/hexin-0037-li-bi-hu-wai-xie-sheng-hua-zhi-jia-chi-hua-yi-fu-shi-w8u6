from collections import defaultdict


def coverage_key(record, pack_code):
    return record["board_code"], record["pad_code"], record["paper_code"], pack_code


def wind_dial_ranges(trials):
    grouped = defaultdict(list)
    for trial in trials:
        grouped[coverage_key(trial, trial["pack_code"])].append(trial["wind_dial"])
    return {key: (min(values), max(values)) for key, values in grouped.items() if len(values) >= 4}


def hard_exclusions(placement, pack, wind_dial, ranges):
    observed = ranges.get(coverage_key(placement, pack["pack_code"]))
    reasons = []
    if pack["grip_cn"] > placement["grip_limit_cn"]:
        reasons.append("grip_exceeds_board_mock_limit")
    if pack["jaw_depth_mm"] > min(placement["edge_margin_mm"], placement["blank_edge_mm"]):
        reasons.append("jaw_exceeds_protected_page_edge")
    if pack["mount_span_mm"] > placement["board_span_cm"] * 10:
        reasons.append("clip_span_exceeds_board_width")
    if observed is None:
        reasons.append("no_calibrated_board_pad_paper_pack_support")
    elif not observed[0] <= wind_dial <= observed[1]:
        reasons.append("wind_dial_outside_observed_range")
    return reasons


def disposition(samples, limit, edge_mark):
    if edge_mark != "none":
        return "edge_damage"
    if max(samples) - min(samples) > 3:
        return "wide_spread"
    if max(samples) > limit:
        return "excessive_slip"
    return "repeatable"

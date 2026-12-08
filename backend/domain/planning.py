from domain import calibration, equipment, placement_rules, robust_fit, setup_store


def calculate(conn, setup_id):
    job = setup_store.setup(conn, setup_id, lock=True)
    if job["state"] != "queued":
        return {"setup_id": setup_id, "state": job["state"], "processed": False}
    placement = equipment.placement(conn, job["board_code"], job["pad_code"], job["paper_code"])
    trials = calibration.history(conn)
    try:
        model, meta = robust_fit.fit(trials)
    except robust_fit.TrialCoverage as gap:
        return complete(conn, setup_id, [], str(gap))
    limits = placement_rules.wind_dial_ranges(trials)
    forecasts = []
    for pack in equipment.pack_geometry(conn):
        reasons = placement_rules.hard_exclusions(placement, pack, job["wind_dial"], limits)
        slippage = None
        if not reasons:
            slippage = robust_fit.forecast(model, {**placement, **pack, "wind_dial": job["wind_dial"]})
            if slippage > job["slip_limit_mm"]:
                reasons.append("predicted_slippage_exceeds_workshop_limit")
        forecasts.append({"pack": pack["pack_code"], "slippage_mm": slippage, "reasons": reasons})
    reason = None if any(not row["reasons"] for row in forecasts) else "no_pack_passes_calibration_and_slippage_rules"
    return complete(conn, setup_id, forecasts, reason, meta)


def complete(conn, setup_id, forecasts, reason, meta=None):
    outcome = "blocked" if reason else "shortlist"
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO pack_forecasts(setup_id,pack_code,slippage_mm,reasons) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT (setup_id,pack_code) DO UPDATE SET "
            "slippage_mm=EXCLUDED.slippage_mm,reasons=EXCLUDED.reasons",
            [(setup_id, row["pack"], row["slippage_mm"], row["reasons"]) for row in forecasts],
        )
    conn.execute(
        "UPDATE clip_setups SET state=%s,blocked_reason=%s,model_digest=%s,model_mae=%s WHERE id=%s",
        (outcome, reason, meta["digest"] if meta else None,
         meta["heldout_median_absolute_error"] if meta else None, setup_id),
    )
    return {"setup_id": setup_id, "state": outcome, "reason": reason, "forecasts": forecasts, "model": meta}

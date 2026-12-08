from core.errors import DomainError
from domain import placement_rules, setup_store, stockroom
from domain.contracts import RetestIn


def record(conn, row, body: RetestIn, actor):
    if row["state"] != "held":
        raise DomainError(409, "Hold the selected pack before recording its physical mock retest")
    decision = placement_rules.disposition(body.readings_mm, row["slip_limit_mm"], body.edge_mark)
    conn.execute(
        "INSERT INTO placement_retests(setup_id,measured_by,disposition,edge_mark,inspection_note) VALUES (%s,%s,%s,%s,%s)",
        (row["id"], actor, decision, body.edge_mark, body.note),
    )
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO retest_readings(setup_id,replicate,slip_mm) VALUES (%s,%s,%s)",
            [(row["id"], number, sample) for number, sample in enumerate(body.readings_mm, 1)],
        )
    result = "awaiting_signoff" if decision == "repeatable" else "retest_rejected"
    if result == "retest_rejected":
        stockroom.release(conn, row["id"])
    conn.execute("UPDATE clip_setups SET state=%s WHERE id=%s", (result, row["id"]))
    return setup_store.detail(conn, row["id"])


def sign(conn, row, note, actor):
    if row["state"] != "awaiting_signoff":
        raise DomainError(409, "Only a repeatable retest can receive signoff")
    report = conn.execute(
        "SELECT measured_by FROM placement_retests WHERE setup_id=%s", (row["id"],),
    ).fetchone()
    if report["measured_by"] == actor:
        raise DomainError(409, "A different user must review the mock retest")
    conn.execute(
        "UPDATE placement_retests SET signed_by=%s,signed_at=now(),sign_note=%s WHERE setup_id=%s",
        (actor, note, row["id"]),
    )
    conn.execute("UPDATE clip_setups SET state='signed' WHERE id=%s", (row["id"],))
    return setup_store.detail(conn, row["id"])

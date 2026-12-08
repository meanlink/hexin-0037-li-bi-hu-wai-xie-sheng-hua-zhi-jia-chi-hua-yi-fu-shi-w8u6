from core.jobs import enqueue
from domain import equipment
from domain.contracts import SetupIn


def open_setup(conn, body: SetupIn, actor):
    equipment.placement(conn, body.board_code, body.pad_code, body.paper_code)
    row = conn.execute(
        "INSERT INTO clip_setups(setup_ref,board_code,pad_code,paper_code,wind_dial,slip_limit_mm,created_by) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id,state",
        (body.setup_ref, body.board_code, body.pad_code, body.paper_code, body.wind_dial, body.slip_limit_mm, actor),
    ).fetchone()
    job = enqueue(conn, "fit_drawing_page_slip", {"setup_id": row["id"]})
    conn.execute("UPDATE clip_setups SET job_id=%s WHERE id=%s", (job["id"], row["id"]))
    return {**row, "job_id": job["id"]}

from domain import equipment
from domain.contracts import TrialIn


def record(conn, body: TrialIn):
    equipment.placement(conn, body.board_code, body.pad_code, body.paper_code)
    return conn.execute(
        "INSERT INTO slippage_trials(trial_ref,board_code,pad_code,paper_code,pack_code,series,wind_dial,slip_mm) "
        "VALUES (%(trial_ref)s,%(board_code)s,%(pad_code)s,%(paper_code)s,%(pack_code)s,%(series)s,%(wind_dial)s,"
        "%(slip_mm)s) RETURNING *", body.model_dump(),
    ).fetchone()


def history(conn):
    return conn.execute(
        """WITH geometry AS (
               SELECT c.pack_code,SUM(c.quantity*b.unit_grip_cn) AS grip_cn,MAX(c.mount_span_mm) AS mount_span_mm
               FROM clip_components c JOIN clip_bins b ON b.code=c.bin_code GROUP BY c.pack_code
           ), recent AS (
               SELECT * FROM slippage_trials ORDER BY series DESC,id DESC LIMIT 800
           )
           SELECT t.trial_ref,t.board_code,t.pad_code,t.paper_code,t.pack_code,t.series,t.wind_dial,t.slip_mm,
                  b.board_span_cm,p.friction_index,q.coating_index,q.caliper_um,g.grip_cn,g.mount_span_mm
           FROM recent t JOIN drawing_boards b ON b.code=t.board_code JOIN test_pads p ON p.code=t.pad_code
           JOIN sketch_papers q ON q.code=t.paper_code JOIN geometry g ON g.pack_code=t.pack_code
           ORDER BY t.series,t.id""",
    ).fetchall()

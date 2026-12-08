from core.errors import DomainError


def setup(conn, setup_id, *, lock=False):
    query = "SELECT * FROM clip_setups WHERE id=%s"
    if lock:
        query += " FOR UPDATE"
    row = conn.execute(query, (setup_id,)).fetchone()
    if row is None:
        raise DomainError(404, "Drawing board setup not found")
    return row


def detail(conn, setup_id):
    row = conn.execute(
        """SELECT s.*,
                  COALESCE((SELECT jsonb_agg(to_jsonb(f)-'setup_id' ORDER BY f.slippage_mm NULLS LAST, f.pack_code)
                            FROM pack_forecasts f WHERE f.setup_id=s.id),'[]'::jsonb) AS forecasts,
                  COALESCE((SELECT jsonb_agg(to_jsonb(a)-'setup_id' ORDER BY a.bin_code)
                            FROM setup_allocations a WHERE a.setup_id=s.id),'[]'::jsonb) AS allocations,
                  (SELECT to_jsonb(r)-'setup_id' || jsonb_build_object(
                      'readings_mm', ARRAY(SELECT m.slip_mm FROM retest_readings m
                                           WHERE m.setup_id=r.setup_id ORDER BY replicate))
                   FROM placement_retests r WHERE r.setup_id=s.id) AS retest
           FROM clip_setups s WHERE s.id=%s""", (setup_id,),
    ).fetchone()
    if row is None:
        raise DomainError(404, "Drawing board setup not found")
    return row


def browse(conn, state):
    if state:
        return conn.execute(
            "SELECT * FROM clip_setups WHERE state=%s ORDER BY id DESC LIMIT 100", (state,),
        ).fetchall()
    return conn.execute("SELECT * FROM clip_setups ORDER BY id DESC LIMIT 100").fetchall()

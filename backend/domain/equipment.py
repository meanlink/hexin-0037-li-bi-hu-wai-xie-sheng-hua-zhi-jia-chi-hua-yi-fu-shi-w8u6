from core.errors import DomainError


def placement(conn, board_code, pad_code, paper_code):
    row = conn.execute(
        """SELECT b.code AS board_code,b.board_span_cm,b.edge_margin_mm,b.grip_limit_cn,
                  p.code AS pad_code,p.friction_index,g.code AS paper_code,g.caliper_um,g.coating_index,g.blank_edge_mm
           FROM drawing_boards b CROSS JOIN test_pads p CROSS JOIN sketch_papers g
           WHERE b.code=%s AND p.code=%s AND g.code=%s""", (board_code, pad_code, paper_code),
    ).fetchone()
    if row is None:
        raise DomainError(404, "Drawing board, pad, or paper grade is not registered")
    return row


def pack_geometry(conn):
    return conn.execute(
        """SELECT p.code AS pack_code,p.label,SUM(c.quantity*b.unit_grip_cn) AS grip_cn,
                  MAX(c.mount_span_mm) AS mount_span_mm,MAX(b.jaw_depth_mm) AS jaw_depth_mm
           FROM clip_packs p JOIN clip_components c ON c.pack_code=p.code
           JOIN clip_bins b ON b.code=c.bin_code GROUP BY p.code,p.label ORDER BY p.code""",
    ).fetchall()


def catalog(conn):
    return {
        "boards": conn.execute("SELECT * FROM drawing_boards ORDER BY code").fetchall(),
        "test_pads": conn.execute("SELECT * FROM test_pads ORDER BY code").fetchall(),
        "paper_grades": conn.execute("SELECT * FROM sketch_papers ORDER BY code").fetchall(),
        "clip_packs": pack_geometry(conn),
    }


def stock(conn):
    return conn.execute(
        "SELECT code,unit_grip_cn,jaw_depth_mm,total_count,held_count,total_count-held_count AS available_count "
        "FROM clip_bins ORDER BY code",
    ).fetchall()

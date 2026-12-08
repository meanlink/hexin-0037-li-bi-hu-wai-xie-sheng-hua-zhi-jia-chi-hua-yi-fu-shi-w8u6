from core.errors import DomainError
from domain import setup_store


def hold(conn, row, pack_code):
    if row["state"] != "shortlist":
        raise DomainError(409, "Only a shortlisted setup can reserve a pack")
    recommendation = conn.execute(
        "SELECT reasons FROM pack_forecasts WHERE setup_id=%s AND pack_code=%s", (row["id"], pack_code),
    ).fetchone()
    if recommendation is None or recommendation["reasons"]:
        raise DomainError(409, "This pack is outside the setup shortlist")
    bins = conn.execute(
        "SELECT b.code,b.total_count-b.held_count AS available,c.quantity "
        "FROM clip_bins b JOIN clip_components c ON c.bin_code=b.code "
        "WHERE c.pack_code=%s ORDER BY b.code FOR UPDATE OF b", (pack_code,),
    ).fetchall()
    unavailable = [entry["code"] for entry in bins if entry["available"] < entry["quantity"]]
    if unavailable:
        raise DomainError(409, "Insufficient unheld clips: " + ", ".join(unavailable))
    for entry in bins:
        conn.execute(
            "INSERT INTO setup_allocations(setup_id,bin_code,quantity) VALUES (%s,%s,%s)",
            (row["id"], entry["code"], entry["quantity"]),
        )
        conn.execute("UPDATE clip_bins SET held_count=held_count+%s WHERE code=%s", (entry["quantity"], entry["code"]))
    conn.execute("UPDATE clip_setups SET selected_pack=%s,state='held' WHERE id=%s", (pack_code, row["id"]))
    return setup_store.detail(conn, row["id"])


def release(conn, setup_id):
    bins = conn.execute(
        "SELECT b.code,a.quantity FROM clip_bins b JOIN setup_allocations a ON a.bin_code=b.code "
        "WHERE a.setup_id=%s AND a.released_at IS NULL ORDER BY b.code FOR UPDATE OF b", (setup_id,),
    ).fetchall()
    for entry in bins:
        conn.execute("UPDATE clip_bins SET held_count=held_count-%s WHERE code=%s", (entry["quantity"], entry["code"]))
    conn.execute("UPDATE setup_allocations SET released_at=now() WHERE setup_id=%s AND released_at IS NULL", (setup_id,))


def issue(conn, row):
    if row["state"] != "signed":
        raise DomainError(409, "The measured setup needs an independent signoff before issue")
    return conn.execute("UPDATE clip_setups SET state='issued' WHERE id=%s RETURNING *", (row["id"],)).fetchone()


def accept_return(conn, row):
    if row["state"] != "issued":
        raise DomainError(409, "Only an issued placement pack can return to stock")
    release(conn, row["id"])
    conn.execute("UPDATE clip_setups SET state='returned' WHERE id=%s", (row["id"],))
    return setup_store.detail(conn, row["id"])

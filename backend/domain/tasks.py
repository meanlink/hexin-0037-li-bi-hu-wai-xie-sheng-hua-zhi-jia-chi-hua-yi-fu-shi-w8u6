from core.errors import DomainError
from domain.planning import calculate


def run(conn, kind, payload):
    if kind == "fit_drawing_page_slip":
        return calculate(conn, payload["setup_id"])
    raise DomainError(400, "Unknown worker calculation")

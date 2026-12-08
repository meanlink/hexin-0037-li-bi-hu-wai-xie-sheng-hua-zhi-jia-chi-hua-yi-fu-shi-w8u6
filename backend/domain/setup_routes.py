from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import retests, setup_intake, setup_store, stockroom
from domain.contracts import AllocationIn, RetestIn, SetupIn, SetupState, SignIn

router = APIRouter(prefix="/setups", tags=["Page retention setups and class checkout"])


@router.get("")
def browse(state: SetupState | None = None, _user=Depends(allow())):
    with transaction() as conn:
        return setup_store.browse(conn, state)


@router.get("/{setup_id}")
def detail(setup_id: int, _user=Depends(allow())):
    with transaction() as conn:
        return setup_store.detail(conn, setup_id)


@router.post("", status_code=202)
def open_setup(body: SetupIn, user=Depends(allow("operator"))):
    with transaction() as conn:
        return setup_intake.open_setup(conn, body, user["id"])


@router.post("/{setup_id}/hold")
def hold(setup_id: int, body: AllocationIn, _user=Depends(allow("operator"))):
    with transaction() as conn:
        return stockroom.hold(conn, setup_store.setup(conn, setup_id, lock=True), body.pack_code)


@router.post("/{setup_id}/retest")
def retest(setup_id: int, body: RetestIn, user=Depends(allow("operator"))):
    with transaction() as conn:
        return retests.record(conn, setup_store.setup(conn, setup_id, lock=True), body, user["id"])


@router.post("/{setup_id}/sign")
def sign(setup_id: int, body: SignIn, user=Depends(allow("admin"))):
    with transaction() as conn:
        return retests.sign(conn, setup_store.setup(conn, setup_id, lock=True), body.note, user["id"])


@router.post("/{setup_id}/issue")
def issue(setup_id: int, _user=Depends(allow("operator"))):
    with transaction() as conn:
        return stockroom.issue(conn, setup_store.setup(conn, setup_id, lock=True))


@router.post("/{setup_id}/return")
def return_pack(setup_id: int, _user=Depends(allow("operator"))):
    with transaction() as conn:
        return stockroom.accept_return(conn, setup_store.setup(conn, setup_id, lock=True))

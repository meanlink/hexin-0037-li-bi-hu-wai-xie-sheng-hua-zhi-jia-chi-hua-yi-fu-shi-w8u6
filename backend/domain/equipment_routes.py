from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import calibration, equipment
from domain.contracts import TrialIn

router = APIRouter(tags=["Paper, clips, and desk trials"])


@router.get("/equipment")
def catalog(_user=Depends(allow())):
    with transaction() as conn:
        return equipment.catalog(conn)


@router.get("/stock")
def stock(_user=Depends(allow())):
    with transaction() as conn:
        return equipment.stock(conn)


@router.post("/calibrations", status_code=201)
def add_calibration(body: TrialIn, _user=Depends(allow("admin"))):
    with transaction() as conn:
        return calibration.record(conn, body)

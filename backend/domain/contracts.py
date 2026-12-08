from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Code = Annotated[str, Field(min_length=3, max_length=32, pattern=r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")]
Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=240)]
WindDial = Annotated[float, Field(ge=0.2, le=3.0, allow_inf_nan=False)]
Slippage = Annotated[float, Field(ge=0, le=40, allow_inf_nan=False)]
SetupState = Literal[
    "queued", "shortlist", "blocked", "held", "awaiting_signoff", "retest_rejected", "signed", "issued", "returned",
]


class TrialIn(BaseModel):
    trial_ref: Code
    board_code: Code
    pad_code: Code
    paper_code: Code
    pack_code: Code
    series: int = Field(ge=1, le=100000)
    wind_dial: WindDial
    slip_mm: Slippage


class SetupIn(BaseModel):
    setup_ref: Code
    board_code: Code
    pad_code: Code
    paper_code: Code
    wind_dial: WindDial
    slip_limit_mm: float = Field(ge=1, le=15, allow_inf_nan=False)


class AllocationIn(BaseModel):
    pack_code: Code


class RetestIn(BaseModel):
    readings_mm: list[Slippage] = Field(min_length=3, max_length=5)
    edge_mark: Literal["none", "crease", "tear"]
    note: Note


class SignIn(BaseModel):
    note: Note

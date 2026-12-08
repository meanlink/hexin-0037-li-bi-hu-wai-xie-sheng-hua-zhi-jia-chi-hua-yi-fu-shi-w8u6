from core import thread_env  # noqa: F401  # must precede numpy import

import numpy as np


def matrix(records):
    return np.asarray([
        [
            row["board_span_cm"], row["caliper_um"], row["friction_index"], row["coating_index"],
            row["wind_dial"], row["grip_cn"] / 100, row["mount_span_mm"] / 10,
        ]
        for row in records
    ], dtype=float)

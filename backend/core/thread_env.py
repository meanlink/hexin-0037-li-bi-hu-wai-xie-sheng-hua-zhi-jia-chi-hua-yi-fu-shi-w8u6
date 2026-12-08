"""Thread defaults for the calibration model.

The batch path performs many small polynomial/Huber fits in one worker (or
pytest) process. Letting the bundled BLAS runtime spawn one thread per CPU
makes these tiny matrix operations much slower under CPU oversubscription.
Import this module before numpy/sklearn so the variables are read at BLAS
runtime load; existing explicit settings (e.g. the container Dockerfile) win.
"""

import os

for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

"""One thread per run. Several runs share the machine, and the number of threads must not touch a result."""
import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"  # read by the libraries when they load, so this comes before them

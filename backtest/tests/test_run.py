"""Helpers of the event-table builder."""
import numpy as np

from screenbt import run


def test_ragged_rows_keeps_the_finite_values_inside_the_mask_row_by_row():
    v = np.array([[1.0, np.nan, 3.0], [4.0, 5.0, 6.0], [np.nan, np.nan, 9.0]])
    m = np.array([[True, True, True], [False, False, False], [True, True, False]])
    val, ptr = run.ragged_rows(m, v)
    assert ptr.tolist() == [0, 2, 2, 2]
    assert val.tolist() == [1.0, 3.0] and val.dtype == np.float32

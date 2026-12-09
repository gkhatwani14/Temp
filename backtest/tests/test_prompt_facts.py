"""Counts quoted in the lists of problems in the prompt texts."""
from __future__ import annotations

import numpy as np

from screenbt import prompt_facts as pf


def test_runs_counts_uninterrupted_stretches():
    lab = np.array(["R1", "R1", "R2", "R1", "R4", "R4", "R4", "R1"], dtype=object)
    assert pf.runs(lab, "R1").tolist() == [2, 1, 1]
    assert pf.runs(lab, "R4").tolist() == [3]
    assert pf.runs(lab, "R3").tolist() == []
    assert pf.runs(np.array(["R2"] * 4, dtype=object), "R2").tolist() == [4]

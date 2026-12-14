"""Reuse the pinned directed scalar arithmetic without changing its source."""
import importlib.util
from pathlib import Path

path=Path(__file__).resolve().parent.parent/'spinning-torsion-v1/intervals.py'
spec=importlib.util.spec_from_file_location('prestress_retained_intervals',path)
retained=importlib.util.module_from_spec(spec);spec.loader.exec_module(retained)
I,pi_bounds,trig_box=retained.I,retained.pi_bounds,retained.trig_box

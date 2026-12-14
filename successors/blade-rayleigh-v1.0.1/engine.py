"""Reuse the unchanged frozen v1 physics and numerical kernels."""
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parent.parent/'blade-rayleigh-v1/engine.py'
spec=importlib.util.spec_from_file_location('preserved_rayleigh_v1_engine',path)
original=importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
def __getattr__(name):return getattr(original,name)

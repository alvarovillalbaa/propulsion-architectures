"""Read the pinned beam lineage and load existing polynomial primitives."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SPIN = HERE.with_name("blade-balanced-spin-v1")
TOLERANCE = HERE.with_name("blade-rigidity-tolerance-v1")
RECEIPT = OWNER / "docs/results/2026/11-27/blade-rigidity-tolerance-verification.json"

sys.path.insert(0, str(TOLERANCE))
from run_tolerance import bind, check_freeze
sys.path.pop(0)

sys.path.insert(0, str(SPIN))
import run as spin
import certificate as beam
from audit import pi_control, translate
from run import claim, digest, encode, need, read
sys.path.pop(0)


def source(plan):
    need(digest(RECEIPT) == plan["rigidity_receipt_sha256"], "pinned rigidity receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS", "accepted rigidity lineage")
    pins = receipt["files_sha256"]
    spin.check_pins(pins)
    prior = read(TOLERANCE / "protocol.json")
    check_freeze(prior, pins[str((TOLERANCE / "freeze.json").relative_to(OWNER))])
    parent, steady = bind(prior)
    quality, models = spin.inputs(parent)
    return quality, models, parent, steady

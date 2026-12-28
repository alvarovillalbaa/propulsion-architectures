"""Exposed software fixtures and independent analytic checks; no main capture."""

from copy import deepcopy
from decimal import Decimal as D, getcontext, localcontext, ROUND_DOWN
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import unittest

import pressure_conditioning as m

HERE = Path(__file__).resolve().parent


class ConditioningTests(unittest.TestCase):
    def fixture(self, index=0):
        pin = m.source_contract()["fixture_pins"][index]
        raw = (HERE/pin["path"]).read_bytes()
        self.assertEqual(len(raw), pin["bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), pin["raw_sha256"])
        return raw, pin["raw_sha256"]

    def run_fixture(self, index=0, profile="reversible"):
        return m.evaluate(*self.fixture(index), profile)

    def forge(self, change, index=1):
        packet = json.loads(self.fixture(index)[0])
        change(packet)
        packet["payload_id"] = m.digest({k:v for k,v in packet.items() if k != "payload_id"})
        raw = m.canonical(packet)
        return raw, m.raw_sha(raw)

    def test_reference_zero_conditioning_and_no_promotion(self):
        a, b = self.run_fixture(), self.run_fixture(profile="lossy")
        self.assertEqual(a["work_heat_entropy"], b["work_heat_entropy"])
        self.assertEqual(a["work_heat_entropy"]["conditioning_loss_J_mol"], "0")
        self.assertFalse(a["physical_validation"])
        self.assertEqual(a["global_aircraft_feasibility"], "unknown")
        self.assertEqual(a["calculation_sha256"], m.digest({k:v for k,v in a.items() if k != "calculation_sha256"}))

    def test_all_high_analytic_loss_and_sign(self):
        with localcontext(m.CONTEXT.copy()):
            a, b = self.run_fixture(1), self.run_fixture(1, "lossy")
            x = D("8.31446261815324")*700*D(10).ln()
            w = b["work_heat_entropy"]
            self.assertLess(abs(D(w["conditioning_loss_J_mol"])-D("0.575")*x), D("1e-60"))
            self.assertLess(abs(D(a["work_heat_entropy"]["conditioning_reversible_work_input_J_mol"])-x/2), D("1e-60"))
            self.assertEqual([leg["mode"] for leg in b["conditioning_legs"]], ["compression","compression","expansion"])
            self.assertLess(D(b["conditioning_legs"][2]["heat_rejected_J_mol"]), 0)
            self.assertGreater(D(w["conditioning_loss_J_mol"]), 0)
            self.assertLess(abs(D(w["net_available_work_J_mol"])-D(w["standard_reaction_work_J_mol"])+D(w["conditioning_loss_J_mol"])), D("1e-60"))

    def test_six_pressure_leg_oracles(self):
        # Separate T600 analytic helper checks, not the registered18-output matrix.
        factors = {"reference":"0", "all_low":"0.55", "all_high":"0.575", "hydrogen_high":"0.25", "oxygen_high":"0.125", "water_high":"0.2"}
        with localcontext(m.CONTEXT.copy()):
            contract = m.source_contract(); x=D("8.31446261815324")*600*D(10).ln()
            for profile, factor in factors.items():
                p = contract["requests"]["T500-"+profile]["conditions"]["species_pressures_Pa"]
                legs = [m.conditioning_leg(sid,n,D(600),pin,pout,D("8.31446261815324"),m.WORK_PROFILES["lossy"])
                        for sid,n,pin,pout in [("H2_g",D(1),D(100000),D(p["H2_g"])),("O2_g",D("0.5"),D(100000),D(p["O2_g"])),("H2O_g",D(1),D(p["H2O_g"]),D(100000))]]
                self.assertLess(abs(sum((D(l["loss_J_mol"]) for l in legs),D(0))-D(factor)*x),D("1e-60"),profile)

    def test_shomate_enthalpy_entropy_derivatives_and_reference(self):
        with localcontext(m.CONTEXT.copy()):
            card=m.source_contract()["reference_card"]
            for sid,spec in card["species"].items():
                branch=spec["branches"][0]; t=D(600); step=D("0.0001")
                low,mid,high=(m.shomate(branch,t+k*step) for k in (-1,0,1))
                self.assertLess(abs((high["h_J_mol"]-low["h_J_mol"])/(2*step)-mid["cp_J_mol_K"]),D("1e-10"))
                self.assertLess(abs((high["s_standard_J_mol_K"]-low["s_standard_J_mol_K"])/(2*step)-mid["cp_J_mol_K"]/t),D("1e-12"))
                if sid != "H2O_g": self.assertNotEqual(mid["h_J_mol"],0)
            self.assertEqual(m.shomate(card["species"]["H2O_g"]["branches"][0],D(500))["h_reference_298_J_mol"],D("-241826.4"))
            m.shomate(card["species"]["H2_g"]["branches"][0],D(1000))

    def test_oxygen_upper_branch_at700_and_coherent_branch_tamper(self):
        self.assertEqual(self.run_fixture(1)["verified_species"][1]["coefficient_branch_id"],"O2-700-2000")
        def change(p): p["species_ledger"][1]["coefficient_branch_id"]="O2-100-700"
        with self.assertRaisesRegex(ValueError,"branch/source"): m.evaluate(*self.forge(change),"reversible")

    def test_coherent_old_water_anchor_refuses(self):
        def change(p): p["species_ledger"][2]["shomate_coefficients"]["H"]="-241.826"
        with self.assertRaisesRegex(ValueError,"branch/source"): m.evaluate(*self.forge(change),"reversible")

    def test_repin_cannot_hide_pressure_entropy_or_mass_forgery(self):
        for field in ("s_actual_J_mol_K","h_J_mol","cp_J_mol_K","activity","chemical_potential_J_mol"):
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError,"arithmetic differs"):
                    m.evaluate(*self.forge(lambda p:p["species_ledger"][0].update({field:"1"})),"reversible")
        with self.assertRaisesRegex(ValueError,"mass convention"):
            m.evaluate(*self.forge(lambda p:p["mass_ledger"].update(H2O_product_g="18")),"reversible")

    def test_raw_source_units_and_request_binding(self):
        raw,sha=self.fixture()
        with self.assertRaisesRegex(ValueError,"raw payload binding"): m.evaluate(raw,"0"*64,"reversible")
        for change in (lambda p:p["source"].update(implementation_sha256="0"*64),lambda p:p["units"].update(pressure="bar"),lambda p:p["conditions"].update(temperature_K="600")):
            with self.assertRaises(ValueError): m.evaluate(*self.forge(change),"reversible")
        contract=deepcopy(m.source_contract()); contract["requests"]["T500-reference"]["conditions"]["temperature_K"]="600"
        with self.assertRaisesRegex(ValueError,"cannot override"): m.evaluate(raw,sha,"reversible",contract)

    def test_bad_reaction_and_electron_denominator_refuse(self):
        for change in (lambda p:p["reaction"].update(reversible_voltage_V="1"),lambda p:p["reaction_basis"].update(electron_mol="1"),lambda p:p["constants"].update(F_C_mol="96485")):
            with self.assertRaises(ValueError): m.evaluate(*self.forge(change),"reversible")

    def test_private_decimal_context_and_no_input_mutation(self):
        raw,sha=self.fixture(1); expected=m.evaluate(raw,sha,"lossy")
        with localcontext() as hostile:
            hostile.prec=3; hostile.rounding=ROUND_DOWN; hostile.Emax=2; hostile.Emin=-2
            self.assertEqual(m.evaluate(raw,sha,"lossy"),expected)
        self.assertEqual(raw,self.fixture(1)[0])

    def test_numeric_and_malformed_domains(self):
        for token in ("NaN","Infinity","1e3","0."+"1"*150,"10000000000000000000000000000000"):
            with self.assertRaises(ValueError): m.num(token)
        for profile in ("throttle",[],None):
            with self.assertRaises(ValueError): m.evaluate(*self.fixture(),profile)
        raw=b'{"a":1,"a":2}'
        with self.assertRaisesRegex(ValueError,"duplicate"): m.evaluate(raw,m.raw_sha(raw),"reversible")

    def test_efficiency_direction_and_no_invalid_efficiency(self):
        with localcontext(m.CONTEXT.copy()):
            r=m.conditioning_leg("H2_g",D(1),D(500),D(1000000),D(100000),D(8),m.WORK_PROFILES["lossy"])
            self.assertEqual(D(r["actual_work_input_J_mol"]),D("0.8")*D(r["reversible_work_input_J_mol"]))
            for efficiency in ("0","-1","1.1"):
                with self.assertRaises(ValueError): m.conditioning_leg("H2_g",D(1),D(500),D(1),D(10),D(8),{"compression":efficiency,"expansion":"1"})


if __name__ == "__main__": unittest.main()

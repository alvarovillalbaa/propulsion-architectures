"""Manufactured failure/intake tests; never run the registered main matrix."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pressure_conditioning as m
import study as s


class HarnessTests(unittest.TestCase):
    def failed_seal(self):
        return {"outputs":[{"case_id":case,"status":"failed","failure":{"type":"AuthoredFixture","reason":"deliberate upstream failure"}}
                           for case in m.source_contract()["case_order"]],"producer_receipt_raw_sha256":"1"*64,
                "producer_fit_boundary":{"status":"failed","failure":{"type":"AuthoredFixture","reason":"deliberate"}}}

    def test_all36_failed_slots_and_comparisons_retained(self):
        frozen=s.HERE/"freeze.json";real_read=Path.read_bytes
        def read_bytes(path): return b"manufactured freeze" if path==frozen else real_read(path)
        with patch.object(s,"inputs",return_value=(Path("/unused"),self.failed_seal())),patch.object(Path,"read_bytes",read_bytes):
            result=s.diagnostic("2"*64)
        self.assertEqual((result["attempted_cases"],result["completed_cases"],result["producer_failed_cases"],result["failed_cases"]),(36,0,36,0))
        self.assertEqual(len(result["rows"]),len({r["case_id"] for r in result["rows"]}))
        self.assertEqual(len(result["comparisons"]),36)
        self.assertTrue(all(c["status"]=="unavailable" for c in result["comparisons"]))

    def test_evaluation_failure_is_retained_without_stopping(self):
        cases=m.source_contract()["case_order"]
        seal=self.failed_seal(); seal["outputs"][0]={"case_id":cases[0],"status":"complete","payload_path":"fixture.json","payload_raw_sha256":"a"*64}
        with tempfile.TemporaryDirectory(prefix="pressure-failure-unit-") as directory:
            root=Path(directory);(root/"fixture.json").write_bytes(b"not a scientific packet")
            frozen=s.HERE/"freeze.json"
            real_read=Path.read_bytes
            def read_bytes(path): return b"manufactured freeze" if path==frozen else real_read(path)
            with patch.object(s,"inputs",return_value=(root,seal)),patch.object(Path,"read_bytes",read_bytes):
                result=s.diagnostic("2"*64)
        self.assertEqual(result["failed_cases"],2)
        self.assertEqual(result["producer_failed_cases"],34)
        self.assertEqual(len(result["rows"]),36)
        self.assertTrue(all(row["failure"]["type"]=="ValueError" for row in result["rows"][:2]))

    def test_exclusive_write_and_child_path_refusal(self):
        with tempfile.TemporaryDirectory(prefix="pressure-exclusive-unit-") as directory:
            root=Path(directory);path=root/"one.json"
            s.write_new(path,{"status":"manufactured"})
            with self.assertRaises(FileExistsError): s.write_new(path,{"changed":True})
            self.assertEqual(json.loads(path.read_bytes()),{"status":"manufactured"})
            for name in ("../escape.json","a/b.json","..",""):
                with self.assertRaises(ValueError): s.child(root,name)

    def test_input_seal_requires_external_pin(self):
        with tempfile.TemporaryDirectory(prefix="pressure-seal-unit-") as directory:
            root=Path(directory);(root/"input-seal.json").write_bytes(b"{}\n")
            with patch.object(s,"HERE",root),patch.object(s,"freeze_check",return_value={}):
                for sha in (None,"0"*64):
                    with self.assertRaisesRegex(ValueError,"externally reviewed"): s.inputs(sha)

    def test_boundary_status_and_numeric_binding(self):
        failure={"status":"failed","failure":{"type":"AuthoredFixture","reason":"retained upstream failure"}}
        s.boundary_check(Path("/unused"),failure)
        s.boundary_check(Path("/unused"),{"status":"failed","failure":{"type":"Exception","reason":""}})
        for invalid in ({"status":"failed","failure":{"type":"Fixture"}}, {"status":"unattempted"}, {**failure,"raw_sha256":"0"*64}):
            with self.assertRaises(ValueError): s.boundary_check(Path("/unused"),invalid)
        # Public registration retains typed failure while exposing a nonzero
        # overall diagnostic flag; no scientific payload is evaluated here.
        receipt={"freeze_raw_sha256":"4"*64,"outputs":[],"fit_boundary":failure,"failed":18}
        with tempfile.TemporaryDirectory(prefix="pressure-failed-register-unit-") as directory:
            root=Path(directory);(root/"freeze.json").write_bytes(b"manufactured freeze")
            with patch.object(s,"HERE",root),patch.object(s,"freeze_check",return_value={}),patch.object(s,"inspect_manifest",return_value=receipt):
                registered=s.register(root/"manufactured-receipt.json","5"*64)
            self.assertEqual(registered["producer_diagnostic_failed"],1)
            self.assertEqual(registered["producer_failed"],18)
            self.assertEqual(json.loads((root/"input-seal.json").read_bytes())["producer_fit_boundary"],failure)
        with m.localcontext(m.CONTEXT.copy()):
            branches=m.source_contract()["reference_card"]["species"]["O2_g"]["branches"]
            lower,upper=(m.shomate(b,m.Decimal(700)) for b in branches)
            body={"temperature_K":"700","species_id":"O2_g","selected_branch":"O2-700-2000",
                  "lower_branch":{k:m.text(v) for k,v in lower.items()},"upper_branch":{k:m.text(v) for k,v in upper.items()},
                  "upper_minus_lower":{k:m.text(upper[k]-lower[k]) for k in lower},"interpretation":"Authored software reconstruction of published knot mismatch; no physical uncertainty."}
        with tempfile.TemporaryDirectory(prefix="pressure-boundary-unit-") as directory:
            root=Path(directory);path=root/"boundary.json";raw=s.encoded(body);path.write_bytes(raw)
            entry={"status":"complete","path":path.name,"raw_sha256":m.raw_sha(raw)}
            s.boundary_check(root,entry)
            with self.assertRaisesRegex(ValueError,"raw binding"): s.boundary_check(root,{**entry,"raw_sha256":"0"*64})
            body["upper_branch"]["cp_J_mol_K"]="1";raw=s.encoded(body);path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"arithmetic differs"): s.boundary_check(root,{**entry,"raw_sha256":m.raw_sha(raw)})

    def test_public_manifest_failed_row_types(self):
        # Authored inert metadata fixture:18 failed slots, no scientific output,
        # code import, repository copy or registered main capture.
        contract=deepcopy(m.source_contract())
        with tempfile.TemporaryDirectory(prefix="pressure-manifest-unit-") as directory:
            root=Path(directory);out=root/"results";out.mkdir()
            stubs={"src/gas_thermodynamics_v1.py":b"# Authored inert receipt-unit placeholder; never executed.\n",
                   "reference.json":b"{}\n","schema.json":b"{}\n","protocol.json":b'{"authored_inert_metadata_fixture":true}\n'}
            hashes={}
            for name,raw in stubs.items():
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);hashes[name]=m.raw_sha(raw)
            frozen=s.encoded({"files":hashes});(root/"freeze.json").write_bytes(frozen)
            contract["producer_source"]["implementation_sha256"]=hashes["src/gas_thermodynamics_v1.py"]
            contract["producer_source"]["reference_card_sha256"]=hashes["reference.json"]
            contract["producer_schema_sha256"]=hashes["schema.json"];contract["producer_protocol_sha256"]=hashes["protocol.json"]
            receipt={"schema_version":m.SOURCE_VERSION,"scheduled":18,"attempted":18,"succeeded":0,"failed":18,
                     "case_order":contract["case_order"],"outputs":[{"case_id":case,"status":"failed","failure":{"type":"Exception","reason":""},"payload_written":False,"payload_raw_sha256":None} for case in contract["case_order"]],
                     "new_measurements":0,"new_independent_confirmatory_units":0,
                     "protocol_raw_sha256":hashes["protocol.json"],"protocol_canonical_sha256":m.digest(json.loads(stubs["protocol.json"])),
                     "schema_raw_sha256":hashes["schema.json"],"reference_card_sha256":hashes["reference.json"],
                     "producer_implementation_sha256":hashes["src/gas_thermodynamics_v1.py"],"freeze_raw_sha256":m.raw_sha(frozen),
                     "fit_boundary":{"status":"failed","failure":{"type":"Exception","reason":""}}}
            path=out/"receipt.json"
            def inspect(value):
                raw=s.encoded(value);path.write_bytes(raw)
                with patch.object(m,"source_contract",return_value=contract): return s.inspect_manifest(path,m.raw_sha(raw))
            self.assertEqual(inspect(receipt)["failed"],18)
            for failure in ({"type":7,"reason":None},{"type":"","reason":"empty class"},{"type":"Exception","reason":None}):
                malformed=deepcopy(receipt);malformed["outputs"][0]["failure"]=failure
                with self.assertRaisesRegex(ValueError,"typed failure"): inspect(malformed)

    def test_capture_replay_failed_rows_and_sidecar_tamper(self):
        result={"producer_receipt_raw_sha256":"1"*64,"claim_limit":"manufactured failure-only harness fixture", "producer_fit_boundary":{"status":"failed"},
                "completed_cases":0,"failed_cases":36,"producer_failed_cases":0,
                "comparisons":[{"status":"unavailable"}]*36,
                "rows":[{"case_id":str(i),"status":"failed","failure":{"type":"Fixture","reason":"deliberate"}} for i in range(36)]}
        with tempfile.TemporaryDirectory(prefix="pressure-capture-unit-") as directory:
            root=Path(directory)
            with patch.object(s,"HERE",root),patch.object(s,"diagnostic",return_value=result):
                first=s.capture("3"*64)
                self.assertEqual(first["failed"],36)
                self.assertEqual(first["producer_diagnostic_failed"],1)
                self.assertEqual(s.capture("3"*64,check=True)["raw_sha256"],first["raw_sha256"])
                with self.assertRaisesRegex(ValueError,"overwrite"): s.capture("3"*64)
                sidecar=root/"results/study.json.artifact.json";v=json.loads(sidecar.read_bytes());v["project_id"]="EN-02"
                sidecar.write_bytes(s.encoded(v))
                with self.assertRaisesRegex(ValueError,"artifact identity"): s.capture("3"*64,check=True)


if __name__ == "__main__": unittest.main()

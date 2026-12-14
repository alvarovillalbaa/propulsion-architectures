"""Complete-report negative controls and separate FND artifact admission."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'
STAGE = OWNER/'successors/root-inertia-v1'
sys.path.insert(0, str(STAGE)); import common; import audit
from analyze_root_inertia import FREEZE, STUDY, AUDIT


def save_or_check(name, value, check):
    path = OUT/name
    if check:
        assert path.read_bytes() == common.encoded(value), name
    else:
        common.write(path, value)


def negative(check):
    protocol = common.checked(FREEZE); inputs = common.load(STAGE/'inputs.json')
    assert common.sha(STAGE/'results/study.json') == STUDY and common.sha(STAGE/'results/audit.json') == AUDIT
    report = common.load(STAGE/'results/study.json'); checks = []
    def variant(name, change):
        forged = deepcopy(report); change(forged)
        try:
            audit.verify(forged, protocol, inputs, FREEZE, STUDY)
        except ValueError as exc:
            checks.append({'mutation': name, 'rejected': True, 'reason': str(exc)})
        else:
            raise AssertionError('forged complete report accepted: '+name)
    def replace_pair(pair, value):
        pair[:] = [value, value]
    variant('forward_case_removed', lambda r: r['rows'].pop())
    variant('source_binding_forged', lambda r: r.__setitem__('source_binding_sha256', '0'*64))
    variant('root_outside_ordered_branch', lambda r: replace_pair(r['rows'][0]['modes'][0]['beta_exact'], '10'))
    variant('endpoint_sign_forged', lambda r: replace_pair(r['rows'][0]['modes'][0]['endpoint_residuals'][0], '1'))
    variant('root_modal_mass_shifted', lambda r: replace_pair(r['rows'][0]['modes'][0]['root_modal_mass_fraction'], '1'))
    variant('FE_mode_index_count_forged', lambda r: r['rows'][0]['FE'][0].__setitem__('exact_inertia_counts', [1, 2]))
    variant('same_support_frequency_shifted', lambda r: replace_pair(r['rows'][0]['frequency_over_massless_same_support'], '2'))
    variant('massless_material_ratio_shifted', lambda r: replace_pair(r['rows'][0]['massless_pair_inverse']['inferred_G_over_true'], '2'))
    variant('alternative_static_readout_changed', lambda r: r['rows'][0]['alternatives'][0].__setitem__('static_compliance_ratio_exact', '2'))
    variant('alternative_inertia_shifted', lambda r: replace_pair(r['rows'][0]['alternatives'][0]['mu_alternative'], '0'))
    variant('correlated_definitions_relabelled_as_box', lambda r: r['rows'][0]['alternatives'][0].__setitem__('coefficient_enclosures_are_correlated_definitions', False))
    variant('physical_validation_promoted', lambda r: r.__setitem__('physical_validation', True))
    assert not {'kernel', 'numeric', 'finite_elements', 'study'}.intersection(sys.modules)
    save_or_check('root-inertia-negative-reports.json', {'status': 'PASS', 'complete_report_tamper_rejections': len(checks),
                  'checks': checks, 'source_sha256': common.sha(Path(__file__)), 'primary_physics_modules_imported': False,
                  'scope': 'Twelve specific complete-report mutations; not an exhaustive or formal verifier.'}, check)
    print({'status': 'PASS', 'complete_report_tamper_rejections': len(checks)})


def contracts(check):
    common.checked(FREEZE); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    envelopes = []; controls = []
    for role, path in [('freeze', STAGE/'freeze.json'), ('source-binding', STAGE/'source-binding.json'), ('inputs', STAGE/'inputs.json'),
                       ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'), ('analysis', OUT/'root-inertia-analysis.json')]:
        name = 'root-inertia-'+role+'.artifact.json'
        created = common.load(OUT/name)['provenance']['created_at'] if check else datetime.now(timezone.utc).isoformat()
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:root-inertia:1.0.0:'+role,
               'artifact_type': 'StationaryRootInertia'+role.title(), 'project_id': 'AE-03', 'producer_version': 'sha256:'+FREEZE,
               'evidence_class': 'derived', 'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': common.sha(path),
               'payload_schema': 'ae03/root-inertia-'+role+'/1.0.0', 'units': {'kappa': '1', 'mu': '1', 'beta': 'rad', 'ratios': '1'},
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                              'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+STUDY, 'urn:sha256:'+AUDIT],
                              'parent_artifact_ids': [] if role == 'freeze' else ['AE-03:root-inertia:1.0.0:freeze']},
               'limitations': ['Uniform stationary conservative Saint-Venant rod with one positive root spring and nonnegative concentrated inertia; no spinning or coupled rotor model.',
                               'All new root-inertia/support values and readouts are authored mathematical sensitivities; no independent material, fixture or geometry calibration.',
                               'Two nearby correlated alternative definitions per case demonstrate local nonuniqueness of two readouts; separate interval boxes are not Cartesian sets of equal-readout solutions or physical uncertainty bounds.',
                               'Massless inversion is a counterfactual with explicit incompatible outcomes. In-domain fixed-E Poisson diagnostics do not qualify a material card.',
                               'Numerical interval and exact FE gates qualify the stated equations. FND checks structure and raw payload integrity, not the physical model or the shared written proof.',
                               'No new observation, untouched empirical holdout, hardware operation, rotor qualification, source export, fresh installation, publication or operating authority.']}
        assert not validate(obj, 'artifact', root=OWNER), validate(obj, 'artifact', root=OWNER)
        assert not verify_payloads(obj, root=OWNER)
        save_or_check(name, obj, check); envelopes.append({'role': role, 'path': name, 'sha256': common.sha(OUT/name)})
        for key, value in [('payload_sha256', '0'*64), ('payload_path', '../escape.json'), ('schema_version', '99')]:
            forged = deepcopy(obj); forged[key] = value; errors = validate(forged, 'artifact', root=OWNER)
            assert errors; controls.append({'role': role, 'mutation': key, 'rejected': True, 'errors': errors})
    save_or_check('root-inertia-fnd.json', {'status': 'PASS', 'envelopes': envelopes, 'tamper_rejections': len(controls),
                  'checks': controls, 'FND_source_changed': False, 'physical_validation': False, 'operating_authority': 'none'}, check)
    print({'status': 'PASS', 'envelopes': len(envelopes), 'tamper_rejections': len(controls)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('negative', 'contracts')); parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.mode == 'negative':
        negative(args.check)
    else:
        contracts(args.check)

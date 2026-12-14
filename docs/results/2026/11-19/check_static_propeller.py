"""Complete-report corruptions and source-bound FND envelopes for static sweeps."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
from analyze_static_propeller import OUT, OWNER, STAGE, record, FREEZE, ACQUISITION, STUDY, AUDIT
import audit

def save(name, value, check):
    if check: assert (OUT/name).read_bytes() == record.encoded(value), name
    else: record.write(OUT/name, value)

def negative(check):
    record.checked(FREEZE); report = record.load(STAGE/'results/study.json'); checks = []
    def variant(name, change):
        forged = deepcopy(report); change(forged)
        try: audit.verify(forged, FREEZE, ACQUISITION, STUDY)
        except ValueError as exc: checks.append({'mutation': name, 'rejected': True, 'reason': str(exc)})
        else: raise AssertionError('forged static report accepted:'+name)
    variant('curve_removed', lambda r: r['curves'].pop())
    variant('freeze_forged', lambda r: r.__setitem__('freeze_sha256', '0'*64))
    variant('acquisition_forged', lambda r: r.__setitem__('acquisition_sha256', '0'*64))
    variant('physical_coverage_promoted', lambda r: r.__setitem__('physical_uncertainty_enclosed', True))
    variant('rotor_qualified', lambda r: r.__setitem__('material_or_rotor_qualification', True))
    variant('global_holdout_promoted', lambda r: r.__setitem__('globally_untouched_holdout', True))
    variant('raw_source_changed', lambda r: r['curves'][0].__setitem__('raw_sha256', '0'*64))
    variant('calibration_boundary_changed', lambda r: r['curves'][0].__setitem__('calibration_RPM_ceiling_exact', '0'))
    variant('coefficient_fit_changed', lambda r: r['curves'][0]['models_exact']['linear'].__setitem__('CT', ['0', '0']))
    variant('evaluation_error_changed', lambda r: r['curves'][0]['metrics']['constant']['CT'].__setitem__('maximum_absolute_relative_error_exact', '0'))
    variant('FM_enclosure_changed', lambda r: r['curves'][0]['rows'][0].__setitem__('FM_pico', [0, 0]))
    variant('future_row_moved_to_calibration', lambda r: r['curves'][0]['rows'][-1].__setitem__('split', 'calibration'))
    assert not {'model', 'study'}.intersection(sys.modules)
    save('static-propeller-negative-reports.json', {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'source_sha256': record.sha(Path(__file__)), 'primary_model_or_study_imported': False,
        'scope': 'Twelve specified complete-report corruptions against raw-source independent reconstruction;not exhaustive or physical validation.'}, check)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})

def contracts(check):
    record.checked(FREEZE); sys.path.insert(0, str(OWNER.parent/'research-contracts/src')); from research_contracts import validate, verify_payloads
    acq = record.load(STAGE/'results/acquisition.json'); report = record.load(STAGE/'results/study.json'); envelopes = []; checks = []; artifacts = {}
    limitations = ['Published UIUCVolume1Version3static CT/CP/RPMdata,not new laboratory measurements or independent specimen/lot validation. Online source corrections supersede older thesis tables;raw file identity is retained.',
        'Both lowest distinct RPMgroups calibrate fixed constant/linear models;remaining groups are evaluation. Repeated groups remain together. These source labels and sweep rows are not globally untouched data or independent population replicates.',
        'Five percent maximum-relative coefficient error is authored descriptive adequacy,not uncertainty coverage or physical certification. Negative linear extrapolations and all rows/failures remain;no model selection or postcapture split/threshold tuning.',
        'FMuses ideal uniform static-disk power and published coefficient normalization. Arithmetic1e-12bins enclose serialized values only,not metrology,source covariance or model discrepancy. Static propulsive efficiency J*CT/CPis separately zero.',
        'No actual density,diameter,absolute thrust/shaft power,spanwise load,material properties,fatigue,structural adequacy,installed mass,forward-flight or rotor qualification is inferred. Old mechanics/powertrain models are unchanged.',
        'UIUCcitation and provenance are retained;redistribution rights remain unresolved. Local source analysis does not infer permission to publish raw data. FNDvalidates structure/raw identity,not physics. No new hardware,physical validation or operating authority.']
    items = [('freeze', STAGE/'freeze.json'), ('requests', STAGE/'requests.json'), ('acquisition', STAGE/'results/acquisition.json'),
        ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'), ('analysis', OUT/'static-propeller-analysis.json')]
    items += [('raw-'+r['id'], STAGE/r['body']['path']) for r in acq['rows']]
    for role, path in items:
        name = 'static-propeller-'+role+'.artifact.json'; created = record.load(OUT/name)['provenance']['created_at'] if check else datetime.now(timezone.utc).isoformat()
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:UIUC:1.0.0:'+role, 'artifact_type': 'StaticPropeller'+role.title(), 'project_id': 'AE-03',
            'producer_version': 'sha256:'+FREEZE, 'evidence_class': 'measured' if role.startswith('raw-') else 'derived', 'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': record.sha(path),
            'payload_schema': 'ae03/uiuc-static/'+role+'/1.0.0', 'units': {'rotation_speed': 'rev/min', 'thrust_coefficient': '1', 'power_coefficient': '1', 'figure_of_merit': '1'},
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': ['urn:sha256:'+p for p in (FREEZE, ACQUISITION, STUDY, AUDIT)],
                'parent_artifact_ids': [] if role == 'freeze' else ['AE-03:UIUC:1.0.0:freeze']}, 'limitations': limitations}
        assert not validate(obj, 'artifact', root=OWNER) and not verify_payloads(obj, root=OWNER)
        save(name, obj, check); artifacts[role] = obj; envelopes.append({'kind': 'artifact', 'role': role, 'path': name, 'sha256': record.sha(OUT/name)})
        for field, value in [('payload_sha256', '0'*64), ('payload_path', '../escape'), ('schema_version', '99')]:
            forged = deepcopy(obj); forged[field] = value; errors = validate(forged, 'artifact', root=OWNER)+verify_payloads(forged, root=OWNER); assert errors
            checks.append({'role': role, 'mutation': field, 'rejected': True, 'errors': errors})
    for source, curve in zip(acq['rows'], report['curves'], strict=True):
        key = source['id']; name = 'static-propeller-'+key+'.dataset.json'; artifact = artifacts['raw-'+key]
        groups = [{'name': split, 'record_ids': [key+':line:'+str(r['source_line']) for r in curve['rows'] if r['split'] == split]} for split in ('calibration', 'evaluation')]
        obj = {'schema_version': '0.1.0', 'dataset_id': 'AE-03:UIUC:1.0.0:'+key, 'project_id': 'AE-03',
            'payload': {'artifact_id': artifact['artifact_id'], 'sha256': artifact['payload_sha256'], 'hash_scope': 'payload', 'locator': artifact['payload_path']},
            'source_url': source['url'], 'source_version': 'UIUCVolume1Version3;exact raw SHA256 '+source['body']['sha256'], 'accessed_on': source['recorded_at'][:10], 'evidence_class': 'measured',
            'rights': {'status': 'unresolved', 'basis': 'UIUCAppliedAerodynamicsGroupcopyright/citation request;explicit redistribution license not established. Local source analysis only.', 'allowed_uses': [], 'redistribution': 'requires_review'},
            'sensitivity': 'public_nonpersonal', 'row_count': curve['source_rows'], 'splits': groups,
            'split_policy': {'grouping_key': 'whole exact RPMgroup within a named published static sweep;original source line retained',
                'time_policy': 'RPMordering is a predictor split,not chronological experiment time;two lowest groups calibrate,higher groups evaluate',
                'deduplication_policy': 'Every source row/repeated RPMretained with original line ID;no specimen/lot identity or population independence asserted',
                'holdout_access_policy': 'Fixed before selected sourceGET;allrows exposed after this capture. Global prior exposure unknown;not independent-specimen validation'},
            'parent_dataset_ids': [], 'limitations': limitations}
        assert not validate(obj, 'dataset', root=OWNER), validate(obj, 'dataset', root=OWNER)
        assert not verify_payloads(obj, root=OWNER); save(name, obj, check); envelopes.append({'kind': 'dataset', 'role': key, 'path': name, 'sha256': record.sha(OUT/name)})
        for mutation in ('payload_hash', 'rights_enum', 'schema_version'):
            forged = deepcopy(obj)
            if mutation == 'payload_hash': forged['payload']['sha256'] = '0'*64
            elif mutation == 'rights_enum': forged['rights']['status'] = 'verified'
            else: forged['schema_version'] = '99'
            errors = validate(forged, 'dataset', root=OWNER)+verify_payloads(forged, root=OWNER); assert errors
            checks.append({'role': key, 'mutation': mutation, 'rejected': True, 'errors': errors})
    save('static-propeller-fnd.json', {'status': 'PASS', 'envelopes': envelopes, 'tamper_rejections': len(checks), 'checks': checks,
        'source_row_identifiers': sum(c['source_rows'] for c in report['curves']), 'FND_source_changed': False, 'redistribution_rights_established': False, 'physical_validation': False}, check)
    print({'status': 'PASS', 'envelopes': len(envelopes), 'tamper_rejections': len(checks)})

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=('negative', 'contracts')); p.add_argument('--check', action='store_true'); a = p.parse_args()
    if a.mode == 'negative': negative(a.check)
    else: contracts(a.check)

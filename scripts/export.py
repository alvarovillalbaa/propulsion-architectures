"""Reproducible system cards and FND-01 envelopes; no live producer imports."""
import argparse
from collections import Counter
import json
from common import ROOT, compare, read, sha, write
from propulsion_architectures.model import UNITS

LIMITS=['Synthetic sensitivity fixtures; no measured aircraft/component validation.',
        'Required sizing at fixed prescribed shaft load; aircraft mass feedback and installation unknown.',
        'No fuel approval, certification, physical test, lifecycle climate or price claim.']


def exports():
    p=read('experiments/main-v2-protocol.json');study=read('results/main-v2/study.json.gz')
    output={};revision=p['source_revision'];created=p['frozen_at']
    def ref(name,path,scope='payload'):
        return {'artifact_id':name.replace('ae03-','ae03-v2-',1),'locator':path,'sha256':sha(path),'hash_scope':scope}
    def artifact(name,path,schema):
        return {'schema_version':'0.1.0','artifact_id':'ae03-v2-'+name,'project_id':'AE-03',
                'artifact_type':'PropulsionChain-'+name,'producer_version':'0.1.1','payload_path':path,
                'payload_sha256':sha(path),'payload_schema':schema,'evidence_class':'synthetic_fixture','units':UNITS,
                'provenance':{'source_refs':['docs/sources/AE-03-propulsion-architectures.md','docs/sources/README.md'],
                              'created_at':created,'producer_revision':revision,'parent_artifact_ids':[]},'limitations':LIMITS}
    first=read('experiments/main-v2-missions.json.gz')[0]
    rows=[r['result'] for r in study['rows'] if r['scenario']==first['mission']['id'] and r['maturity']=='common' and r['ablation']=='none' and 'result' in r]
    output['examples/system-cards-v2.json']={'schema_version':1,'project_id':'AE-03','producer_version':'0.1.1',
        'demand_boundary':'shaft','mission':first['mission'],'input_sha256':p['input_sha256'],
        'cards':rows,'source_component_digests':{r['chain']:sha('component_cards/'+r['chain']+'.json') for r in rows},
        'consumer_notes':'AE-01/02/05 must check all constraints, units, prescribed demand and applicability before reuse. No live import or aircraft qualification.',
        'limitations':LIMITS}
    def payload(path,value):
        output[path]=value
    dataset={'schema_version':'0.1.0','dataset_id':'ae03-main-missions-v2','project_id':'AE-03',
        'payload':ref('ae03-missions','experiments/main-v2-missions.json.gz'),'source_url':'urn:ae03:authored:missions:v2',
        'source_version':'2','accessed_on':'2026-11-04','evidence_class':'synthetic_fixture',
        'rights':{'status':'permission_confirmed','basis':'Authored fixtures for user-authorized private research',
                  'allowed_uses':['private research','offline reproduction'],'redistribution':'requires_review'},
        'sensitivity':'synthetic_only','row_count':p['cases'],
        'splits':[{'name':'heldout-synthetic','record_ids':[c['mission']['id'] for c in read(p['input_path'])]}],
        'split_policy':{'grouping_key':'family/world','time_policy':'Mission-relative seconds; no time split',
                        'deduplication_policy':'Disjoint pilot/main worlds and profile shape','holdout_access_policy':p['split']},
        'parent_dataset_ids':[],'limitations':LIMITS}
    payload('results/contracts-v2/dataset.json',dataset)
    payload('results/contracts-v2/missions.artifact.json',artifact('missions',p['input_path'],'urn:ae03:mission-set:v1'))
    payload('results/contracts-v2/study.artifact.json',artifact('study','results/main-v2/study.json.gz','urn:ae03:study:v1'))
    payload('results/contracts-v2/analysis.artifact.json',artifact('analysis','results/main-v2/analysis.json','urn:ae03:analysis:v1'))
    for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion'):
        payload('results/contracts-v2/'+chain+'.artifact.json',artifact(chain,'component_cards/'+chain+'.json','urn:ae03:component-card:v1'))
    return output


def produce(check=False):
    output=exports()
    for path,value in output.items():
        if check:compare(read(path),value)
        else:write(path,value)
    p=read('experiments/main-v2-protocol.json');study=read('results/main-v2/study.json.gz')
    def ref(name,path,scope='payload'):
        return {'artifact_id':name.replace('ae03-','ae03-v2-',1),'locator':path,'sha256':sha(path),'hash_scope':scope}
    systems={'schema_version':'0.1.0','artifact_id':'ae03-v2-system-cards','project_id':'AE-03','artifact_type':'PropulsionChain-system-cards',
        'producer_version':'0.1.1','payload_path':'examples/system-cards-v2.json','payload_sha256':sha('examples/system-cards-v2.json'),
        'payload_schema':'urn:ae03:system-cards:v1','evidence_class':'synthetic_fixture','units':UNITS,
        'provenance':{'source_refs':['docs/sources/AE-03-propulsion-architectures.md'],'created_at':p['frozen_at'],
                      'producer_revision':p['source_revision'],'parent_artifact_ids':[]},'limitations':LIMITS}
    output={'results/contracts-v2/system-cards.artifact.json':systems}
    configurations={}
    for row in study['rows']:
        config={k:row[k] for k in ('chain','maturity','ablation','fc_fraction')}
        arm='-'.join(str(config[k]) for k in config)
        configurations[arm]=config
    for arm,c in configurations.items():
        path=f'experiments/arms/{arm}.json'
        if check:compare(read(path),c)
        else:write(path,c)
    budget={'max_wall_time_ms':120000,'max_model_calls':0,'max_tool_calls':0,'max_input_tokens':0,'max_output_tokens':0,'max_spend':{'amount':0,'currency':'EUR'}}
    experiment={'schema_version':'0.1.0','experiment_id':p['id'],'project_id':'AE-03','protocol_id':p['id'],
        'protocol_sha256':sha('experiments/main-v2-protocol.json'),'code_revision':p['source_revision'],
        'dependency_lock_sha256':sha('runtime-lock.json'),'study_stage':'fixture','split_policy':p['split'],
        'input_artifacts':[ref('ae03-missions',p['input_path']),*[
            ref('ae03-'+chain,'component_cards/'+chain+'.json') for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion')]],
        'input_manifests':[ref('ae03-dataset-manifest','results/contracts-v2/dataset.json','manifest'),
                           ref('ae03-mission-manifest','results/contracts-v2/missions.artifact.json','manifest')],
        'arms':[{'arm_id':arm,'kind':'classical','configuration_ref':f'experiments/arms/{arm}.json',
                 'configuration_sha256':sha(f'experiments/arms/{arm}.json'),'budget':budget} for arm in sorted(configurations)],
        'scenario_ids':[c['mission']['id'] for c in read(p['input_path'])],'independent_unit':p['independent_unit'],
        'repetitions_per_scenario':1,'seed_policy':p['split'],'primary_metric_id':'conditional-mass',
        'metrics':[{'metric_id':'conditional-mass','definition':'Installed mass when all declared inequalities pass; suppress mean unless every scheduled case passes.',
                    'unit':'kg','direction':'minimize','aggregation':'All-scheduled mean if fully conditional; otherwise not estimated',
                    'denominator':'96 scheduled profiles per arm, 16 synthetic family/world groups; failure counts retained'}],
        'failure_policy':p['missing_policy'],'analysis_plan':p['analysis'],'stopping_rule':p['stopping_rule'],'limitations':LIMITS}
    output['results/contracts-v2/experiment.json']=experiment
    results=[]
    for arm,config in sorted(configurations.items()):
        rows=[r for r in study['rows'] if all(r[k]==v for k,v in config.items())]
        counts=Counter(r['status'] for r in rows);unattempted=counts['unattempted'];failed=counts['error']
        estimated=all(r['status']=='conditional' for r in rows)
        result={'schema_version':'0.1.0','result_id':'ae03-v2-'+arm,'project_id':'AE-03','experiment_id':p['id'],
            'arm_id':arm,'metric_id':'conditional-mass','evidence_class':'synthetic_fixture','scheduled_count':len(rows),
            'attempted_count':len(rows)-unattempted,'unattempted_count':unattempted,
            'unattempted_reasons':[{'reason':'wall budget','count':unattempted}] if unattempted else [],
            'valid_count':len(rows)-unattempted-failed,'failed_count':failed,
            'independent_unit_count':p['groups'],
            'estimate':{'status':'reported' if estimated else 'not_estimated',
                        'value':sum(r['result']['installed_mass_kg'] for r in rows)/len(rows) if estimated else None,
                        'unit':'kg','method':'All-scheduled conditional mass mean; scientific infeasibility is a valid classified result, not an execution error.'},
            'failures':[{'type':'execution_error','count':failed}] if failed else [],
            'analysis_artifact':ref('ae03-analysis','results/main-v2/analysis.json'),'limitations':LIMITS}
        output[f'results/contracts-v2/{arm}.result.json']=result;results.append(result)
    output['results/contracts-v2/bundle.json']={'experiment':experiment,'result':results[0],
        'artifact':read('results/contracts-v2/missions.artifact.json'),
        'dataset':read('results/contracts-v2/dataset.json'),
        'bindings':{'protocol':{'locator':'experiments/main-v2-protocol.json','sha256':sha('experiments/main-v2-protocol.json')},
                    'dependency_lock':{'locator':'runtime-lock.json','sha256':sha('runtime-lock.json')}}}
    for path,value in output.items():
        if check:compare(read(path),value)
        else:write(path,value)
    print(json.dumps({'exported_system_cards':5,'FND01_result_arms':len(results),'check':check}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');produce(p.parse_args().check)

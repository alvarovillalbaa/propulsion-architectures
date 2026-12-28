"""Separate complete cone/peak certificate capture and exact replay."""
import argparse
from collections import Counter
import peak_records as record
import peak_audit as audit

def execute(report,p,pin,study_pin):
    counts=Counter();summary=audit.verify(report,p,pin,counts)
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'summary':summary,'counts':dict(counts),
        'primary_envelope_or_bisection_imported':False,'source_parser_and_written_theory_shared_or_reused':True,
        'formal_proof_checker':False,'physical_validation':False,'operating_authority':'none'}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True)
    p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args();settings=record.checked(a.freeze_sha256);target=record.HERE/'results/audit.json'
    try:
        if record.sha(record.HERE/'results/study.json')!=a.study_sha256:raise ValueError('external study pin')
        if a.mode=='replay' and record.sha(target)!=a.audit_sha256:raise ValueError('external audit pin')
        result=execute(record.load(record.HERE/'results/study.json'),settings,a.freeze_sha256,a.study_sha256);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        elif target.read_bytes()!=record.encoded(result):raise ValueError('exact audit replay')
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        path=record.HERE/('results/first-failure-audit-'+a.mode+'.json')
        if not path.exists():record.write(path,{'status':'FAIL','type':type(e).__name__,'reason':str(e)})
        raise

if __name__=='__main__':main()

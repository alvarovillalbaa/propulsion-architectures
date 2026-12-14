"""Exact Fraction readback of saved numerical inverse matrices and all vertices."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/blade-identifiability-v1'


def main():
    primary=json.loads((STAGE/'results/study.json').read_text())
    independent=json.loads((STAGE/'results/independent.json').read_text())
    assert independent['status']=='PASS'
    assert hashlib.sha256((STAGE/'results/study.json').read_bytes()).hexdigest()==independent['study_sha256']
    predicates=0;vertices=0;boxes=0;pairs=0
    def check(ok):
        nonlocal predicates
        predicates+=1
        assert ok
    for rows in [primary['FE_inverse_pairs'],independent['reference_inverse_pairs']]:
        check(len(rows)==9)
        for row in rows:
            pairs+=1;p=row['inverse'];J=[list(map(F,r)) for r in p['group_jacobian_exact']];V=[list(map(F,r)) for r in p['inverse_group_jacobian_exact']]
            for i in range(2):
                for j in range(2):check(sum(J[i][k]*V[k][j] for k in range(2))==int(i==j))
            for vector in p['structural_null_vectors_exact']:
                for r in p['full_jacobian_exact']:check(sum(a*b for a,b in zip(map(F,r),map(F,vector)))==0)
            check(len(p['authored_error_boxes'])==3)
            for budget in p['authored_error_boxes']:
                boxes+=1;epsilon=F(budget['log_RPM_error_bound_exact']);radii=list(map(F,budget['group_log_error_radius_exact']));actual=[]
                check(len(budget['corners'])==4)
                for corner,sign in zip(budget['corners'],[(-1,-1),(-1,1),(1,-1),(1,1)]):
                    vertices+=1;y=list(map(F,corner['observed_log_RPM_error_exact']));x=list(map(F,corner['group_log_error_exact']));actual.append(x)
                    check(y==[sign[0]*epsilon,sign[1]*epsilon])
                    for i in range(2):check(sum(J[i][j]*x[j] for j in range(2))==y[i])
                    for i in range(2):check(abs(x[i])<=radii[i])
                for i in range(2):
                    check(radii[i]==epsilon*sum(map(abs,V[i])))
                    check(radii[i]==max(abs(x[i]) for x in actual))
                check(F(budget['conditional_nu_linear_error_radius_exact'])==(1+F(row['nu']))*radii[1])
    assert (pairs,boxes,vertices)==(18,54,216)
    result={'status':'PASS','saved_numerical_Jacobian_pairs':pairs,'linearized_boxes':boxes,'exact_vertices':vertices,'exact_rational_predicates':predicates,
            'physical_uncertainty_or_continuum_enclosure':False,'scope':'Exact relations of serialized finite numerical sensitivities and local inverse matrices only.'}
    with (EVIDENCE/'blade-identifiability-exact-boxes.json').open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps(result))


if __name__=='__main__':main()

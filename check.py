"""Independent count/odds audit of the saved synthetic stopping census."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
from math import comb, log
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parent


def validate(data):
    spec=json.loads((ROOT/'inputs.json').read_text())
    assert data['spec']==spec and len(data['laws'])==27
    assert data['input_sha256']==hashlib.sha256((ROOT/'inputs.json').read_bytes()).hexdigest()
    signs=Counter();delay=Counter();positive_bad=0
    for number,(params,law) in enumerate(zip(product(spec['p'],spec['true_confidence'],spec['wrong_confidence']),data['laws']),1):
        assert law['id']==number
        assert (law['p'],law['true_confidence'],law['wrong_confidence'])==params
        p,t,w=map(Q,params);ot=2*t/(1-t);ow=2*w/(1-w)
        ratio=ot**p.numerator/ow**(p.denominator-p.numerator)
        ds=(t>w)-(t<w);ms=(ratio>1)-(ratio<1)
        assert Q(law['exact_drift_ratio'])==ratio and law['delta_sign']==ds and law['mu_sign']==ms
        assert abs(law['delta']-(log(float(ot))-log(float(ow))))<1e-12
        assert abs(law['mu']-(float(p)*log(float(ot))-float(1-p)*log(float(ow))))<1e-12
        signs[f'delta_{ds}_mu_{ms}']+=1;positive_bad+=int(ds>0 and ms<=0)
        assert len(law['streams'])==256 and len(law['settings'])==6
        totals=[Counter() for _ in range(6)];probability=Q(0)
        fixed=majority=Q(0)
        for expected,stream in zip(product('TW',repeat=8),law['streams']):
            s=''.join(expected);assert stream['sequence']==s
            nt=s.count('T');weight=p**nt*(1-p)**(8-nt)
            assert Q(stream['probability'])==weight;probability+=weight
            sequence_results=[]
            for n in range(1,9):
                prefix=s[:n];a=prefix.count('T');b=n-a;k=int(a>0)+int(b>0)
                odds_t=(k*t/(1-t))**a if a else Q(0)
                odds_w=(k*w/(1-w))**b if b else Q(0)
                total=1+odds_t+odds_w
                winner='T' if odds_t>odds_w else 'W' if odds_w>odds_t else s[0]
                top=max(odds_t,odds_w)/total
                sequence_results.append((winner,top))
            final=sequence_results[-1][0]
            vote='T' if nt>4 else 'W' if nt<4 else s[0]
            assert stream['fixed_winner']==final and stream['majority_winner']==vote
            fixed+=weight*(final=='W');majority+=weight*(vote=='W')
            assert len(stream['decisions'])==6
            for index,(g,m) in enumerate(product(spec['gamma'],spec['minimum_calls'])):
                chosen=next((n for n in range(m,9) if sequence_results[n-1][1]>=Q(g)),None)
                n=chosen or 8;winner=sequence_results[n-1][0]
                expected_decision=[n,winner,chosen is not None]
                assert stream['decisions'][index]==expected_decision
                totals[index]['expected_calls']+=weight*n
                totals[index]['wrong_probability']+=weight*(winner=='W')
                totals[index]['threshold_probability']+=weight*(chosen is not None)
                totals[index]['threshold_wrong_mass']+=weight*(chosen is not None and winner=='W')
                totals[index]['below_threshold_budget_probability']+=weight*(chosen is None)
        assert probability==1
        # Independent binomial aggregation checks both full-budget controls.
        binomial_fixed=binomial_majority=Q(0)
        for nt in range(9):
            mass=comb(8,nt)*p**nt*(1-p)**(8-nt)
            binomial_majority+=mass*(1 if nt<4 else Q(1,2) if nt==4 else 0)
            a=ot**nt if nt else Q(0);b=ow**(8-nt) if nt<8 else Q(0)
            binomial_fixed+=mass*(1 if b>a else Q(1,2) if b==a else 0)
        assert majority==binomial_majority and fixed==binomial_fixed
        assert Q(law['fixed_wrong_probability'])==fixed and Q(law['majority_wrong_probability'])==majority
        for setting,expected,params2 in zip(law['settings'],totals,product(spec['gamma'],spec['minimum_calls'])):
            assert (setting['gamma'],setting['minimum_calls'])==params2
            for key in ('expected_calls','wrong_probability','threshold_probability','threshold_wrong_mass','below_threshold_budget_probability'):
                assert Q(setting[key])==expected[key]
        for i in (0,2,4):
            change=totals[i+1]['wrong_probability']-totals[i]['wrong_probability']
            delay['improves' if change<0 else 'worsens' if change>0 else 'ties']+=1
    summary=dict(laws=27,weighted_streams=6912,settings=162,stream_settings=41472,
                 sign_combinations=dict(signs),delay_three_vs_one=dict(delay),positive_proxy_nonpositive_drift=positive_bad)
    assert data['summary']==summary
    return summary


if __name__=='__main__':
    original=json.loads((ROOT/'results/study.json').read_text());summary=validate(original)
    rejected=[]
    for name in ('missing_stream','wrong_mass','premature_stop'):
        changed=deepcopy(original)
        if name=='missing_stream':changed['laws'][0]['streams'].pop()
        elif name=='wrong_mass':changed['laws'][0]['streams'][0]['probability']='1/2'
        else:changed['laws'][0]['streams'][0]['decisions'][1][0]=1
        try:validate(changed)
        except AssertionError:rejected.append(name)
        else:raise AssertionError('Accepted planted corruption '+name)
    report=dict(summary=summary,corruptions_rejected=rejected,study_sha256=hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest(),scope='Independent implementation by same author, not external review')
    (ROOT/'results/independent-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

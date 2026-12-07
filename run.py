"""Exact synthetic evaluation of CGES scoring and stopping, without model calls."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib
import json
import math
import time

ROOT = Path(__file__).resolve().parent


def score(prefix, ct, cw):
    candidates = list(dict.fromkeys(prefix))
    denominator = len(candidates)
    unnormalized = {}
    for candidate in candidates + ['OTHER']:
        mass = F(1)
        for answer in prefix:
            confidence = ct if answer == 'T' else cw
            mass *= confidence if candidate == answer else (1-confidence)/denominator
        unnormalized[candidate] = mass
    total = sum(unnormalized.values())
    scores = {a: v/total for a, v in unnormalized.items()}
    winner = max(candidates, key=lambda a: scores[a])
    return winner, scores


def stopping(ledger, gamma, minimum):
    for n, row in enumerate(ledger, 1):
        if n >= minimum and F(row['scores'][row['winner']]) >= gamma:
            return [n, row['winner'], True]
    return [len(ledger), ledger[-1]['winner'], False]


def census():
    spec = json.loads((ROOT/'inputs.json').read_text())
    laws = []
    signs = Counter()
    delay = Counter()
    for law_id, (p_raw, ct_raw, cw_raw) in enumerate(product(spec['p'], spec['true_confidence'], spec['wrong_confidence']), 1):
        p, ct, cw = map(F, (p_raw, ct_raw, cw_raw))
        ot, ow = 2*ct/(1-ct), 2*cw/(1-cw)
        exact_ratio = ot**p.numerator / ow**(p.denominator-p.numerator)
        mu_sign = (exact_ratio > 1) - (exact_ratio < 1)
        delta_sign = (ct > cw) - (ct < cw)
        signs[f'delta_{delta_sign}_mu_{mu_sign}'] += 1
        settings = [dict(gamma=g, minimum_calls=m) for g,m in product(spec['gamma'], spec['minimum_calls'])]
        aggregates = [{name: F(0) for name in ['expected_calls','wrong_probability','threshold_probability','threshold_wrong_mass','below_threshold_budget_probability']} for _ in settings]
        fixed_wrong = majority_wrong = F(0)
        streams = []
        for bits in product('TW', repeat=spec['budget']):
            sequence = ''.join(bits)
            nt = sequence.count('T')
            weight = p**nt * (1-p)**(spec['budget']-nt)
            ledger = []
            for n in range(1,spec['budget']+1):
                winner, scores = score(sequence[:n], ct, cw)
                ledger.append(dict(winner=winner,scores={a:str(v) for a,v in scores.items()}))
            counts = Counter(sequence)
            majority = max(dict.fromkeys(sequence),key=lambda a:counts[a])
            fixed = ledger[-1]['winner']
            fixed_wrong += weight*(fixed != 'T')
            majority_wrong += weight*(majority != 'T')
            decisions = []
            for setting, aggregate in zip(settings, aggregates):
                decision = stopping(ledger,F(setting['gamma']),setting['minimum_calls'])
                n, winner, triggered = decision
                decisions.append(decision)
                aggregate['expected_calls'] += weight*n
                aggregate['wrong_probability'] += weight*(winner != 'T')
                aggregate['threshold_probability'] += weight*triggered
                aggregate['threshold_wrong_mass'] += weight*(triggered and winner != 'T')
                aggregate['below_threshold_budget_probability'] += weight*(not triggered)
            streams.append(dict(sequence=sequence,probability=str(weight),fixed_winner=fixed,majority_winner=majority,decisions=decisions))
        for setting, aggregate in zip(settings, aggregates):
            setting.update({k:str(v) for k,v in aggregate.items()})
        for index in (0,2,4):
            difference = F(settings[index+1]['wrong_probability'])-F(settings[index]['wrong_probability'])
            delay['improves' if difference < 0 else 'worsens' if difference > 0 else 'ties'] += 1
        laws.append(dict(id=law_id,p=p_raw,true_confidence=ct_raw,wrong_confidence=cw_raw,
                         delta=math.log(float(ot))-math.log(float(ow)),
                         mu=float(p)*math.log(float(ot))-float(1-p)*math.log(float(ow)),
                         delta_sign=delta_sign,mu_sign=mu_sign,exact_drift_ratio=str(exact_ratio),
                         fixed_wrong_probability=str(fixed_wrong),majority_wrong_probability=str(majority_wrong),
                         settings=settings,streams=streams))
    return dict(schema=1, scope='Authored iid binary response laws; not LLM benchmark observations',
                input_sha256=hashlib.sha256((ROOT/'inputs.json').read_bytes()).hexdigest(),spec=spec,
                summary=dict(laws=27,weighted_streams=6912,settings=162,stream_settings=41472,
                             sign_combinations=dict(signs),delay_three_vs_one=dict(delay),
                             positive_proxy_nonpositive_drift=sum(1 for law in laws if law['delta_sign']>0 and law['mu_sign']<=0)),laws=laws)


if __name__ == '__main__':
    started = time.time()
    (ROOT/'results').mkdir(exist_ok=True);(ROOT/'analysis').mkdir(exist_ok=True)
    result = census()
    output = ROOT/'results/study.json'
    output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    (ROOT/'analysis/run.json').write_text(json.dumps(dict(command='python3 run.py',elapsed_seconds=time.time()-started,
                                                       sha256=hashlib.sha256(output.read_bytes()).hexdigest()),indent=2)+'\n')
    print(json.dumps(result['summary'],indent=2))

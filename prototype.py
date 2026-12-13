"""Synthetic demonstration only. No real people, devices, locations, or security labels."""
import argparse, csv, itertools, json, math, random, statistics
from pathlib import Path

PRIOR = 0.35
P = {'GNSS': (.22,.80), 'WiFi': (.28,.76), 'Bluetooth': (.32,.70), 'App': (.25,.82)}
RELIABILITY = {'GNSS': .90,'WiFi': .88,'Bluetooth': .82,'App': .91}
EPS = .05

def generate(n=600, seed=42):
    rng=random.Random(seed)
    for i in range(n):
        h=int(rng.random()<PRIOR); x=i%30; y=i//30; records=[]
        for source, (p0,p1) in P.items():
            latent=int(rng.random()<(p1 if h else p0)); rel=RELIABILITY[source]
            for copy in range(2):
                if rng.random()<.15: value=None
                else: value=latent if rng.random()<rel else 1-latent
                records.append(dict(id=f'{source}-{copy}',source=source,value=value,rel=rel,
                    event_time=round(rng.uniform(-1.8,1.8),2),time_radius=1.2,
                    capture_time=round(rng.uniform(2,10),2),distance=round(rng.uniform(0,1.8),2),
                    space_radius=1.1,semantic=round(rng.uniform(.65,1),2),linked=True))
        for j in range(2):
            source=rng.choice(list(P)); rel=RELIABILITY[source]
            records.append(dict(id=f'noise-{j}',source=source,value=rng.randint(0,1),rel=rel,
                event_time=round(rng.choice([-1,1])*rng.uniform(.8,5),2),time_radius=.5,
                capture_time=round(rng.uniform(2,10),2),distance=round(rng.uniform(.8,4),2),
                space_radius=.5,semantic=round(rng.uniform(.15,.85),2),linked=False))
        yield dict(id=i,x=x,y=y,truth=h,records=records)

def point(r): return abs(r['event_time'])<=1 and r['distance']<=1

def context(r):
    return (abs(r['event_time'])<=1+r['time_radius'] and r['distance']<=1+r['space_radius']
            and r['semantic']>=.60)

def likelihood(rows,h,dependent):
    total=1.
    for source, probs in P.items():
        p=probs[h]; selected=[r for r in rows if r['source']==source and r['value'] is not None]
        def obs(r,z): return r['rel'] if r['value']==z else 1-r['rel']
        if dependent:
            total*=p*math.prod(obs(r,1) for r in selected)+(1-p)*math.prod(obs(r,0) for r in selected)
        else:
            total*=math.prod(p*obs(r,1)+(1-p)*obs(r,0) for r in selected)
    return total

def posterior(rows, dependent=True):
    a=PRIOR*likelihood(rows,1,dependent); b=(1-PRIOR)*likelihood(rows,0,dependent)
    return a/(a+b)

def reduce_exact(rows, target, eps=EPS):
    # Exact minimum by number of observed artifacts, subject to constraints.
    observed=[r for r in rows if r['value'] is not None]
    missing=[r for r in rows if r['value'] is None]
    signs={r['value'] for r in observed}
    for k in range(len(observed)+1):
        for subset in itertools.combinations(observed,k):
            if {r['value'] for r in subset}!=signs: continue
            p=posterior(subset)
            if abs(p-target)<=eps+1e-12 and (p>=.5)==(target>=.5):
                return list(subset)+missing,p
    return rows,target

def evaluate(s):
    rows=s['records']; a=[r for r in rows if point(r)]; b=[r for r in rows if context(r)]
    p3=posterior(b); c,p4=reduce_exact(b,p3)
    s.update(p=[posterior(rows,False),posterior(a,False),posterior(b,False),p3,p4],
             point_ids=[r['id'] for r in a],context_ids=[r['id'] for r in b],
             retained_ids=[r['id'] for r in c], before=len(b),after=len(c),
             observed_before=sum(r['value'] is not None for r in b),observed_after=sum(r['value'] is not None for r in c))
    return s

def metrics(truth, probs):
    pred=[p>=.5 for p in probs]; tp=sum(y and z for y,z in zip(truth,pred)); fp=sum(not y and z for y,z in zip(truth,pred)); fn=sum(y and not z for y,z in zip(truth,pred)); tn=len(truth)-tp-fp-fn
    div=lambda a,b:a/b if b else 0.
    precision=div(tp,tp+fp); recall=div(tp,tp+fn)
    bins=[]
    for j in range(10):
        pairs=[(y,p) for y,p in zip(truth,probs) if min(9,int(p*10))==j]
        if pairs: bins.append((len(pairs),abs(statistics.mean(p for _,p in pairs)-statistics.mean(y for y,_ in pairs))))
    return dict(precision=precision,recall=recall,f1=div(2*precision*recall,precision+recall),fpr=div(fp,fp+tn),accuracy=div(tp+tn,len(truth)),brier=statistics.mean((p-y)**2 for y,p in zip(truth,probs)),ece=sum(n*d for n,d in bins)/len(truth),tp=tp,fp=fp,fn=fn,tn=tn)

def run(n=600,seed=42):
    cases=[evaluate(s) for s in generate(n,seed)]; truth=[s['truth'] for s in cases]
    report={f'M{i}':metrics(truth,[s['p'][i] for s in cases]) for i in range(5)}
    for key in ('point_ids','context_ids'):
        report[key]=metrics([int(r['linked']) for s in cases for r in s['records']], [float(r['id'] in s[key]) for s in cases for r in s['records']])
    before=sum(s['before'] for s in cases); after=sum(s['after'] for s in cases)
    report['reduction']=dict(before=before,after=after,fraction=(before-after)/before if before else 0,max_delta=max(abs(s['p'][3]-s['p'][4]) for s in cases),decision_changes=sum((s['p'][3]>=.5)!=(s['p'][4]>=.5) for s in cases))
    rng=random.Random(seed+1); diffs=[]
    for _ in range(300):
        sample=[rng.choice(cases) for _ in cases]
        diffs.append(statistics.mean((s['p'][3]-s['truth'])**2-(s['p'][2]-s['truth'])**2 for s in sample))
    diffs.sort(); report['brier_delta_M3_minus_M2_bootstrap_95']=[diffs[7],diffs[292]]
    return cases,report

def main():
    p=argparse.ArgumentParser(); p.add_argument('--n',type=int,default=600); p.add_argument('--seed',type=int,default=42); p.add_argument('--out',type=Path,default=Path('results')); a=p.parse_args()
    if a.n<1: p.error('--n must be positive')
    a.out.mkdir(parents=True,exist_ok=True); cases,report=run(a.n,a.seed)
    payload=dict(synthetic=True,seed=a.seed,n=a.n,prior=PRIOR,epsilon=EPS,metrics=report,cases=cases)
    map_path=Path(__file__).resolve().parent/'maps'/'Ukraine.geojson'
    if map_path.is_file():
        geo=json.loads(map_path.read_text(encoding='utf-8'))
        # Region allocation is randomly shuffled, independent of all observations and labels.
        regions=list(range(len(geo['features'])))
        if regions:
            ids=list(range(len(cases)))
            random.Random(a.seed+9001).shuffle(ids)
            for pos, i in enumerate(ids):
                cases[i]['region_index']=regions[pos % len(regions)]
            payload['ukraine_map']=geo
    (a.out/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    with (a.out/'artifacts.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['scenario','x','y','truth','id','source','value','rel','event_time','time_radius','capture_time','distance','space_radius','semantic','linked']);w.writeheader()
        for s in cases:
            for r in s['records']: w.writerow(dict(scenario=s['id'],x=s['x'],y=s['y'],truth=s['truth'],**r))
    template=Path(__file__).with_name('dashboard_template.html').read_text(encoding='utf-8')
    (a.out/'dashboard.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload,separators=(',',':'))),encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()

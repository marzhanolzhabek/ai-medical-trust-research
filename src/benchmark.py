"""Measure equivalent aggregators on the 45 real survey responses."""
import argparse, csv, itertools, json, platform, random, subprocess, sys, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/'configs/config.json').read_text())
G=('18-30','31-50','51+')
LOADS=CONFIG['workloads']; SEED=CONFIG['seed']; DRAWS=CONFIG['bootstrap']; WARM=CONFIG['warmup']; RUNS=CONFIG['measured']
def validate(r):
    if r[0] not in G or type(r[1]) is not int or not 1<=r[1]<=5: raise ValueError('invalid record')
def baseline(rows):
    for r in rows: validate(r)
    out={}
    for g in G:
        v=[r[1] for r in rows if r[0]==g];out[g]=(len(v),sum(v)/len(v) if v else None)
    return out
def proposed(rows):
    s={g:[0,0] for g in G}
    for r in rows:
        validate(r);a=s[r[0]];a[0]+=1;a[1]+=r[1]
    return {g:(n,t/n if n else None) for g,(n,t) in s.items()}
def sorted_groupby(rows):
    for r in rows: validate(r)
    out={g:(0,None) for g in G}
    for g,items in itertools.groupby(sorted(rows,key=lambda r:r[0]),key=lambda r:r[0]):
        v=[r[1] for r in items];out[g]=(len(v),sum(v)/len(v))
    return out
METHODS={'baseline':baseline,'proposed':proposed,'sorted_groupby':sorted_groupby}
def fixture():
    with (ROOT/'data/processed/balanced_45.csv').open(newline='',encoding='utf-8') as f:
        rows=[(r['age'],int(r['trust'])) for r in csv.DictReader(f)]
    assert len(rows)==45 and all(sum(r[0]==g for r in rows)==15 for g in G)
    return rows
def check_correctness():
    for fn in METHODS.values():
        for rows in [[],[('18-30',1)],[('51+',5),('18-30',2)]]:
            assert fn(rows)==baseline(rows)
        for bad in [('bad',3),('18-30',0),('51+',6),('18-30',None)]:
            try: fn([bad])
            except ValueError: pass
            else: raise AssertionError('bad input accepted')
    for n in LOADS:
        rows=fixture()*(n//len(fixture())); assert all(fn(rows)==baseline(rows) for fn in METHODS.values())
def read_log(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def write_json(path,data):
    path.write_text(json.dumps(data,indent=2)+'\n')
def summarize(logs):
    rng=np.random.default_rng(SEED); ratios_rng=np.random.default_rng(SEED); result=[]; speed=[]
    for n in LOADS:
        arrays=[]
        for name in ('baseline','proposed'):
            l=sorted([x for x in logs if x['load']==n and x['phase']=='evaluation' and x['method']==name],key=lambda x:x['run'])
            assert len(l)==RUNS and [r['run'] for r in l]==list(range(RUNS))
            assert all(x['ok'] for x in l), 'Output mismatch'
            v=np.array([x['ms'] for x in l]);arrays.append(v)
            ci=np.quantile(np.median(rng.choice(v,(DRAWS,len(v)),replace=True),axis=1),[.025,.975])
            result.append(dict(load=n,method=name,median=float(np.median(v)),p25=float(np.quantile(v,.25)),p75=float(np.quantile(v,.75)),p95=float(np.quantile(v,.95)),p99=float(np.quantile(v,.99)),ci_low=float(ci[0]),ci_high=float(ci[1]),errors=sum(not x['ok'] for x in l)))
        a,b=arrays; idx=ratios_rng.integers(0,len(a),size=(DRAWS,len(a)))
        ci=np.quantile(np.median(a[idx],axis=1)/np.median(b[idx],axis=1),[.025,.975]);speed.append(dict(load=n,speedup=float(np.median(a)/np.median(b)),lo=float(ci[0]),hi=float(ci[1])))
    return result,speed
def plot(result,path):
    fig,ax=plt.subplots(figsize=(3.45,2.0),layout='constrained')
    for name,marker in [('baseline','o'),('proposed','s')]:
        a=[r for r in result if r['method']==name];med=np.array([r['median'] for r in a]);ax.errorbar([r['load'] for r in a],med,yerr=[med-np.array([r['ci_low'] for r in a]),np.array([r['ci_high'] for r in a])-med],marker=marker,label=name,capsize=2)
    ax.set(xlabel='Records per run',ylabel='Median time (ms)',xticks=LOADS);ax.legend(fontsize=7,frameon=False);ax.tick_params(labelsize=8);fig.savefig(path);plt.close(fig)
def summarize_sessions(logs):
    measured=[r for r in logs if not r['warmup']]; summary=[]
    for n in LOADS:
        for k in range(CONFIG['additional_sessions']):
            med={}
            for name in METHODS:
                v=[r['ms'] for r in measured if r['session']==k and r['load']==n and r['method']==name]
                assert len(v)==RUNS;med[name]=float(np.median(v))
            summary.append(dict(load=n,session=k,**med,ratio=med['baseline']/med['proposed']))
    return {'measured':len(measured),'mismatches':sum(not r['ok'] for r in measured),'sessions':summary}
def main():
    check_correctness()
    logs=read_log(ROOT/'data/raw/test_run.jsonl');assert len(logs)==len(LOADS)*2*(WARM+RUNS)
    metrics,speed=summarize(logs)
    with (ROOT/'data/processed/metrics_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(metrics[0]));w.writeheader();w.writerows(metrics)
    write_json(ROOT/'results/speedup_ci.json',speed)
    plot(metrics,ROOT/'reports/figures/benchmark.pdf')
    logs=read_log(ROOT/'data/raw/replication.jsonl');assert len(logs)==len(LOADS)*len(METHODS)*CONFIG['additional_sessions']*(WARM+RUNS)
    calculated=summarize_sessions(logs); archived=json.loads((ROOT/'results/replication_summary.json').read_text())
    assert all(calculated[k]==archived[k] for k in calculated), 'Supplementary summary does not match raw timings'
    assert calculated['mismatches']==0
    print('Verified 640 primary + 2,880 supplementary measured executions; no mismatches.')
def session(k,primary=False):
    order=random.Random(SEED if primary else SEED+k); logs=[]; names=['baseline','proposed'] if primary else list(METHODS)
    for n in LOADS:
        rows=fixture()*(n//len(fixture()));expected=baseline(rows)
        for i in range(WARM+RUNS):
            shuffled=names.copy();order.shuffle(shuffled)
            for name in shuffled:
                t=time.perf_counter_ns();out=METHODS[name](rows);ms=(time.perf_counter_ns()-t)/1e6
                info={'load':n,'method':name,'ms':ms,'ok':out==expected}
                if primary: info.update(phase='warmup' if i<WARM else 'evaluation',run=i if i<WARM else i-WARM)
                else: info.update(session=k,run=i,warmup=i<WARM)
                logs.append(info)
    return logs
def fresh():
    check_correctness(); p=ROOT/'fresh_results';p.mkdir(exist_ok=True)
    primary=session(0,True); sessions=[]
    for k in range(CONFIG['additional_sessions']):
        sessions.extend(json.loads(subprocess.check_output([sys.executable,str(Path(__file__).resolve()),'--worker',str(k)])))
    for name,data in [('test_run',primary),('replication',sessions)]:
        (p/f'{name}.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in data))
    metrics,speed=summarize(primary);write_json(p/'metrics.json',metrics);write_json(p/'speedup_ci.json',speed);write_json(p/'replication_summary.json',summarize_sessions(sessions));plot(metrics,p/'benchmark.pdf')
    write_json(p/'environment.json',{'python':sys.version,'platform':platform.platform(),'cpu':platform.processor(),'numpy':np.__version__,'timer':'perf_counter_ns'})
    print('New timings written to fresh_results/; paper timing logs unchanged.')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--fresh',action='store_true');parser.add_argument('--worker',type=int);args=parser.parse_args()
    if args.worker is not None: print(json.dumps(session(args.worker)))
    elif args.fresh: fresh()
    else: main()

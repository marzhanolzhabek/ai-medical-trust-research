"""Reproduce the balanced analysis and full-cohort sensitivity check."""
import csv
import json
import random
from pathlib import Path
import numpy as np
from scipy.stats import kruskal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/"configs/config.json").read_text())
GROUPS = ["18-30", "31-50", "51+"]
METRICS = ["knowledge","literacy","clarity","importance","trust","review_increase"]
def main():
    with (ROOT/"data/processed/survey_responses.csv").open(newline="", encoding="utf-8") as f:
        full = list(csv.DictReader(f))
    for row in full:
        for k in METRICS:
            row[k] = int(row[k])
            assert 1 <= row[k] <= 5
    rng = random.Random(CONFIG["seed"])
    balanced = []
    for g in GROUPS:
        pool = [r for r in full if r["age"] == g]
        balanced.extend(rng.sample(pool, CONFIG["sample_per_age"]))
    for d in ["data", "results", "reports/figures"]:
        (ROOT/d).mkdir(parents=True,exist_ok=True)
    with (ROOT/"data/processed/balanced_45.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["age"]+METRICS+["prior_use","education"])
        w.writeheader()
        w.writerows(balanced)

    def summarize(data, label):
        output = []
        for group in GROUPS+["All"]:
            subset = [r for r in data if group=="All" or r["age"]==group]
            row = {"cohort":label, "age":group, "n":len(subset)}
            for key in METRICS:
                v = [r[key] for r in subset]
                row[key+"_mean"] = float(np.mean(v))
                row[key+"_sd"] = float(np.std(v, ddof=1))
                row[key+"_median"] = float(np.median(v))
            output.append(row)
        tests = {}
        for key in ("trust","review_increase"):
            h,p = kruskal(*[[r[key] for r in data if r["age"]==g] for g in GROUPS])
            tests[key] = {"H":float(h), "df":2, "p":float(p)}
        return output,tests

    b, bt = summarize(balanced,"balanced")
    a, at = summarize(full,"all_eligible")
    with (ROOT/"data/processed/age_group_summary.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(b[0])); w.writeheader(); w.writerows(b+a)
    out={"seed":42,"balanced_n":len(balanced),"eligible_n":len(full),"balanced_tests":bt,"all_eligible_tests":at}

    print(json.dumps(out,indent=2))
    x=np.arange(3)
    fig,ax=plt.subplots(figsize=(7.2,3.7),layout="constrained")
    ax.bar(x-.19,[r["trust_mean"] for r in b[:3]],.38,label="Trust in AI advice")
    ax.bar(x+.19,[r["review_increase_mean"] for r in b[:3]],.38,label="Agreement: physician review increases trust")
    ax.set(xticks=x,xticklabels=GROUPS,ylim=(0,5.6),ylabel="Mean response (1–5)",xlabel="Age group (n = 15 each)")
    ax.legend(loc="upper center",bbox_to_anchor=(.5,1.17),frameon=False,fontsize=8)
    for c in ax.containers: ax.bar_label(c,fmt="%.2f",padding=2,fontsize=9)
    ax.spines[["top","right"]].set_visible(False)
    fig.savefig(ROOT/"reports/figures/trust_by_age.pdf")
    plt.close(fig)

    # Exploratory age-adjusted rank correlations (residualize midranks by age group).
    from scipy.stats import rankdata, mannwhitneyu
    rng_np=np.random.default_rng(CONFIG["seed"])
    for r in balanced: r['prior_use']=int(r['prior_use'])
    ages=np.array([r['age'] for r in balanced]); y=np.array([r['trust'] for r in balanced])
    def residual_rank(values):
        a=rankdata(values).astype(float)
        for g in GROUPS:
            sel=ages==g; a[sel]-=a[sel].mean()
        return a
    ry=residual_rank(y)
    expl={}
    for key in ('knowledge','literacy','clarity','importance'):
        rx=residual_rank([r[key] for r in balanced]);expl[key]=float(np.corrcoef(rx,ry)[0,1])
    u1=[r['trust'] for r in balanced if r['prior_use']==1];u0=[r['trust'] for r in balanced if r['prior_use']==0]
    u,p=mannwhitneyu(u1,u0,alternative='two-sided')
    for row,g in zip(b[:3],GROUPS):
        arr=np.array([r['trust'] for r in balanced if r['age']==g]);ci=np.quantile(rng_np.choice(arr,(CONFIG["bootstrap"],len(arr)),replace=True).mean(1),[.025,.975]);row['trust_ci']=ci.tolist()
    extra={'age_adjusted_rank_correlations':expl,'prior_use':{'yes_n':len(u1),'no_n':len(u0),'yes_mean':float(np.mean(u1)),'no_mean':float(np.mean(u0)),'U':float(u),'p':float(p)},'trust_bootstrap_ci':{r['age']:r['trust_ci'] for r in b[:3]}}

    # Reproduce the article's mean-and-interval vector figure.
    m=np.array([r['trust_mean'] for r in b[:3]]); a=np.array([r['trust_ci'] for r in b[:3]])
    fig,ax=plt.subplots(figsize=(3.4,1.8),layout='constrained');ax.errorbar(range(3),m,yerr=[m-a[:,0],a[:,1]-m],fmt='o',capsize=4);ax.set(xticks=range(3),xticklabels=['18–30','31–50','51+'],ylim=(1,5),ylabel='Trust (1–5)',xlabel='Age group');ax.tick_params(labelsize=8);fig.savefig(ROOT/'reports/figures/trust_ci.pdf');plt.close(fig)

    # Adjusted prior-use association, integrated into the same survey workflow.
    import pandas as pd
    from statsmodels.miscmodels.ordinal_model import OrderedModel
    models = {}
    for label, records in [('balanced', balanced), ('full_cohort', full)]:
        d = pd.DataFrame(records)
        X = pd.DataFrame({'prior_use':d.prior_use.astype(int), 'age_31_50':(d.age=='31-50').astype(int), 'age_51plus':(d.age=='51+').astype(int), 'education_vocational':(d.education=='vocational').astype(int), 'education_secondary':(d.education=='secondary').astype(int)})
        model = OrderedModel(d.trust,X,distr='logit').fit(method='bfgs',disp=False)
        if not model.mle_retvals['converged']:
            raise RuntimeError('Ordinal model failed to converge')
        ci=model.conf_int()
        models[label]={'n':len(d),'converged':True,'reference':{'age':'18-30','education':'higher','prior_use':0},'predictors':{k:{'coefficient':float(model.params[k]),'odds_ratio':float(np.exp(model.params[k])),'ci95':np.exp(ci.loc[k]).tolist(),'p':float(model.pvalues[k])} for k in X.columns}}
    out['exploratory']=extra
    out['adjusted_prior_use']=models
    (ROOT/'results/survey_analysis.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__ == '__main__':
    main()

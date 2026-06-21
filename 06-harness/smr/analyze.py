#!/usr/bin/env python3
"""
PA opioid settlement — performance analysis engine.
Normalizes county overdose deaths against the statewide-EX-county trend
(expected-counterfactual / SMR), with Poisson funnel control limits and
empirical-Bayes shrinkage. Spending merges in via spending.csv later.

Inputs : deaths.csv (county,year,deaths) ; population.csv (county,population)
Outputs: results_performance.csv ; spending_template.csv ; console summary
"""
import csv, math
from collections import defaultdict

DEATHS="deaths.csv"; POP="population.csv"
def load_deaths():
    d=defaultdict(dict)
    with open(DEATHS) as f:
        for r in csv.DictReader(f):
            v=r["deaths"].strip()
            d[r["county"]][r["year"]] = (int(v) if v!="" else None)
    return d
def load_pop():
    p={}
    with open(POP) as f:
        for r in csv.DictReader(f): p[r["county"]]=int(r["population"])
    return p

deaths=load_deaths(); pop=load_pop()
COUNTIES=[c for c in pop if c!="Pennsylvania"]
PA=deaths["Pennsylvania"]

def pa_ex(county, yr):
    """statewide deaths excluding this county, for the secular-trend benchmark"""
    tot=PA.get(yr)
    if tot is None: return None
    c=deaths.get(county,{}).get(yr)
    return tot-(c if c is not None else 0)

def rate(county,yr):
    c=deaths.get(county,{}).get(yr); n=pop.get(county)
    if c is None or not n: return None
    return c/n*100000

# ---- Byar's approximation: Poisson control limits for observed O given expected E ----
def byar_limits(E, z):
    if E<=0: return (None,None)
    lo=E*(1-1/(9*E)-z/(3*math.sqrt(E)))**3
    hi=E*(1-1/(9*(E+1))+z/(3*math.sqrt(E+1)))**3
    return (max(lo,0), hi)

def analyze(base, target):
    rows=[]
    # secular trend factor uses ex-county totals (per county)
    for c in COUNTIES:
        ob=deaths.get(c,{}).get(base); ot=deaths.get(c,{}).get(target)
        peb=pa_ex(c,base); pet=pa_ex(c,target)
        if ob is None or ot is None or not peb or not pet:
            rows.append(dict(county=c, base=ob, obs=ot, expected=None, excess=None, smr=None,
                             rate_base=rate(c,base), rate_target=rate(c,target), flag="insufficient (suppressed)"))
            continue
        factor=pet/peb
        E=ob*factor                      # expected target-year deaths if county tracked the state
        excess=ot-E
        smr=ot/E if E>0 else None
        rows.append(dict(county=c, base=ob, obs=ot, expected=round(E,1), excess=round(excess,1),
                         smr=round(smr,3) if smr else None,
                         rate_base=round(rate(c,base),1), rate_target=round(rate(c,target),1), flag=""))
    # empirical-Bayes shrinkage of SMR toward 1 (Poisson-Gamma, MoM on valid rows)
    valid=[r for r in rows if r["smr"] is not None and r["expected"]]
    if valid:
        Os=[r["obs"] for r in valid]; Es=[r["expected"] for r in valid]
        mean_smr=sum(Os)/sum(Es)
        # method-of-moments dispersion for gamma prior on relative risk
        num=sum((o-e*mean_smr)**2 - e*mean_smr for o,e in zip(Os,Es))
        den=sum(e**2 for e in Es)
        var=max(num/den,1e-9); alpha=mean_smr**2/var; beta=mean_smr/var
        for r in valid:
            o,e=r["obs"],r["expected"]
            r["smr_eb"]=round((o+alpha)/(e+beta),3)   # posterior mean RR
    return rows

def funnel_outliers(rows):
    out=[]
    for r in rows:
        if r["smr"] is None or not r["expected"]: continue
        E=r["expected"]; O=r["obs"]
        lo95,hi95=byar_limits(E,1.96); lo998,hi998=byar_limits(E,3.09)
        pos = "ABOVE expected (worse)" if O>hi95 else ("BELOW expected (better)" if O<lo95 else "within funnel")
        sig = "99.8%" if (O>hi998 or O<lo998) else ("95%" if pos!="within funnel" else "")
        out.append((r["county"],E,O,r["smr"],r.get("smr_eb"),pos,sig))
    return out

def fmt(rows, names):
    print(f"{'county':<13}{'base':>6}{'obs':>6}{'exp':>8}{'excess':>9}{'SMR':>7}{'SMR_eb':>8}  flag")
    for c in names:
        r=next((x for x in rows if x['county']==c),None)
        if not r: continue
        print(f"{c:<13}{str(r['base']):>6}{str(r['obs']):>6}{str(r['expected']):>8}{str(r['excess']):>9}{str(r['smr']):>7}{str(r.get('smr_eb','')):>8}  {r['flag']}")

CHECKBOOK=["Adams","Allegheny","Armstrong","Beaver","Bedford","Berks","Blair","Bradford","Bucks"]

for base,target in [("2019","2023"),("2021","2024")]:
    rows=analyze(base,target)
    print("\n"+"="*78)
    print(f"NORMALIZED PERFORMANCE  base={base}  target={target}  (SMR<1 = beat statewide trend)")
    print("="*78)
    fmt(rows, CHECKBOOK)
    # statewide funnel outliers (95%+) sorted by SMR
    fo=[x for x in funnel_outliers(rows) if x[5]!="within funnel"]
    fo.sort(key=lambda x:x[3])
    print(f"\n  Funnel outliers (outside 95% Poisson limits), {len(fo)} counties:")
    print(f"  {'county':<13}{'exp':>7}{'obs':>6}{'SMR':>7}{'SMR_eb':>8}  {'signal':<22}{'level'}")
    for c,E,O,smr,eb,pos,sig in fo:
        print(f"  {c:<13}{E:>7.1f}{O:>6}{smr:>7.2f}{str(eb):>8}  {pos:<22}{sig}")
    # save full table for the latest spec
    if base=="2019":
        with open("results_performance.csv","w",newline="") as f:
            w=csv.writer(f); w.writerow(["county","base_deaths","obs_deaths","expected","excess","SMR","SMR_eb","rate_base","rate_target","flag"])
            for r in rows:
                w.writerow([r["county"],r["base"],r["obs"],r["expected"],r["excess"],r["smr"],r.get("smr_eb",""),r["rate_base"],r["rate_target"],r["flag"]])

# ---------- spending template + merge ----------
import os
with open("spending_template.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["county","allocation_total","spent_total","committed_total"])
    for c in COUNTIES: w.writerow([c,"","",""])

def has_data(path):
    if not os.path.exists(path): return False
    with open(path) as fh:
        rdr=csv.DictReader(fh)
        return any((row.get("spent_total") or "").strip() for row in rdr)

def spearman(xs, ys):
    n=len(xs)
    if n<4: return None,None
    def ranks(v):
        order=sorted(range(n), key=lambda i:v[i]); r=[0]*n; i=0
        while i<n:
            j=i
            while j+1<n and v[order[j+1]]==v[order[i]]: j+=1
            avg=(i+j)/2+1
            for k in range(i,j+1): r[order[k]]=avg
            i=j+1
        return r
    rx,ry=ranks(xs),ranks(ys); mx=sum(rx)/n; my=sum(ry)/n
    num=sum((rx[i]-mx)*(ry[i]-my) for i in range(n))
    den=math.sqrt(sum((rx[i]-mx)**2 for i in range(n))*sum((ry[i]-my)**2 for i in range(n)))
    if den==0: return None,None
    rho=num/den; t=rho*math.sqrt((n-2)/max(1-rho**2,1e-9))
    p=2*(1-0.5*(1+math.erf(abs(t)/math.sqrt(2))))
    return round(rho,3), round(p,3)

def wls_slope(xs, ys, ws):
    sw=sum(ws); mx=sum(w*x for w,x in zip(ws,xs))/sw; my=sum(w*y for w,y in zip(ws,ys))/sw
    num=sum(w*(x-mx)*(y-my) for w,x,y in zip(ws,xs,ys)); den=sum(w*(x-mx)**2 for w,x in zip(ws,xs))
    return (num/den if den else None)

def spending_merge():
    if not has_data("spending.csv"):
        print("\n[spending-vs-performance] no spending.csv with data yet -> fill spending_template.csv and save as spending.csv.")
        return
    spend={}
    with open("spending.csv") as f:
        for r in csv.DictReader(f):
            def num(k):
                v=(r.get(k) or "").replace(",","").replace("$","").strip(); return float(v) if v not in("","NA") else None
            spend[r["county"]]={"alloc":num("allocation_total"),"spent":num("spent_total"),"committed":num("committed_total")}
    rows=analyze("2019","2023"); by={r["county"]:r for r in rows}; merged=[]
    for c,s in spend.items():
        r=by.get(c)
        if not r or r["smr"] is None: continue
        n=pop.get(c); spent=s["spent"]; obs=r["obs"]
        spc=spent/n if (spent and n) else None; dpd=spent/obs if (spent and obs) else None
        merged.append(dict(county=c,smr=r["smr"],smr_eb=r.get("smr_eb"),E=r["expected"],obs=obs,
                           spent=spent,committed=s["committed"],
                           spent_per_capita=round(spc,2) if spc else None,
                           dollars_per_death=round(dpd) if dpd else None))
    with open("spending_performance.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["county","spent","spent_per_capita","dollars_per_death","SMR","SMR_eb","expected","obs"])
        for m in sorted(merged,key=lambda x:(x["spent_per_capita"] or 0),reverse=True):
            w.writerow([m["county"],m["spent"],m["spent_per_capita"],m["dollars_per_death"],m["smr"],m["smr_eb"],m["E"],m["obs"]])
    valid=[m for m in merged if m["spent_per_capita"] is not None and m["smr_eb"] is not None]
    print("\n"+"="*78); print("SPENDING vs PERFORMANCE  (H1: more $/capita -> lower SMR => NEGATIVE rho)"); print("="*78)
    if len(valid)>=4:
        xs=[m["spent_per_capita"] for m in valid]; ys=[m["smr_eb"] for m in valid]; ws=[m["E"] for m in valid]
        rho,p=spearman(xs,ys); slope=wls_slope(xs,ys,ws)
        print(f"  n counties            : {len(valid)}")
        print(f"  Spearman rho (rank)   : {rho}  approx p {p}   [negative supports H1]")
        print(f"  WLS slope SMR_eb per $/cap: {slope:.5f}")
        plc=[m for m in valid if m["committed"] is not None and pop.get(m['county'])]
        if len(plc)>=4:
            cx=[m["committed"]/pop[m["county"]] for m in plc]; cy=[m["smr_eb"] for m in plc]
            crho,cp=spearman(cx,cy)
            print(f"  PLACEBO committed/cap rho : {crho} (p {cp}) -- should be ~0; if strong => confounding")
        print("  Caveat: SMR already nets the statewide trend; DESCRIPTIVE + UNDERPOWERED (2-3 post yrs).")
        print("  Do NOT report causal. Run NB panel + event-study pre-trend before any claim.")
    else:
        print(f"  only {len(valid)} merged counties -- need >=4.")
    print("  Wrote spending_performance.csv")

spending_merge()
print("\nNOTE: population fixed at 2021 (PA portal lacks 2022-24 vintage); 2024 deaths provisional.")

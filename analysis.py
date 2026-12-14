import calendar
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score,precision_recall_fscore_support
from database import CATEGORIES

def expenses(df):
    return df[df.type=='Expense'].copy()

def daily(df,month):
    p=pd.Period(month,'M'); x=expenses(df)
    return x.groupby('date').amount.sum().reindex(pd.date_range(p.start_time,p.end_time.normalize()).strftime('%Y-%m-%d'),fill_value=0)

def forecast(history,observed,days):
    h=np.asarray(history,dtype=float); o=np.asarray(observed,dtype=float); remaining=days-len(o)
    if remaining<0: raise ValueError('Invalid cutoff')
    if not len(h) and not len(o): return {}
    all_days=np.concatenate([h,o]); recent=all_days[-7:]; base=o.sum()
    pred=LinearRegression().fit(np.arange(len(all_days)).reshape(-1,1),all_days).predict(np.arange(len(all_days),len(all_days)+remaining).reshape(-1,1)) if len(all_days)>1 and remaining else np.repeat(all_days.mean(),remaining)
    return {'Historical average':float(base+remaining*all_days.mean()),'Moving average (7 days)':float(base+remaining*recent.mean()),'Linear regression':float(base+np.maximum(pred,0).sum())}

def evaluate_forecast(df):
    if df.empty: return pd.DataFrame()
    months=pd.period_range(df.date.min()[:7],df.date.max()[:7],freq='M'); history=[]; rows=[]
    for p in months:
        d=daily(df,str(p)).to_numpy()
        if history and p < months[-1] and p > months[0]:
            for name,v in forecast(history,d[:15],len(d)).items(): rows.append((name,v-d.sum()))
        history.extend(d)
    if not rows:return pd.DataFrame()
    r=pd.DataFrame(rows,columns=['Method','Error']); return r.groupby('Method').Error.agg(MAE=lambda x:abs(x).mean(),RMSE=lambda x:np.sqrt((x*x).mean()),N='size').reset_index()

def anomalies(df):
    x=expenses(df).sort_values(['date','id']).copy(); x['Z-score']=False; x['IQR']=False
    for _,g in x.groupby('category'):
        for idx,row in g.iterrows():
            h=g[g.date<row.date].amount
            if len(h)<8: continue
            sd=h.std(ddof=0); q1,q3=h.quantile([.25,.75]); spread=q3-q1
            x.loc[idx,'Z-score']=bool(sd>0 and abs(row.amount-h.mean())/sd>3)
            x.loc[idx,'IQR']=bool(spread>0 and (row.amount<q1-1.5*spread or row.amount>q3+1.5*spread))
    return x

def anomaly_metrics(x):
    x=x[x.label.notna()]; rows=[]
    if x.empty:return pd.DataFrame()
    for m in ['Z-score','IQR']:
        p,r,f,_=precision_recall_fscore_support(x.label.astype(int),x[m].astype(int),average='binary',zero_division=0); rows.append([m,p,r,f,len(x)])
    return pd.DataFrame(rows,columns=['Method','Precision','Recall','F1','N'])

def clusters(df):
    x=expenses(df); x['Month']=x.date.str[:7]; a=x.pivot_table(index='Month',columns='category',values='amount',aggfunc='sum',fill_value=0).reindex(columns=CATEGORIES,fill_value=0)
    if len(a)<3:return pd.DataFrame(),a
    features=a.div(a.sum(axis=1),axis=0).fillna(0); features['Total']=a.sum(axis=1); z=StandardScaler().fit_transform(features); rows=[]; best=-2; labels=None
    for k in range(2,6):
        if k>=len(a) or k>len(np.unique(z,axis=0)):continue
        l=KMeans(n_clusters=k,random_state=42,n_init=10).fit_predict(z); s=silhouette_score(z,l); rows.append([k,s]);
        if s>best:best=s;labels=l
    if labels is not None:a['Cluster']=labels+1
    return pd.DataFrame(rows,columns=['K','Silhouette']),a.reset_index()

def simulate(df,month,budget):
    x=expenses(df); x=x[x.date.str.startswith(month)]; days=len(daily(df,month)); rows=[]
    for strategy in ['Fixed daily','Category based','Adaptive']:
        balance=float(budget); overs=0; spent=0; limits={c:budget/len(CATEGORIES) for c in CATEGORIES}
        for i in range(1,days+1):
            g=x[x.date==f'{month}-{i:02d}']; demand=g.amount.sum(); cap=budget/days if strategy=='Fixed daily' else balance/(days-i+1)
            if strategy=='Category based':
                actual=0
                for c,v in g.groupby('category').amount.sum().items():
                    allowed=min(v,limits.get(c,0)); limits[c]=limits.get(c,0)-allowed; actual+=allowed
            else:actual=min(demand,cap)
            overs+=int(demand>actual+1e-8); balance-=actual;spent+=actual
        rows.append([strategy,spent,balance,overs,x.amount.sum()-spent])
    return pd.DataFrame(rows,columns=['Strategy','Spent','Ending balance','Days constrained','Deferred demand'])

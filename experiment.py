from pathlib import Path
from database import Database
from demo import seed
from analysis import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent/'results';root.mkdir(exist_ok=True)
db=Database(':memory:');seed(db);df=db.frame();df.to_csv(root/'synthetic_transactions.csv',index=False)
score,groups=clusters(df)
for name,table in [('forecast',evaluate_forecast(df)),('anomaly',anomaly_metrics(anomalies(df))),('clustering',score),('groups',groups),('simulation',simulate(df,df.date.max()[:7],10000))]:
    table.to_csv(root/f'{name}.csv',index=False);print(name,table.to_string(index=False))
fig,ax=plt.subplots();score.plot.bar(x='K',y='Silhouette',ax=ax,legend=False);fig.tight_layout();fig.savefig(root/'silhouette.png');plt.close(fig)

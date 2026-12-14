from datetime import date,timedelta
import numpy as np
from database import CATEGORIES

def seed(db):
    if not db.frame().empty: raise ValueError('Demo database must be empty')
    rng=np.random.default_rng(42); today=date.today(); start=(today.replace(day=1)-timedelta(days=370)).replace(day=1); d=start
    while d<=today:
        if d.day==1: db.transaction(str(d),'Income','Allowance',15000,'Synthetic')
        for c,mean in [('Food',180),('Transport',55),('Shopping',220),('Entertainment',160)]:
            if c=='Food' or rng.random()<.35:
                abnormal=rng.random()<.025; amount=max(1,int(rng.normal(mean,mean*.2)))*(8 if abnormal else 1)
                db.execute('INSERT INTO transactions(date,type,category,amount,notes,label) VALUES(?,?,?,?,?,?)',(str(d),'Expense',c,amount,'Synthetic',int(abnormal)))
        d+=timedelta(days=1)
    db.execute('INSERT INTO budgets VALUES(?,?,?)',(str(today)[:7],'All',10000))

import sqlite3
from pathlib import Path
from datetime import date
import pandas as pd
CATEGORIES=['Food','Transport','Shopping','Entertainment','Housing','Education','Other']
class Database:
    def __init__(self,path):
        self.conn=sqlite3.connect(path)
        self.conn.executescript('''CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY,date TEXT NOT NULL,type TEXT CHECK(type IN ('Income','Expense')),category TEXT NOT NULL,amount INTEGER CHECK(amount>0),notes TEXT, label INTEGER);
        CREATE TABLE IF NOT EXISTS budgets(month TEXT,category TEXT,amount INTEGER CHECK(amount>0),PRIMARY KEY(month,category));
        CREATE TABLE IF NOT EXISTS saving_goals(id INTEGER PRIMARY KEY,name TEXT,target INTEGER CHECK(target>0),saved INTEGER CHECK(saved>=0));
        CREATE TABLE IF NOT EXISTS analysis_results(id INTEGER PRIMARY KEY,created TEXT DEFAULT CURRENT_TIMESTAMP,kind TEXT,result TEXT);''')
    def execute(self,sql,args=()):
        with self.conn: return self.conn.execute(sql,args)
    def frame(self,sql='SELECT * FROM transactions',args=()):
        return pd.read_sql_query(sql,self.conn,params=args)
    def transaction(self,day,kind,category,amount,notes='',id=None):
        date.fromisoformat(day)
        if kind not in ('Income','Expense') or not category.strip() or amount<=0 or int(amount)!=amount: raise ValueError('Invalid transaction')
        values=(day,kind,category,int(amount),notes)
        if id is None: self.execute('INSERT INTO transactions(date,type,category,amount,notes) VALUES(?,?,?,?,?)',values)
        else: self.execute('UPDATE transactions SET date=?,type=?,category=?,amount=?,notes=?,label=NULL WHERE id=?',(*values,id))

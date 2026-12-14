import unittest,tempfile
from pathlib import Path
from database import Database
from analysis import *
from demo import seed
class Tests(unittest.TestCase):
    def test_database(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.db';db=Database(p);db.transaction('2026-01-01','Expense','Food',100);db.conn.close();db=Database(p);self.assertEqual(db.frame().amount.iloc[0],100);db.transaction('2026-01-01','Expense','Food',200,id=1);self.assertEqual(db.frame().amount.iloc[0],200);db.execute('DELETE FROM transactions WHERE id=1');self.assertTrue(db.frame().empty);db.conn.close()
    def test_forecast(self):
        self.assertEqual(forecast([10]*30,[10]*15,30)['Historical average'],300)
    def test_demo(self):
        db=Database(':memory:');seed(db);df=db.frame();self.assertFalse(evaluate_forecast(df).empty);self.assertFalse(anomaly_metrics(anomalies(df)).empty);self.assertFalse(clusters(df)[0].empty);self.assertTrue((simulate(df,df.date.max()[:7],10000)['Ending balance']>=-1e-6).all())
    def test_empty(self):
        df=Database(':memory:').frame();self.assertEqual(daily(df,'2026-01').sum(),0);self.assertTrue(anomalies(df).empty);self.assertTrue(evaluate_forecast(df).empty)
if __name__=='__main__':unittest.main()

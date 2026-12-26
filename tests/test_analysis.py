import sys, unittest, sqlite3, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from analyze import run
class AnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k,cls.v=run();cls.db=sqlite3.connect(ROOT/'outputs/sales.sqlite')
    @classmethod
    def tearDownClass(cls):cls.db.close()
    def test_quality(self):
        k=self.k; self.assertEqual(k['source_rows'],1218);self.assertEqual(k['duplicates_removed'],15);self.assertEqual(k['invalid_rows'],3);self.assertEqual(k['unique_valid_orders'],1200);self.assertEqual(k['completed_orders']+k['returned_orders'],1200)
    def test_reconciled(self):
        for v in self.v.values():
            self.assertEqual(sum(r['revenue_cents'] for r in v),self.k['revenue_cents'])
            self.assertEqual(sum(r['gross_profit_cents'] for r in v),self.k['gross_profit_cents'])
            self.assertEqual(sum(r['orders'] for r in v),self.k['completed_orders'])
    def test_returns_excluded(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM order_metrics WHERE status!='completed'").fetchone()[0],0)
    def test_dashboard(self):
        self.assertTrue((ROOT/'outputs/dashboard.png').stat().st_size>10000)
        self.assertIn('Simulated retail orders',(ROOT/'outputs/dashboard.html').read_text())
if __name__=='__main__':unittest.main(verbosity=2)

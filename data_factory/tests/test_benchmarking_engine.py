import sys, unittest, subprocess, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from research.benchmarking_engine import build_benchmarks
from research.build_executive_brief import build_brief

class BenchmarkTests(unittest.TestCase):
    def dataset(self):
        banks=[{'id':'a','name':'Bank A','sector':'Commercial Bank'},{'id':'b','name':'Bank B','sector':'Commercial Bank'}]
        docs=[{'id':f'd{x}{y}','institution_id':x,'fiscal_year':y,'statement_basis':'standalone'} for x in ('a','b') for y in ('2023/24','2024/25')]
        obs=[]
        values={'a':{'2023/24':(100,80,20,5,10,4),'2024/25':(120,96,24,6,12,5)},'b':{'2023/24':(50,40,10,2,8,3),'2024/25':(60,48,12,3,9,3)}}
        for inst,years in values.items():
            for year,(dep,asset,eq,profit,nii,opex) in years.items():
                doc=f'd{inst}{year}'
                for metric,value in [('deposits',dep),('assets',asset),('equity',eq),('net_profit',profit),('nii',nii),('opex',opex),('total_operating_income',nii*2)]:
                    obs.append({'institution_id':inst,'source_document_id':doc,'fiscal_year':year,'metric':metric,'value':value,'pdf_page':'10','verification_status':'verified_audited'})
        return {'meta':{'version':'test'},'institutions':banks,'source_documents':docs,'observations':obs}

    def test_rankings_and_adjacent_roa_roe(self):
        report=build_benchmarks(self.dataset())
        a24=next(r for r in report['metrics'] if r['institution_id']=='a' and r['fiscal_year']=='2024/25')
        self.assertAlmostEqual(a24['roa_pct'],6/88*100)
        self.assertAlmostEqual(a24['roe_pct'],6/22*100)
        self.assertIsNone(a24['nim_pct']); self.assertIsNone(a24['casa_mix_pct'])
        self.assertEqual(a24['deposit_market_share_coverage_count'],2)
        self.assertTrue(any(r['metric']=='deposit_market_share_pct' and r['rank']==1 for r in report['rankings']))

    def test_missing_nonadjacent_opening_is_null_and_ambiguous_values_excluded(self):
        data=self.dataset(); data['observations']=[o for o in data['observations'] if not (o['institution_id']=='a' and o['fiscal_year']=='2023/24' and o['metric']=='assets')]
        for duplicate in list(data['observations']):
            if duplicate['institution_id']=='b' and duplicate['fiscal_year']=='2024/25' and duplicate['metric']=='deposits': data['observations'].append({**duplicate,'value':61,'source_document_id':'db2024/25'})
        report=build_benchmarks(data)
        a=next(r for r in report['metrics'] if r['institution_id']=='a' and r['fiscal_year']=='2024/25')
        b=next(r for r in report['metrics'] if r['institution_id']=='b' and r['fiscal_year']=='2024/25')
        self.assertIsNone(a['roa_pct']); self.assertEqual(a['roa_diagnostic'],'MISSING_ADJACENT_OPENING_BALANCE')
        self.assertIsNone(b['deposits_etb_millions'])

    def test_explicitly_verified_adjacent_comparative_balance_is_allowed(self):
        data=self.dataset(); data['observations']=[o for o in data['observations'] if not (o['institution_id']=='a' and o['fiscal_year']=='2023/24' and o['metric']=='assets')]
        data['observations'].append({'institution_id':'a','source_document_id':'da2024/25','fiscal_year':'2023/24','metric':'assets','value':80,'pdf_page':'11','verification_status':'verified_audited','is_comparative':True,'comparative_verified':True})
        report=build_benchmarks(data); a=next(r for r in report['metrics'] if r['institution_id']=='a' and r['fiscal_year']=='2024/25')
        self.assertAlmostEqual(a['roa_pct'],6/88*100)
        self.assertTrue(any(e.get('comparative_verified') for e in a['ratio_evidence']['roa']['balances']))

    def test_cli_accepts_dataset_alias(self):
        root=Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'benchmarks.json'
            proc=subprocess.run([sys.executable,str(root/'research'/'benchmarking_engine.py'),'--dataset',str(root/'data'/'verified_dataset.json'),'--output',str(out)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertTrue(out.exists())

    def test_brief_calls_out_synthetic_scenarios_and_coverage(self):
        from scripts.run_deposit_campaign_simulation import simulate
        md,page=build_brief(build_benchmarks(self.dataset()),simulate())
        self.assertIn('synthetic',md.casefold()); self.assertIn('incomplete',page.casefold()); self.assertIn('not quantified',md.casefold()); self.assertIn('p.10',md)
        for feature in ('id="year"','id="scale"','Print Board Pack','Strategic Positioning','Audit Provenance','@media print','id="coverage"','downloadCsv()','active=r=>','Median growth','Median ROE','range-legend','ROA Pending','Selected top bank'):
            self.assertIn(feature,page)

if __name__=='__main__': unittest.main()

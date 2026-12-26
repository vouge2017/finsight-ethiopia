import importlib.util, tempfile, unittest
from pathlib import Path
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'scripts'/'run_deposit_campaign_simulation.py'
spec=importlib.util.spec_from_file_location('campaign_cli',p); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)

class CampaignCliTests(unittest.TestCase):
    def test_defaults_are_synthetic_and_return_three_scenarios(self):
        result=module.simulate()
        self.assertEqual(result['status'],'synthetic_illustration_unverified')
        self.assertEqual(set(result['scenarios']),{'Conservative','Base','Optimistic'})
        self.assertEqual(result['blended_cost_of_funds_pct'],3.8)
        self.assertTrue(result['channel_mix_valid'])
        self.assertEqual(result['assumptions']['asset_yield_pct'],13.5)
        cases=result['scenarios']
        self.assertAlmostEqual(cases['Conservative']['funded_customers'],cases['Base']['funded_customers']*.70)
        self.assertAlmostEqual(cases['Optimistic']['funded_customers'],cases['Base']['funded_customers']*1.25)
        self.assertAlmostEqual(cases['Base']['cost_of_funds_pct'],3.8)
        self.assertGreater(cases['Base']['estimated_contribution_etb'],0)

    def test_csv_and_html_exports(self):
        with tempfile.TemporaryDirectory() as t:
            result=module.simulate()
            csv_path=module.export_csv(result,Path(t)/'18_Advisor_Reports'/'demo.csv')
            html_path=module.export_html(result,Path(t)/'18_Advisor_Reports'/'demo.html')
            self.assertIn('Conservative',csv_path.read_text(encoding='utf-8-sig'))
            html=html_path.read_text(encoding='utf-8').casefold()
            self.assertIn('synthetic',html)
            for feature in ('eligible segment size','asset yield %','id="matrix"','breakeven frontier','did readiness','1. funnel & reach','2. product mix & rates','3. fixed & acquisition costs','etb \''):
                self.assertIn(feature,html)
            try:
                import PIL  # noqa: F401
            except ImportError:
                with self.assertRaisesRegex(RuntimeError,'Pillow'):
                    module.export_png(result,Path(t)/'18_Advisor_Reports'/'demo.png')
            else:
                png_path=module.export_png(result,Path(t)/'18_Advisor_Reports'/'demo.png')
                self.assertGreater(png_path.stat().st_size,0)

if __name__=='__main__': unittest.main()

import importlib.util, unittest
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

if __name__=='__main__': unittest.main()

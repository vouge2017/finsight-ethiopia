import unittest
from data_factory.line_item_matcher import match_line_item

class LineItemMatcherTests(unittest.TestCase):
    def test_required_ethiopian_bank_labels(self):
        examples={
          'Cash and balances with CBE':'cash_and_bank_balances',
          'Loans and advances to customers':'loans_and_advances_to_customers',
          'Treasury Bills':'investment_securities','Property, plant and equipment':'property_plant_equipment',
          'Total Assets':'assets','Total Capital':'equity','Saving':'savings_deposits','Customer deposits':'deposits','Deposits from customers':'deposits','Due to customers':'deposits','Savings deposits':'savings_deposits','Demand deposits':'demand_deposits','Fixed time deposits':'term_deposits','Gross loans':'gross_loans','Deposits from financial institutions':'deposits_from_financial_institutions',
          'Borrowings':'borrowings','Total Liabilities':'liabilities','Paid up capital':'share_capital',
          'Legal reserve':'legal_reserve','Retained earnings':'retained_earnings','Total Equity':'equity',
          'Interest income':'interest_income','Interest expense':'interest_expense','Net interest income':'nii',
          'Fees and commission income':'fee_commission_income','Other operating income':'other_income',
          'General admin expenses':'opex','Profit before tax':'profit_before_tax','Profit for the year':'net_profit'}
        for label,expected in examples.items():
            with self.subTest(label=label):
                match=match_line_item(label); self.assertEqual(match['canonical_metric_id'],expected); self.assertGreaterEqual(match['confidence'],0.8)

    def test_noise_rows_are_tagged_not_reported_as_unmapped_metrics(self):
        for label in ('Transfer to stage 1','Transfer to stage 2','Transfer to stage 3','New financial assets originated','Loss allowance','Net remeasurement of loss'):
            with self.subTest(label=label): self.assertEqual(match_line_item(label)['method'],'note_or_bulletin_noise')
        self.assertEqual(match_line_item('Total assets')['canonical_metric_id'],'assets')

    def test_unclear_labels_remain_unmapped_and_fuzzy_is_labeled(self):
        self.assertIsNone(match_line_item('Miscellaneous amount')['canonical_metric_id'])
        match=match_line_item('Total asset'); self.assertEqual(match['canonical_metric_id'],'assets'); self.assertIn(match['method'],('exact_alias','fuzzy_candidate'))

if __name__=='__main__': unittest.main()

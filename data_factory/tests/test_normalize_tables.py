import json, tempfile, unittest
from pathlib import Path
from data_factory.normalize_tables import normalize_header, normalize_payload, run

class NormalizeTablesTests(unittest.TestCase):
    def test_date_headers_and_restatement(self):
        self.assertEqual(normalize_header('2024')['fiscal_year'], 2024)
        self.assertTrue(normalize_header('2023 Restated')['restated'])
        self.assertEqual(normalize_header('2024/25')['fiscal_year_end'], 2025)

    def test_classifies_and_reports_unit_scale_without_approving(self):
        result=normalize_payload({'source_document_id':'d','candidates':[{'row_label_verbatim':'Total assets','column_heading_verbatim':'2024','unit_multiplier':1000}]},'raw.json')
        self.assertEqual(result['statement_type_candidate'],'balance_sheet')
        self.assertEqual(result['unit_scale']['label'],'ETB Thousands')
        self.assertEqual(result['review_status'],'candidate_not_verified')
        self.assertEqual(result['candidates'][0]['normalized_period']['fiscal_year'],2024)
        self.assertEqual(result['candidates'][0]['canonical_metric_id'],'assets')

    def test_batch_outputs_summary_and_isolates_bad_input(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'raw'; root.mkdir(); out=Path(t)/'07_Financial_Candidates'
            (root/'table_candidates_a.json').write_text(json.dumps({'source_document_id':'doc','candidates':[{'row_label_verbatim':'Total assets','column_heading_verbatim':'2024','normalized_value':12,'source_pdf_page':4}]}))
            (root/'table_candidates_b.json').write_text('{bad')
            result=run(root,out)
            self.assertEqual(result,{'files_found':2,'files_normalized':1,'candidate_rows':1,'errors':1})
            self.assertTrue((out/'normalization_summary.json').exists())
            self.assertTrue((out/'financial_review_candidates.csv').exists())

if __name__=='__main__': unittest.main()

import csv
import tempfile
import unittest
from pathlib import Path
from data_factory.candidate_diagnostics import diagnose

class CandidateDiagnosticsTests(unittest.TestCase):
    def test_unmapped_frequency_scale_and_year_rates(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'financial_review_candidates.csv'
            with path.open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=['row_label_verbatim','unit_scale_candidate','fiscal_year']);w.writeheader()
                w.writerow({'row_label_verbatim':'ECL allowance movement','unit_scale_candidate':'ETB Millions','fiscal_year':'2023/24'})
                w.writerow({'row_label_verbatim':'ECL allowance movement','unit_scale_candidate':'','fiscal_year':'header unknown'})
                w.writerow({'row_label_verbatim':'Total assets','unit_scale_candidate':'Birr thousands','fiscal_year':'2022/23'})
            result=diagnose(path)
            self.assertEqual(result['rows'],3)
            self.assertEqual(result['top_unmapped_labels'][0],{'label':'ECL allowance movement','count':2})
            self.assertEqual(result['unit_scale_detected_rows'],2)
            self.assertEqual(result['fiscal_year_header_parsed_rows'],2)

if __name__=='__main__': unittest.main()

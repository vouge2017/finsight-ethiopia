import csv, hashlib, json, tempfile, unittest
from pathlib import Path
from data_factory.verify_candidates import validate_rows, run

def row(metric,value,label,sha):
    return {'institution_id':'dashen','source_document_id':'doc_dashen_2024_25','fiscal_year':'2024/25','metric':metric,'normalized_etb_millions':value,'raw_value_token':str(value*1000000),'normalized_value':value*1000000,'unit_multiplier':1,'source_pdf_page':'45','printed_page':'11','printed_page_reviewed':'true','table_title':'Statement of Financial Position','source_sha256':sha,'source_relative_path':'report.pdf','row_label_verbatim':label,'unit_scale_candidate':'ETB','unit_scale_status':'candidate_from_extractor_metadata'}

class VerifyCandidatesTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name); (self.root/'report.pdf').write_bytes(b'synthetic pdf bytes')
        self.sha=hashlib.sha256(b'synthetic pdf bytes').hexdigest()
    def tearDown(self): self.temp.cleanup()

    def test_integrity_scale_and_citation_checks(self):
        rows=[row('assets',100,'Total assets',self.sha),row('liabilities',70,'Total liabilities',self.sha),row('equity',30,'Total equity',self.sha)]
        self.assertTrue(all(x['valid_for_human_approval'] for x in validate_rows(rows,pdf_root=self.root)))
        rows[2]['normalized_etb_millions']=29; rows[2]['normalized_value']=29_000_000
        self.assertTrue(all(x['checks']['balance_sheet_integrity']=='pass' for x in validate_rows(rows,pdf_root=self.root)))
        rows[2]['normalized_etb_millions']=28; rows[2]['normalized_value']=28_000_000
        self.assertTrue(all('balance_sheet_integrity_failed' in x['issues'] for x in validate_rows(rows,pdf_root=self.root)))
        rows[2]['normalized_etb_millions']=30; rows[0]['source_sha256']='a'*64
        self.assertIn('source_sha256_mismatch',validate_rows(rows,pdf_root=self.root)[0]['issues'])
        rows[0]['source_sha256']=self.sha; rows[0]['normalized_value']=102_000_000
        self.assertIn('scale_consistency_mismatch',validate_rows(rows,pdf_root=self.root)[0]['issues'])

    def test_hash_can_come_from_document_id_and_reports_status_separately(self):
        r=row('deposits',12,'Customer deposits',self.sha);r['source_sha256']='';r['source_document_id']=self.sha
        check=validate_rows([r],pdf_root=self.root)[0]
        self.assertEqual(check['checks']['source_hash_verification'],'match')
        missing=row('deposits',12,'Customer deposits',self.sha);missing['source_relative_path']='missing.pdf';missing['source_pdf_name']='missing.pdf'
        check=validate_rows([missing],pdf_root=self.root)[0]
        self.assertEqual(check['checks']['source_hash_verification'],'file_missing')
        self.assertIn('source_pdf_not_found',check['issues'])

    def test_unverified_scale_and_unreviewed_printed_page_block_row(self):
        r=row('deposits',12,'Customer deposits',self.sha);r['unit_scale_candidate']='unverified';r['unit_scale_status']='unverified_scale';r['unit_multiplier']=''
        self.assertIn('unit_scale_unverified',validate_rows([r],pdf_root=self.root)[0]['issues'])
        r=row('deposits',12,'Customer deposits',self.sha);r['printed_page_reviewed']='false'
        self.assertIn('printed_page_not_reviewer_confirmed',validate_rows([r],pdf_root=self.root)[0]['issues'])

    def test_raw_labels_map_to_canonical_metrics_for_batch_validation(self):
        candidates=[row('',100,'Total assets',self.sha),row('',70,'Total liabilities',self.sha),row('',30,'Total equity',self.sha)]
        for item in candidates: item.pop('metric',None)
        checks=validate_rows(candidates,pdf_root=self.root)
        self.assertEqual([item['metric'] for item in checks],['assets','liabilities','equity'])
        self.assertTrue(all(item['valid_for_human_approval'] for item in checks))

    def test_balance_sheet_totals_reconcile_across_pages_of_same_source(self):
        rows=[row('assets',100,'Total assets',self.sha),row('liabilities',70,'Total liabilities',self.sha),row('equity',30,'Total equity',self.sha)]
        rows[0]['source_pdf_page']='8'; rows[1]['source_pdf_page']='9'; rows[2]['source_pdf_page']='10'
        self.assertTrue(all(x['checks']['balance_sheet_integrity']=='pass' for x in validate_rows(rows,pdf_root=self.root)))

    def test_raw_date_header_normalizes_before_balance_grouping(self):
        rows=[row('assets',100,'Total assets',self.sha),row('liabilities',70,'Total liabilities',self.sha),row('equity',30,'Total equity',self.sha)]
        for item in rows: item.pop('fiscal_year',None); item['period_raw']='As at 30 June 2023'; item.pop('period_normalized',None)
        self.assertTrue(all(x['checks']['balance_sheet_integrity']=='pass' for x in validate_rows(rows,pdf_root=self.root)))

    def test_adjacent_balance_missing_is_diagnostic(self):
        r=row('assets',100,'Total assets',self.sha); r['opening_balance_value']=''; r['adjacent_year_closing_value']='90'
        self.assertIn('MISSING_ADJACENT_OPENING_BALANCE',validate_rows([r],pdf_root=self.root)[0]['issues'])

    def test_batch_report_counts_blockers_and_collapsed_duplicates(self):
        source=self.root/'duplicates.csv';out=self.root/'dupe-review'
        candidate=row('deposits',12,'Customer deposits',self.sha)
        with source.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(candidate));w.writeheader();w.writerow(candidate);w.writerow(candidate)
        report=run(source,out,'batch',pdf_root=self.root)
        self.assertEqual(report['rows_input'],2);self.assertEqual(report['rows_reviewed'],1);self.assertEqual(report['duplicates_collapsed'],1)
        self.assertEqual(report['rows_approved'],0);self.assertIn('issue_code_counts',report)

    def test_batch_only_reports_and_interactive_requires_explicit_yes(self):
        source=self.root/'candidates.csv'; out=self.root/'review'
        candidate=row('deposits',12,'Customer deposits',self.sha); columns=list(candidate)
        with source.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=columns); w.writeheader(); w.writerow(candidate)
        batch=run(source,out,'batch',pdf_root=self.root); self.assertEqual(batch['rows_approved'],0)
        result=run(source,out,'interactive','reviewer@example.test',input_fn=lambda _: 'y',pdf_root=self.root)
        payload=json.loads((out/'approved_observations.json').read_text())
        self.assertEqual(result['rows_approved'],1)
        self.assertEqual(payload['observations'][0]['review']['auditor'],'reviewer@example.test')

if __name__=='__main__': unittest.main()

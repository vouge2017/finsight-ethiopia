import json, tempfile, unittest
from pathlib import Path
from data_factory.normalize_tables import normalize_header, normalize_payload, run

class NormalizeTablesTests(unittest.TestCase):
    def test_date_headers_and_restatement(self):
        self.assertEqual(normalize_header('2024')['fiscal_year'], 2024)
        self.assertTrue(normalize_header('2023 Restated')['restated'])
        self.assertEqual(normalize_header('2024/25')['fiscal_year_end'], 2025)
        self.assertEqual(normalize_header('30 June 2019')['normalized'],'2018/19')
        self.assertEqual(normalize_header('June 30, 2024')['normalized'],'2023/24')
        self.assertEqual(normalize_header('As at 30 June 2023')['normalized'],'2022/23')
        self.assertEqual(normalize_header('2023-24')['normalized'],'2023/24')
        self.assertEqual(normalize_header('2019')['fiscal_year'],2019)
        ec=normalize_header('2016 E.C. (2023/24)')
        self.assertEqual(ec['normalized'],'2023/24'); self.assertEqual(ec['ethiopian_calendar_year'],2016)

    def test_classifies_and_reports_unit_scale_without_approving(self):
        result=normalize_payload({'source_document_id':'d','candidates':[{'row_label_verbatim':'Total assets','column_heading_verbatim':'2024','unit_multiplier':1000}]},'raw.json')
        self.assertEqual(result['statement_type_candidate'],'balance_sheet')
        self.assertEqual(result['unit_scale']['label'],'ETB Thousands')
        self.assertEqual(result['review_status'],'candidate_not_verified')
        self.assertEqual(result['candidates'][0]['normalized_period']['fiscal_year'],2024)
        self.assertEqual(result['candidates'][0]['canonical_metric_id'],'assets')

    def test_text_unit_label_variants_are_review_candidates(self):
        from data_factory.normalize_tables import unit_scale
        for text,expected in [("In Birr'000",1000),("Birr'000",1000),("Birr '000",1000),("In Birr millions",1000000),("ETB millions",1000000),("In ETB'000",1000)]:
            with self.subTest(text=text):
                scale=unit_scale({'unit':text,'candidates':[]})
                self.assertEqual(scale['multiplier'],expected)
                self.assertEqual(scale['status'],'candidate_from_text_unit_label')

    def test_filename_identity_hash_and_sources_are_candidate_provenance(self):
        from data_factory.normalize_tables import extract_sha256
        digest='a'*64
        payload={'source_document_id':digest,'source_pdf_name':'Wegagen-Bank-Annual-Report-2016-17.pdf','candidates':[{'row_label_verbatim':'Total assets','column_heading_verbatim':'2016/17','raw_value_token':'100'}]}
        result=normalize_payload(payload,'raw.json')
        row=result['candidates'][0]
        self.assertEqual(result['source_sha256'],digest)
        self.assertEqual(row['institution_id'],'wegagen');self.assertEqual(row['institution_id_source'],'filename')
        self.assertEqual(row['fiscal_year'],'2016/17');self.assertEqual(row['fiscal_year_source'],'header')
        self.assertEqual(extract_sha256('document-sha256:'+digest),digest)

    def test_filename_alias_registry_and_year_formats_leave_ambiguous_values_null(self):
        from data_factory.normalize_tables import institution_from_filename,fiscal_year_from_filename
        for filename,expected in [('Wegagen-Bank-2016-17.pdf','wegagen'),('Dashen-2016/17.pdf','dashen'),('Commercial-Bank-of-Ethiopia-2023-24.pdf','cbe'),('Cooperative-Bank-of-Oromia-2023-24.pdf','cbo'),('Bank-of-Abyssinia-2023-24.pdf','boa'),('NIB-2019-20.pdf','nib'),('Hibret-2023-24.pdf','hibret'),('Awash-2023-24.pdf','awash'),('Zemen-2023-24.pdf','zemen')]:
            self.assertEqual(institution_from_filename(filename)[0],expected)
        self.assertEqual(institution_from_filename('Annual-Report-2016-17.pdf'),(None,'unknown'))
        self.assertEqual(fiscal_year_from_filename('Annual-Report-2016/17.pdf'),('2016/17','filename'))
        self.assertEqual(fiscal_year_from_filename('Report-2016-17-versus-2015-16.pdf'),(None,'unknown'))

    def test_unrecognized_or_currency_only_scale_is_unverified(self):
        from data_factory.normalize_tables import unit_scale
        result=unit_scale({'candidates':[{'unit_multiplier':1.0,'currency':'ETB'}]})
        self.assertEqual(result['status'],'unverified_scale');self.assertIsNone(result['multiplier'])

    def test_identical_candidates_collapse_and_count(self):
        payload={'source_document_id':'d','candidates':[{'source_pdf_page':79,'row_label_verbatim':'Total assets','column_heading_verbatim':'2016/17','raw_value_token':None},{'source_pdf_page':79,'row_label_verbatim':'Total assets','column_heading_verbatim':'2016/17','raw_value_token':None}]}
        result=normalize_payload(payload,'Wegagen-2016-17.json')
        self.assertEqual(len(result['candidates']),1);self.assertEqual(result['duplicates_collapsed'],1);self.assertEqual(result['candidates'][0]['duplicate_count'],2)

    def test_batch_outputs_summary_and_isolates_bad_input(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'raw'; root.mkdir(); out=Path(t)/'07_Financial_Candidates'
            (root/'table_candidates_a.json').write_text(json.dumps({'source_document_id':'doc','candidates':[{'row_label_verbatim':'Total assets','column_heading_verbatim':'2024','normalized_value':12,'source_pdf_page':4,'raw_value_token':None},{'row_label_verbatim':'Total assets','column_heading_verbatim':'2024','normalized_value':12,'source_pdf_page':4,'raw_value_token':None}]}))
            (root/'table_candidates_b.json').write_text('{bad')
            result=run(root,out)
            self.assertEqual(result,{'files_found':2,'files_normalized':1,'candidate_rows':1,'duplicates_collapsed':1,'errors':1})
            self.assertTrue((out/'normalization_summary.json').exists())
            self.assertTrue((out/'financial_review_candidates.csv').exists())

if __name__=='__main__': unittest.main()

import unittest
from data_factory.ingest_verified_data import merge_approved

class IngestVerifiedDataTests(unittest.TestCase):
    def setUp(self):
        self.dataset={'institutions':[{'id':'bank'}],'source_documents':[{'id':'doc'}],'observations':[{'id':'old','institution_id':'bank','source_document_id':'doc','fiscal_year':'2023/24','metric':'assets','value':10,'pdf_page':'1'}]}
        self.record={'institution_id':'bank','source_document_id':'doc','fiscal_year':'2024/25','metric':'assets','value':12,'raw_value':12000000,'raw_unit':'ETB millions','pdf_page':'2','statement_or_section':'Balance Sheet','verbatim_line_item':'Total assets','verification_status':'verified_audited','review':{'human_approved':True,'auditor':'reviewer','approved_at_utc':'2026-12-23T00:00:00Z','source_sha256':'a'*64}}
    def test_additive_only_preserves_prior_records(self):
        result,stats=merge_approved(self.dataset,{'observations':[self.record]})
        self.assertEqual(stats['added'],1); self.assertEqual(result['observations'][0],self.dataset['observations'][0])
        self.assertTrue(result['observations'][1]['id'].startswith('obs_ingest_'))
    def test_conflict_and_unapproved_data_fail_closed(self):
        conflicting={**self.record,'fiscal_year':'2023/24','value':999}
        with self.assertRaisesRegex(ValueError,'overwrite is prohibited'): merge_approved(self.dataset,{'observations':[conflicting]})
        with self.assertRaisesRegex(ValueError,'explicit human approval'): merge_approved(self.dataset,{'observations':[{**self.record,'review':{}}]})
    def test_accepts_explicitly_approved_source_registration(self):
        source={'id':'new-doc','institution_id':'bank','title':'Reviewed report','fiscal_year':'2024/25','period_end_date':'2025-06-30','statement_basis':'standalone','type':'annual_report','status':'citation_only','review':{'human_approved':True,'auditor':'reviewer','approved_at_utc':'2026-12-23T00:00:00Z','source_sha256':'b'*64}}
        record={**self.record,'source_document_id':'new-doc'}
        result,stats=merge_approved(self.dataset,{'source_documents':[source],'observations':[record]})
        self.assertEqual(stats['sources_added'],1)
        self.assertEqual(result['source_documents'][-1]['id'],'new-doc')

    def test_rejects_unregistered_source_and_null_value(self):
        with self.assertRaisesRegex(ValueError,'Unknown source_document_id'): merge_approved(self.dataset,{'observations':[{**self.record,'source_document_id':'new'}]})
        with self.assertRaisesRegex(ValueError,'cannot be missing'): merge_approved(self.dataset,{'observations':[{**self.record,'value':None}]})

if __name__=='__main__': unittest.main()

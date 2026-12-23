import json, tempfile, unittest
from pathlib import Path
from data_factory.isolate_errors import inspect, run

class IsolateErrorsTests(unittest.TestCase):
    def test_isolates_encrypted_and_page_error_docs_and_skips_bad_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'documents'; root.mkdir()
            (root / 'a.json').write_text(json.dumps({'status':'encrypted','document_id':'a','relative_path':'a.pdf','pages':[],'errors':['locked']}))
            (root / 'b.json').write_text(json.dumps({'status':'extracted_with_page_errors','document_id':'b','relative_path':'b.pdf','pages':[{'pdf_page':7,'page_error':'bad'}],'errors':['page 7']}))
            (root / 'bad.json').write_text('{broken')
            report = inspect(Path(tmp))
            self.assertEqual(report['encrypted_documents'], 1)
            self.assertEqual(report['documents_with_page_errors'], 1)
            self.assertEqual(len(report['malformed_outputs']), 1)
            out = Path(tmp) / 'review'; run(Path(tmp), out)
            self.assertTrue((out / 'isolated_error_summary.json').is_file())
            self.assertTrue((out / 'isolated_error_review.csv').is_file())

if __name__ == '__main__': unittest.main()

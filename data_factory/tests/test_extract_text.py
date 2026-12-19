import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_text


class TextExtractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.source = self.base / "reports"
        self.source.mkdir()
        self.output = self.base / "extracted"

    def tearDown(self):
        self.temp.cleanup()

    def make_text_pdf(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        writer = PdfWriter()
        page = writer.add_blank_page(width=612, height=792)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        stream = DecodedStreamObject()
        safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream.set_data(f"BT /F1 12 Tf 40 740 Td ({safe}) Tj ET".encode("latin-1"))
        page[NameObject("/Contents")] = writer._add_object(stream)
        with path.open("wb") as output:
            writer.write(output)

    def test_extracts_page_mapped_text_sections_and_explicit_printed_page(self):
        path = self.source / "CBE Annual Report 2023-24.pdf"
        self.make_text_pdf(path, "Statement of Financial Position\nTotal assets 12,345\nPage 42")
        result = extract_text.extract_document(path, self.source)
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["document_id"], "sha256:" + result["sha256"])
        self.assertEqual(result["pages"][0]["pdf_page"], 1)
        self.assertIn("Total assets", result["pages"][0]["text"])
        self.assertEqual(result["pages"][0]["printed_page_candidate"]["value"], "42")
        self.assertEqual(result["pages"][0]["section_candidates"], ["statement_of_financial_position"])
        self.assertEqual(result["quality_assessment"], "native_text_on_all_pages")
        self.assertFalse(result["ocr_performed"])

    def test_image_only_blank_page_is_candidate_not_verified_ocr(self):
        path = self.source / "scan.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        with path.open("wb") as stream:
            writer.write(stream)
        result = extract_text.extract_document(path, self.source)
        self.assertEqual(result["quality_assessment"], "no_native_text_ocr_candidate")
        self.assertFalse(result["pages"][0]["native_text_available"])
        self.assertIsNone(result["pages"][0]["printed_page_candidate"])

    def test_batch_preserves_registry_id_and_resumes_by_hash(self):
        path = self.source / "report.pdf"
        self.make_text_pdf(path, "Notes to the financial statements")
        registry = self.base / "registry.json"
        registry.write_text(json.dumps([{"relative_path": "report.pdf", "document_id": "doc_test_001"}]), encoding="utf-8")
        first = extract_text.run(self.source, self.output, registry_path=registry)
        self.assertEqual(first["documents_extracted_this_run"], 1)
        doc_files = list((self.output / "documents").glob("*.json"))
        self.assertEqual(len(doc_files), 1)
        payload = json.loads(doc_files[0].read_text(encoding="utf-8"))
        self.assertEqual(payload["document_id"], "doc_test_001")
        self.assertTrue((self.output / "extraction.log").exists())
        second = extract_text.run(self.source, self.output, resume=True, registry_path=registry)
        self.assertEqual(second["documents_skipped_on_resume"], 1)

    def test_refuses_output_inside_source_and_nonempty_without_resume(self):
        with self.assertRaises(ValueError):
            extract_text.run(self.source, self.source / "output")
        self.output.mkdir()
        (self.output / "keep.txt").write_text("keep", encoding="utf-8")
        with self.assertRaises(ValueError):
            extract_text.run(self.source, self.output)
        self.assertEqual((self.output / "keep.txt").read_text(encoding="utf-8"), "keep")

    def test_corrupt_pdf_is_reported_and_does_not_stop_batch(self):
        (self.source / "a-bad.pdf").write_bytes(b"%PDF-invalid")
        self.make_text_pdf(self.source / "z-good.pdf", "Readable page")
        summary = extract_text.run(self.source, self.output)
        self.assertEqual(summary["pdf_files_found"], 2)
        self.assertEqual(summary["documents_extracted_this_run"], 2)
        self.assertTrue((self.output / "extraction_errors.csv").exists())
        docs = [json.loads(p.read_text(encoding="utf-8")) for p in (self.output / "documents").glob("*.json")]
        self.assertEqual({d["status"] for d in docs}, {"extraction_error", "extracted"})

    def test_identical_pdf_copies_get_separate_page_records(self):
        first = self.source / "copy-a.pdf"
        second = self.source / "nested" / "copy-b.pdf"
        self.make_text_pdf(first, "Same bytes")
        second.parent.mkdir(parents=True)
        shutil.copyfile(first, second)
        result = extract_text.run(self.source, self.output)
        self.assertEqual(result["pdf_files_found"], 2)
        self.assertEqual(len(list((self.output / "documents").glob("*.json"))), 2)

    def test_input_pdf_is_never_modified(self):
        path = self.source / "report.pdf"
        self.make_text_pdf(path, "Preserve source")
        before = path.read_bytes()
        extract_text.run(self.source, self.output)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

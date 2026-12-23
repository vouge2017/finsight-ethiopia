import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reconcile_registry


class ReconcileRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.docs = self.base / "documents"
        self.docs.mkdir()
        self.output = self.base / "recon output"

    def tearDown(self):
        self.temp.cleanup()

    def make_file(self, rel_path, content=b"test content"):
        p = self.docs / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)
        return p

    def make_preliminary_csv(self, rows, path=None):
        if path is None:
            path = self.base / "FinSight_Document_List.csv"
        fieldnames = ["Document_Number", "File_Name", "Relative_Path", "Size_Bytes", "SHA256", "Copy_Status", "Preliminary_Status"]
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
        return path

    def test_matched_file(self):
        content = b"hello world pdf content"
        self.make_file("report1.pdf", content)
        import hashlib
        sha = hashlib.sha256(content).hexdigest()
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "report1.pdf",
            "Relative_Path": "report1.pdf",
            "Size_Bytes": str(len(content)),
            "SHA256": sha,
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertEqual(summary["total_registered"], 1)
        self.assertEqual(summary["matched"], 1)
        self.assertEqual(summary["changed"], 0)
        self.assertEqual(summary["missing"], 0)

    def test_missing_file(self):
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "nonexistent.pdf",
            "Relative_Path": "nonexistent.pdf",
            "Size_Bytes": "1000",
            "SHA256": "abc123",
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertEqual(summary["total_registered"], 1)
        self.assertEqual(summary["matched"], 0)
        self.assertEqual(summary["missing"], 1)

    def test_changed_file(self):
        self.make_file("report1.pdf", b"original content")
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "report1.pdf",
            "Relative_Path": "report1.pdf",
            "Size_Bytes": "9999",
            "SHA256": "wronghash",
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertEqual(summary["total_registered"], 1)
        self.assertEqual(summary["matched"], 0)
        self.assertEqual(summary["changed"], 1)
        self.assertEqual(summary["missing"], 0)

    def test_missing_required_column(self):
        path = self.base / "bad.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["Document_Number", "File_Name"])
            writer.writeheader()
            writer.writerow({"Document_Number": "DOC-001", "File_Name": "test.pdf"})
        with self.assertRaises(ValueError):
            reconcile_registry.reconcile(path, self.docs, self.output)

    def test_path_traversal_blocked(self):
        self.make_file("safe.pdf", b"content")
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "safe.pdf",
            "Relative_Path": "../../../etc/passwd",
            "Size_Bytes": "100",
            "SHA256": "abc",
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        # The path traversal should result in a MISSING status (file not found within root)
        self.assertEqual(summary["missing"], 1)

    def test_nested_path(self):
        content = b"nested pdf"
        self.make_file("2023/Reports/bank_report.pdf", content)
        import hashlib
        sha = hashlib.sha256(content).hexdigest()
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "bank_report.pdf",
            "Relative_Path": "2023/Reports/bank_report.pdf",
            "Size_Bytes": str(len(content)),
            "SHA256": sha,
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertEqual(summary["matched"], 1)

    def test_windows_style_path(self):
        content = b"windows path pdf"
        # Create the file using OS-appropriate path separators
        p = self.docs / "2023" / "Reports" / "bank.pdf"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)
        import hashlib
        sha = hashlib.sha256(content).hexdigest()
        # Use Windows-style backslashes in the CSV (as the founder would have)
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "bank.pdf",
            "Relative_Path": "2023\\Reports\\bank.pdf",
            "Size_Bytes": str(len(content)),
            "SHA256": sha,
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertEqual(summary["matched"], 1)

    def test_official_inventory_match_checks_path_and_hash(self):
        import hashlib
        content = b"official matched bytes"
        self.make_file("report.pdf", content)
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "PRELIM-7", "File_Name": "report.pdf",
            "Relative_Path": "report.pdf", "Size_Bytes": str(len(content)),
            "SHA256": hashlib.sha256(content).hexdigest(),
            "Copy_Status": "Copied", "Preliminary_Status": "Registered",
        }])
        inv = self.base / "official"
        inv.mkdir()
        with (inv / "document_registry.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["relative_path", "sha256"])
            writer.writeheader()
            writer.writerow({"relative_path": "report.pdf", "sha256": "0" * 64})
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output, inv)
        report = Path(summary["report_path"]).read_text(encoding="utf-8")
        self.assertEqual(summary["official_inventory_not_found"], 0)
        self.assertEqual(summary["official_inventory_matches"], 0)
        self.assertEqual(summary["official_inventory_hash_mismatches"], 1)
        self.assertIn("HASH_MISMATCH", report)

    def test_rejects_output_inside_document_tree(self):
        csv_path = self.make_preliminary_csv([])
        with self.assertRaisesRegex(ValueError, "outside the document source tree"):
            reconcile_registry.reconcile(csv_path, self.docs, self.docs / "reports")

    def test_input_flag_is_alias_for_legacy_documents_flag(self):
        self.make_file("report.pdf", b"alias test")
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-CLI", "File_Name": "report.pdf", "Relative_Path": "report.pdf",
            "Size_Bytes": "10", "SHA256": "", "Copy_Status": "Copied", "Preliminary_Status": "Registered",
        }])
        output = self.base / "cli-output"
        with redirect_stdout(io.StringIO()):
            code = reconcile_registry.main(["--preliminary", str(csv_path), "--input", str(self.docs), "--output", str(output)])
        self.assertEqual(code, 0)
        self.assertEqual(len(list(output.glob("reconciliation_report_*.csv"))), 1)

    def test_output_files_created(self):
        content = b"test"
        self.make_file("test.pdf", content)
        import hashlib
        sha = hashlib.sha256(content).hexdigest()
        csv_path = self.make_preliminary_csv([{
            "Document_Number": "DOC-001",
            "File_Name": "test.pdf",
            "Relative_Path": "test.pdf",
            "Size_Bytes": str(len(content)),
            "SHA256": sha,
            "Copy_Status": "Copied",
            "Preliminary_Status": "Registered",
        }])
        summary = reconcile_registry.reconcile(csv_path, self.docs, self.output)
        self.assertTrue(Path(summary["report_path"]).exists())
        self.assertTrue(Path(summary["summary_path"]).exists())


if __name__ == "__main__":
    unittest.main()

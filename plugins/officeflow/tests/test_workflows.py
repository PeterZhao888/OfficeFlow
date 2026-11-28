"""Run OfficeFlow acceptance tests against a selected installed plugin."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen.canvas import Canvas


def run(*arguments, expected=0):
    command = [str(argument) for argument in arguments]
    result = subprocess.run(command, encoding="utf-8", errors="replace",
                            capture_output=True, timeout=180)
    if result.returncode != expected:
        raise AssertionError(f"{command}\nexit {result.returncode}\n{result.stdout}\n{result.stderr}")
    return result.stdout, result.stderr


def sha256(path):
    if len(str(path)) >= 260:
        path = Path("\\\\?\\" + str(path))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def office_processes():
    listed = run("tasklist.exe", "/FO", "CSV", "/NH")[0]
    names = {"winword.exe", "excel.exe", "powerpnt.exe", "cscript.exe"}
    return {tuple(row[:2]) for row in csv.reader(io.StringIO(listed)) if row and row[0].lower() in names}


class OfficeFlowTests(unittest.TestCase):
    def setUp(self):
        self.work = self.base / self._testMethodName
        self.work.mkdir()

    def pdf(self, *arguments, expected=0):
        return run(sys.executable, self.scripts / "officeflow_pdf.py", *arguments, expected=expected)

    def office(self, *arguments, expected=0):
        return run(sys.executable, self.scripts / "officeflow_office.py", *arguments, expected=expected)

    def inspect(self, path):
        return json.loads(self.pdf("inspect", path, "--text")[0])

    def quality(self, path, *options):
        return json.loads(self.pdf("quality", path, "--dpi", "96", *options)[0])

    def source(self, name, texts):
        output = self.work / name
        fixture = Canvas(str(output), pagesize=(612, 792), pageCompression=0)
        for text in texts:
            for y in range(80, 740, 22):
                fixture.drawString(40, y, text)
            fixture.showPage()
        fixture.save()
        return output

    def assert_no_staging(self):
        self.assertFalse(list(self.work.rglob(".officeflow-*")))
        self.assertFalse(list(self.work.glob("of-*")))

    def test_dependency_detector_and_missing_python_package(self):
        script = self.scripts / "officeflow_environment.py"
        full = json.loads(run(sys.executable, script, "--tessdata", self.tessdata)[0])
        self.assertTrue(full["officecli"])
        self.assertTrue(full["windows_script_host"])
        self.assertTrue(all(full["office_com_registered"].values()))
        self.assertTrue(all(package["available"] for package in full["python_packages"].values()))
        self.assertTrue(all(full["ocr_language_files"].values()))

        clean = json.loads(run(sys.executable, "-S", script, "--tessdata", self.work)[0])
        self.assertFalse(clean["python_packages"]["pypdf"]["available"])
        self.assertFalse(any(clean["ocr_language_files"].values()))
        pdf = self.source("sample.pdf", ["PDF SAMPLE"])
        error = run(sys.executable, "-S", self.scripts / "officeflow_pdf.py", "inspect", pdf, expected=1)[1]
        self.assertIn("Install requirements.txt", error)
        self.assert_no_staging()

    def test_native_batch_exports_officecli_edits_and_cleanup(self):
        if self.skip_native:
            self.skipTest("Native Office tests explicitly disabled.")
        word = self.work / "Word sample.docx"
        excel = self.work / "Excel sample.xlsx"
        slides = self.work / "Slides sample.pptx"
        fixtures = [
            (word, "OfficeFlow Word export",
             ("add", word, "/body", "--type", "paragraph", "--prop", "text=OfficeFlow Word export")),
            (excel, "OfficeFlow Excel export",
             ("set", excel, "/Sheet1/A1", "--prop", "value=OfficeFlow Excel export")),
            (slides, "OfficeFlow PowerPoint export",
             ("add", slides, "/", "--type", "slide", "--prop", "title=OfficeFlow PowerPoint export")),
        ]
        for source, _, edit in fixtures:
            run("officecli", "create", source)
            run("officecli", *edit)
            run("officecli", "validate", source)

        nested = self.work / ("长路径 文件夹 " + "Z" * 67)
        nested.mkdir()
        long_source = nested / ("中文 长文件名 " + "L" * 170 + ".docx")
        self.assertGreater(len(str(long_source)), 260)
        shutil.copyfile(word, Path("\\\\?\\" + str(long_source)))
        cases = [(long_source, fixtures[0][1]), (excel, fixtures[1][1]), (slides, fixtures[2][1])]
        hashes = {source: sha256(source) for source in (word, long_source, excel, slides)}
        start = office_processes()
        self.office(*(source for source, _ in cases), "--output-dir", self.work, "--timeout", "55")
        for source, marker in cases:
            with self.subTest(source=source.suffix):
                pdf = self.work / source.with_suffix(".pdf").name
                doc = self.inspect(pdf)
                self.assertEqual(doc["page_count"], 1)
                self.assertIn(marker, " ".join(doc["pages"][0]["text"].split()))
                self.assertTrue(self.quality(pdf, "--expect-pages", "1", "--require-content")["passed"])
                before = sha256(pdf)
                error = self.office(source, "--output", pdf, expected=1)[1]
                self.assertIn("already exists", error)
                self.assertEqual(sha256(pdf), before)
        for source, before in hashes.items():
            self.assertEqual(sha256(source), before)

        for _ in range(12):
            extra = office_processes() - start
            if not extra:
                break
            time.sleep(0.5)
        self.assertFalse(extra, f"New Office/Script Host process remained after normal export: {extra}")
        self.assert_no_staging()

    def test_office_timeout_conflict_and_invalid_container(self):
        if self.skip_native:
            self.skipTest("Native Office tests explicitly disabled.")
        word = self.work / "超时 测试.docx"
        run("officecli", "create", word)
        digest = sha256(word)
        timed_out = self.work / "timed out.pdf"
        self.assertIn("timed out", self.office(word, "--output", timed_out, "--timeout", "0.001", expected=1)[1])
        self.assertFalse(timed_out.exists())
        self.assertEqual(sha256(word), digest)
        self.assert_no_staging()

        damaged = self.work / "damaged.docx"
        damaged.write_bytes(b"Not an OOXML package")
        broken_out = self.work / "damaged.pdf"
        self.assertIn("Damaged or encrypted", self.office(damaged, "--output", broken_out, expected=1)[1])
        self.assertFalse(broken_out.exists())

        alternate = self.work / "alternate"
        alternate.mkdir()
        clash = alternate / word.name
        shutil.copyfile(word, clash)
        conflict = self.office(word, clash, "--output-dir", self.work, expected=1)[1]
        self.assertIn("colliding PDF basenames", conflict)
        self.assertFalse(word.with_suffix(".pdf").exists())

    def test_pdf_merge_split_rotate_watermark_extract_compress_and_quality(self):
        first = self.source("封面 测试.pdf", ["COVER ALPHA"])
        second = self.source("Appendix.pdf", ["APPENDIX BRAVO", "APPENDIX CHARLIE"])
        originals = {source: sha256(source) for source in (first, second)}
        merged = self.work / "combined.pdf"
        self.pdf("merge", merged, first, second)
        self.assertEqual(self.inspect(merged)["page_count"], 3)
        split = self.work / "单页"
        self.pdf("split", merged, split)
        parts = sorted(split.glob("*.pdf"))
        self.assertEqual(len(parts), 3)
        for part, marker in zip(parts, ("COVER ALPHA", "APPENDIX BRAVO", "APPENDIX CHARLIE")):
            self.assertIn(marker, self.inspect(part)["pages"][0]["text"])
        self.assertTrue(self.quality(parts[0], "--reference", first)["passed"])

        rotated = self.work / "rotated.pdf"
        self.pdf("rotate", merged, rotated, 90, "--pages", 2)
        self.assertEqual([page["rotation"] for page in self.inspect(rotated)["pages"]], [0, 90, 0])
        self.assertTrue(self.quality(rotated, "--expect-pages", 3)["passed"])
        wrong = json.loads(self.pdf("quality", rotated, "--reference", merged, expected=1)[0])
        self.assertFalse(wrong["passed"])

        marked = self.work / "watermark.pdf"
        self.pdf("watermark", merged, marked, "--text", "REVIEW")
        self.assertIn("REVIEW", self.inspect(marked)["pages"][2]["text"])
        extracted = self.work / "文字提取.txt"
        self.pdf("extract", marked, extracted)
        self.assertIn("APPENDIX CHARLIE", extracted.read_text(encoding="utf-8"))

        compressed = self.work / "compressed.pdf"
        result = json.loads(self.pdf("compress", second, compressed)[0])
        self.assertGreater(result["saved_bytes"], 0)
        comparison = self.quality(compressed, "--expect-pages", "2", "--reference", second)
        self.assertTrue(comparison["passed"])
        self.assertTrue(all(page["changed_pixel_fraction"] == 0 for page in comparison["pages"]))
        self.assertEqual(self.inspect(compressed), self.inspect(second))

        previews = self.work / "预览 PNG"
        self.pdf("render", compressed, previews, "--dpi", 96)
        files = sorted(previews.glob("*.png"))
        self.assertEqual(len(files), 2)
        for preview in files:
            with Image.open(preview) as image:
                image.verify()
        before = sha256(merged)
        self.assertIn("already exists", self.pdf("merge", merged, second, expected=1)[1])
        self.assertEqual(sha256(merged), before)
        for source, digest in originals.items():
            self.assertEqual(sha256(source), digest)
        self.assert_no_staging()

    def test_damaged_pdf_rolls_back_and_preserves_inputs(self):
        damaged = self.work / "损坏.pdf"
        damaged.write_bytes(b"%PDF-1.7\nincomplete\n")
        old = sha256(damaged)
        destination = self.work / "broken-output.pdf"
        good = self.source("valid.pdf", ["VALID"])
        before = sha256(good)
        self.assertIn("merge:", self.pdf("merge", destination, good, damaged, expected=1)[1])
        self.assertFalse(destination.exists())
        self.assertEqual(sha256(damaged), old)
        self.assertEqual(sha256(good), before)
        self.assert_no_staging()

    def test_ocr_english_and_chinese_search_layer_and_fidelity(self):
        font = ImageFont.truetype(str(self.chinese_font), 74)
        scan = self.work / "双语 扫描件.pdf"
        fixture = Canvas(str(scan), pagesize=(600, 360))
        for index, text in enumerate(("OFFICEFLOW SCAN ALPHA", "中文文档测试"), 1):
            image = Image.new("RGB", (1200, 720), "white")
            ImageDraw.Draw(image).text((65, 180), text, font=font, fill="black")
            png = self.work / f"source-{index}.png"
            image.save(png)
            fixture.drawImage(str(png), 0, 0, width=600, height=360)
            fixture.showPage()
        fixture.save()
        old = sha256(scan)
        self.assertEqual([page["text_characters"] for page in self.inspect(scan)["pages"]], [0, 0])
        out = self.work / "可搜索.pdf"
        inputs = self.work / "OCR input pages"
        self.pdf("split", scan, inputs)
        recognized = []
        for page, code in zip(sorted(inputs.glob("*.pdf")), ("eng", "chi_sim")):
            result = self.work / f"recognized-{code}.pdf"
            self.pdf("ocr", page, result, "--language", code, "--tessdata", self.tessdata)
            recognized.append(result)
        self.pdf("merge", out, *recognized)
        pages = self.inspect(out)["pages"]
        self.assertEqual(len(pages), 2)
        self.assertIn("OFFICEFLOWSCANALPHA", "".join(pages[0]["text"].split()))
        self.assertIn("中文文档测试", "".join(pages[1]["text"].split()))
        compare = self.quality(out, "--expect-pages", "2", "--require-content",
                               "--reference", scan, "--max-changed", "0.01")
        self.assertTrue(compare["passed"])
        print(f"OCR changed pixel fractions: {[row['changed_pixel_fraction'] for row in compare['pages']]}")
        self.assertEqual(sha256(scan), old)

        missing = self.work / "missing model.pdf"
        message = self.pdf("ocr", scan, missing, "--language", "eng+chi_sim", "--tessdata", self.work, expected=1)[1]
        self.assertIn("Missing OCR language model", message)
        self.assertFalse(missing.exists())
        self.assert_no_staging()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plugin-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tessdata", type=Path, required=True)
    parser.add_argument("--chinese-font", type=Path,
                        default=Path(os.environ["SystemRoot"]) / "Fonts" / "simhei.ttf")
    parser.add_argument("--work-dir", type=Path, default=Path(".officeflow-test"))
    parser.add_argument("--skip-native", action="store_true")
    args = parser.parse_args()
    args.work_dir.mkdir(parents=True, exist_ok=True)
    OfficeFlowTests.base = Path(tempfile.mkdtemp(prefix="v1-", dir=args.work_dir.resolve()))
    OfficeFlowTests.scripts = args.plugin_root.resolve() / "skills" / "office-workflow" / "scripts"
    OfficeFlowTests.tessdata = args.tessdata.resolve()
    OfficeFlowTests.chinese_font = args.chinese_font.resolve()
    OfficeFlowTests.skip_native = args.skip_native
    os.environ.update(OFFICECLI_SKIP_UPDATE="1", OFFICECLI_NO_AUTO_RESIDENT="1")
    system_temp = Path(tempfile.gettempdir())
    prior_scratch = set(system_temp.glob("of-*"))
    print(f"Acceptance outputs: {OfficeFlowTests.base}", flush=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(OfficeFlowTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    leftovers = set(system_temp.glob("of-*")) - prior_scratch
    if leftovers:
        print(f"Native scratch directories remain: {leftovers}", file=sys.stderr)
    return 0 if result.wasSuccessful() and not leftovers else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())


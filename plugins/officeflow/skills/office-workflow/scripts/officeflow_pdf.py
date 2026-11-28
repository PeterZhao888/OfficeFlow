"""Read, transform and verify local PDF files on Windows."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import io
import json
import os
import re
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path

from officeflow_output import local_path, new_output


def reader(path):
    from pypdf import PdfReader

    pdf = PdfReader(path, strict=True)
    if pdf.is_encrypted:
        raise ValueError(f"Encrypted PDFs require an authorized decrypted copy: {path}")
    if not len(pdf.pages):
        raise ValueError(f"PDF has no pages: {path}")
    return pdf


def save(writer, destination, expected):
    with destination.open("wb") as stream:
        writer.write(stream)
    if len(reader(destination).pages) != expected:
        raise ValueError("Written PDF page count differs from the expected number.")


def merge(args):
    from pypdf import PdfWriter

    with new_output(args.output, suffix=".pdf") as temporary:
        writer = PdfWriter()
        count = 0
        for path in args.inputs:
            pdf = reader(path)
            count += len(pdf.pages)
            writer.append(pdf)
        save(writer, temporary, count)


def split(args):
    from pypdf import PdfWriter

    pdf = reader(args.input)
    with new_output(args.output_directory, directory=True) as temporary:
        for index, page in enumerate(pdf.pages, start=1):
            writer = PdfWriter()
            writer.add_page(page)
            save(writer, temporary / f"page-{index:03d}.pdf", 1)


def rotate(args):
    from pypdf import PdfWriter

    with new_output(args.output, suffix=".pdf") as temporary:
        writer = PdfWriter(clone_from=reader(args.input))
        pages = args.pages or range(1, len(writer.pages) + 1)
        for index in set(pages):
            if not 1 <= index <= len(writer.pages):
                raise ValueError(f"Page out of range: {index}")
            writer.pages[index - 1].rotate(args.degrees)
        save(writer, temporary, len(writer.pages))


def compress(args):
    from pypdf import PdfWriter

    original_bytes = args.input.stat().st_size
    with new_output(args.output, suffix=".pdf") as temporary:
        writer = PdfWriter(clone_from=reader(args.input))
        for page in writer.pages:
            page.compress_content_streams(level=9)
        writer.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
        save(writer, temporary, len(writer.pages))
        if temporary.stat().st_size >= original_bytes:
            shutil.copyfile(args.input, temporary)
        result_bytes = temporary.stat().st_size
    emit({"input_bytes": original_bytes, "output_bytes": result_bytes,
          "saved_bytes": original_bytes - result_bytes})


def watermark(args):
    from pypdf import PdfWriter, Transformation
    from pypdf import PdfReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas

    face = "Helvetica-Bold"
    if args.font:
        face = "OfficeFlowWatermark"
        font = TTFont(face, str(args.font))
        if any(ord(letter) not in font.face.charWidths for letter in args.text):
            raise ValueError("The supplied font lacks glyphs for the watermark.")
        pdfmetrics.registerFont(font)
    elif not args.text.isascii():
        raise ValueError("Pass --font with a local TrueType font for non-ASCII watermark text.")
    if not args.text.strip() or any(not char.isprintable() for char in args.text):
        raise ValueError("Watermark requires a printable single line.")
    with new_output(args.output, suffix=".pdf") as temporary:
        writer = PdfWriter(clone_from=reader(args.input))
        for page in writer.pages:
            page.transfer_rotation_to_content()
            box = page.cropbox
            width, height = float(box.width), float(box.height)
            stamp = io.BytesIO()
            canvas = Canvas(stamp, pagesize=(width, height))
            canvas.setFillColorRGB(0.15, 0.23, 0.30, alpha=args.opacity)
            canvas.translate(width / 2, height / 2)
            canvas.rotate(25)
            unit_width = pdfmetrics.stringWidth(args.text, face, 1)
            canvas.setFont(face, min(44, min(width, height) * 0.72 / unit_width))
            canvas.drawCentredString(0, 0, args.text)
            canvas.save()
            page.merge_transformed_page(PdfReader(stamp).pages[0], Transformation().translate(
                tx=float(box.left), ty=float(box.bottom)
            ))
        save(writer, temporary, len(writer.pages))


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def inspect(args):
    pdf = reader(args.input)
    pages = []
    for index, page in enumerate(pdf.pages, start=1):
        text = page.extract_text().strip()
        information = {
            "page": index, "width_pt": float(page.cropbox.width),
            "height_pt": float(page.cropbox.height), "rotation": page.rotation,
            "text_characters": len(text),
        }
        if args.text:
            information["text"] = text
        pages.append(information)
    emit({"page_count": len(pages), "pages": pages})


def extract(args):
    pdf = reader(args.input)
    text = "\n\f\n".join(page.extract_text().strip() for page in pdf.pages)
    with new_output(args.output, suffix=".txt") as temporary:
        temporary.write_text(text, encoding="utf-8")


@contextmanager
def pdfium_document(path):
    import pypdfium2

    with path.open("rb") as stream, pypdfium2.PdfDocument(stream) as document:
        if len(document) == 0:
            raise ValueError(f"PDF has no pages: {path}")
        yield document


def bound_pixels(width, height, dpi):
    if width <= 0 or height <= 0 or (width * dpi / 72) * (height * dpi / 72) > 50_000_000:
        raise ValueError("Page exceeds the render size limit. Try a lower DPI.")


def raster(document, index, dpi):
    page = document[index]
    try:
        bound_pixels(*page.get_size(), dpi)
        bitmap = page.render(scale=dpi / 72)
        try:
            return bitmap.to_pil().convert("RGB")
        finally:
            bitmap.close()
    finally:
        page.close()


def render(args):
    with new_output(args.output_directory, directory=True) as temporary, pdfium_document(args.input) as pdf:
        for index in range(len(pdf)):
            raster(pdf, index, args.dpi).save(temporary / f"page-{index + 1:03d}.png")


def compare_page(current, reference):
    from PIL import ImageChops

    if current.size != reference.size:
        return None
    difference = ImageChops.difference(current, reference)
    # Count a pixel once if any RGB channel differs by at least 32 levels.
    red, green, blue = difference.split()
    delta = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return sum(delta.histogram()[32:]) / (current.width * current.height)


def quality(args):
    from contextlib import ExitStack

    count = len(reader(args.input).pages)
    rows = []
    with ExitStack() as resources:
        pdf = resources.enter_context(pdfium_document(args.input))
        if len(pdf) != count:
            raise ValueError("The PDF parser and renderer disagree on the page count.")
        reference = resources.enter_context(pdfium_document(args.reference)) if args.reference else None
        expected = args.expect_pages is None or count == args.expect_pages
        reference_count = len(reference) if reference is not None else None
        comparable = reference_count == count
        passed = expected and (reference is None or comparable)
        for index in range(count):
            image = raster(pdf, index, args.dpi)
            flat = all(low == high for low, high in image.getextrema())
            row = {"page": index + 1, "pixels": list(image.size), "uniform": flat}
            if comparable:
                changed = compare_page(image, raster(reference, index, args.dpi))
                row["changed_pixel_fraction"] = changed
                passed &= changed is not None and changed <= args.max_changed
            if args.require_content:
                passed &= not flat
            rows.append(row)
    emit({"passed": passed, "page_count": count, "expected_page_count": args.expect_pages,
          "reference_page_count": reference_count,
          "reference_comparable": comparable if args.reference else None,
          "dpi": args.dpi, "pages": rows})
    if not passed:
        raise ValueError("PDF did not meet the requested quality checks.")


def ocr(args):
    import pymupdf

    tessdata = args.tessdata or os.environ.get("TESSDATA_PREFIX")
    if not tessdata:
        raise ValueError("Pass --tessdata or set TESSDATA_PREFIX to the language model directory.")
    tessdata = Path(tessdata).resolve()
    for code in args.language.split("+"):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", code):
            raise ValueError(f"Invalid OCR language: {code!r}")
        if not (tessdata / f"{code}.traineddata").is_file():
            raise FileNotFoundError(f"Missing OCR language model: {tessdata / (code + '.traineddata')}")

    source_pdf = (pymupdf.open(stream=args.input.read_bytes(), filetype="pdf")
                  if str(args.input).startswith("\\\\?\\") else pymupdf.open(args.input))
    with source_pdf as source, new_output(args.output, suffix=".pdf") as temporary:
        if not source.is_pdf or not len(source) or source.is_encrypted or source.is_repaired:
            raise ValueError("OCR requires a readable, unencrypted PDF with at least one page.")
        if any(page.get_text().strip() for page in source):
            raise ValueError("OCR expects an image-only scan. Split mixed PDFs and OCR only scanned pages.")
        with pymupdf.open() as result:
            for page in source:
                bound_pixels(page.rect.width, page.rect.height, args.dpi)
                image = page.get_pixmap(dpi=args.dpi, colorspace=pymupdf.csRGB, alpha=False)
                recognized = image.pdfocr_tobytes(language=args.language, tessdata=str(tessdata))
                with pymupdf.open("pdf", recognized) as searchable:
                    result.insert_pdf(searchable)
            if str(temporary).startswith("\\\\?\\"):
                temporary.write_bytes(result.tobytes())
            else:
                result.save(temporary)
        if len(reader(temporary).pages) != len(source):
            raise ValueError("OCR output has an unexpected page count.")


def dpi(value):
    number = int(value)
    if not 24 <= number <= 600:
        raise argparse.ArgumentTypeError("DPI must be between 24 and 600.")
    return number


def fraction(value):
    number = float(value)
    if not 0 <= number <= 1:
        raise argparse.ArgumentTypeError("Value must be between 0 and 1.")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    merge_parser = commands.add_parser("merge", help="Combine PDFs in the given order.")
    merge_parser.add_argument("output", type=local_path)
    merge_parser.add_argument("inputs", type=local_path, nargs="+")
    merge_parser.set_defaults(run=merge)

    def command(handler, help_text, output=None):
        subparser = commands.add_parser(handler.__name__, help=help_text)
        subparser.add_argument("input", type=local_path)
        if output:
            subparser.add_argument(output, type=local_path)
        subparser.set_defaults(run=handler)
        return subparser

    command(split, "Write one PDF per page into a new directory.", "output_directory")
    command(compress, "Reduce losslessly, or copy when compression saves no space.", "output")
    command(extract, "Extract existing text to a new UTF-8 text file.", "output")
    command(inspect, "Report page geometry and text counts.").add_argument("--text", action="store_true")
    command(render, "Render pages into a new directory of PNGs.", "output_directory").add_argument(
        "--dpi", type=dpi, default=144)

    rotation = command(rotate, "Rotate all or selected pages clockwise.", "output")
    rotation.add_argument("degrees", type=int, choices=(90, 180, 270))
    rotation.add_argument("--pages", type=int, nargs="+", help="One-based page numbers.")

    mark = command(watermark, "Overlay a text watermark on every page.", "output")
    mark.add_argument("--text", required=True)
    mark.add_argument("--opacity", type=fraction, default=0.28)
    mark.add_argument("--font", type=local_path, help="Optional local TrueType font for Unicode.")

    verify = command(quality, "Parse and render pages and optionally compare to a reference.")
    verify.add_argument("--dpi", type=dpi, default=144)
    verify.add_argument("--expect-pages", type=int)
    verify.add_argument("--require-content", action="store_true", help="Fail if any page is a uniform color.")
    verify.add_argument("--reference", type=local_path, help="Reference PDF with the same pagination.")
    verify.add_argument("--max-changed", type=fraction, default=0.0)

    recognize = command(ocr, "Make an image-only PDF searchable.", "output")
    recognize.add_argument("--language", default="eng")
    recognize.add_argument("--tessdata")
    recognize.add_argument("--dpi", type=dpi, default=300)

    args = parser.parse_args()
    try:
        if os.name != "nt":
            raise RuntimeError("OfficeFlow PDF scripts target Windows.")
        args.run(args)
    except ImportError as error:
        dependency = "requirements-ocr.txt" if args.command == "ocr" else "requirements.txt"
        parser.exit(1, f"{args.command}: Install {dependency} into the active Python environment ({error}).\n")
    except Exception as error:
        parser.exit(1, f"{args.command}: {error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()


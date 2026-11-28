# PDF commands

Set `$pdfScript` to the absolute path to `scripts/officeflow_pdf.py` relative to the installed skill. Use the Python environment selected for OfficeFlow. Quoted Unicode and space-containing paths are accepted. Each write takes a new path in an existing parent directory.

```powershell
python $pdfScript merge 'combined.pdf' 'cover.pdf' 'appendix.pdf'
python $pdfScript split 'combined.pdf' 'separate pages'
python $pdfScript rotate 'combined.pdf' 'rotated.pdf' 90 --pages 2
python $pdfScript compress 'combined.pdf' 'smaller.pdf'
python $pdfScript watermark 'combined.pdf' 'marked.pdf' --text 'DRAFT' --opacity 0.25
python $pdfScript extract 'combined.pdf' 'extracted.txt'
python $pdfScript inspect 'combined.pdf'
python $pdfScript render 'combined.pdf' 'preview images' --dpi 144
python $pdfScript quality 'smaller.pdf' --expect-pages 2 --require-content --reference 'combined.pdf'
python $pdfScript ocr 'paper scan.pdf' 'searchable.pdf' --language 'eng+chi_sim' --tessdata 'C:\path\to\tessdata'
```

Watermark text with non-ASCII characters needs a local TrueType font that covers those characters. Use `--font` with the exact font file. Compression does not downsample images. It reports the actual savings and creates a byte-identical copy if optimization fails to reduce size. Split produces one PDF per page. Rotation supports 90°, 180° and 270° clockwise.

OCR takes image-only PDFs and produces a raster page with a searchable text layer. It does not retain the original page objects, links or annotations. Use `chi_tra` with the matching model for Traditional Chinese. Inspect a sample of recognized text locally. The render and OCR commands limit raster size per page and accept 24–600 DPI.

Quality checks reopen and render every page. A uniform page can be valid. Use `--require-content` only when every page should contain a mark. Reference comparison uses the same renderer and DPI. It checks image dimensions and the fraction of pixels with a channel difference of at least 32 on an 8-bit scale. Set `--max-changed` explicitly when allowing a difference. Read `passed` and the per-page results. Check layout, glyphs and clipping visually for tasks where appearance matters.

Transforming a digitally signed PDF usually invalidates its signatures. For encrypted inputs use a decrypted copy that you are authorized to process. For tasks that only require a page count or layout check, use `inspect` without `--text` or use `quality`.


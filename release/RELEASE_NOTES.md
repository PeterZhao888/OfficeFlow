# OfficeFlow 1.0.0

OfficeFlow now includes its native Word, Excel and PowerPoint exporter and can be installed from a local ZIP without provisioning a separate skill. Batch exports preserve the source documents and require new output filenames.

The expanded PDF workflow adds rotation, lossless compression, watermarking, UTF-8 text extraction and rendering-based checks. Merge, one-page split, PDFium PNG rendering, and English and Chinese OCR are available through the same skill.

After installation, run the initializer to detect usable dependencies. Review and confirm its plan if it needs to download OfficeCLI, install Python or Python libraries, or add OCR models. Desktop Office and its license remain separate prerequisites for native export.

Use the user ZIP for local installation. The submission ZIP is prepared for the OpenAI desktop-only Skills-only flow, with verified publisher and public policy/contact details still to be provided. See the [release checklist](RELEASE_CHECKLIST.md) for acceptance status and the [submission guide](SUBMISSION.md) for publisher actions.


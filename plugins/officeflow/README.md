# OfficeFlow

OfficeFlow is a Skills-only Codex plugin for Windows. Use OfficeCLI to edit and validate Office documents, export PDFs through desktop Microsoft Office, or process and review PDFs with local tools. You can combine, split, rotate, compress, watermark, extract, render and check PDFs, or make image-only scans searchable in English and Chinese.

[简体中文](README.zh-CN.md) · [Install and uninstall](INSTALL.md) · [FAQ](FAQ.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md)

After installing OfficeFlow, run its bundled initializer once. It lists existing and missing dependencies, then offers to install the missing items from their official distribution sources.

## Example requests

- Use OfficeFlow to export my Word, Excel and PowerPoint files as separate PDFs and check for clipped text.
- Use OfficeFlow to merge the cover and appendix in that order, then check the page count.
- Use OfficeFlow to make my English and Simplified Chinese scan searchable and save a new PDF.

## Dependencies by task

| Task | What to install locally |
| --- | --- |
| Edit, inspect or validate DOCX, XLSX, PPTX | OfficeCLI |
| Native PDF export | Python, pypdf, Windows Script Host, and the corresponding activated desktop Word, Excel or PowerPoint app |
| PDF operations | Python and the PDF requirements |
| OCR | PDF requirements, optional PyMuPDF, and Tesseract language data |

Run `officeflow_environment.py` with the Python interpreter selected for OfficeFlow. COM registration is a detection result. An export in the current signed-in desktop session verifies whether activation and PDF conversion work.

## File handling

Scripts publish new outputs in existing destination directories. For an Office edit, ask for a new filename or explicitly authorize an in-place edit. A batch processes the listed inputs in order and keeps completed outputs if a later file fails. For layout-sensitive tasks, render the result and review the pages in addition to checking counts and text.

OfficeFlow needs the Windows local executor. File operations run in local applications and libraries. Codex conversations, selected file excerpts, and tool output can be processed by OpenAI under your account or workspace settings. See the [privacy policy](PRIVACY.md).

Read the [Office workflow](skills/office-workflow/SKILL.md), [native export reference](skills/office-workflow/references/native-export.md), and [PDF commands](skills/office-workflow/references/windows-pdf.md) for direct use.

OfficeFlow is distributed under Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for the license and dependency inventory.


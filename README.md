<img src="docs/assets/officeflow-icon.png" alt="OfficeFlow project icon" width="88" height="88">

*OfficeFlow project icon*

# OfficeFlow

**Office and PDF workflows for Codex on Windows.**

Edit Word, Excel, and PowerPoint documents, convert them to PDF through desktop Microsoft Office, and check the results from a local Codex session.

[简体中文](README.zh-CN.md) · [Download v1.0.0](https://github.com/PeterZhao888/OfficeFlow/releases/tag/v1.0.0) · [Installation guide](plugins/officeflow/INSTALL.md) · [Project site](https://peterzhao888.github.io/OfficeFlow/) · [Support](https://github.com/PeterZhao888/OfficeFlow/issues)

## What you can do

| Workflow | Capabilities |
| --- | --- |
| Office editing | Use OfficeCLI to create, edit, inspect, and validate DOCX, XLSX, and PPTX files. |
| Native PDF export | Use your activated desktop Office apps to export one file or a batch. The exporter opens sources read-only and writes each PDF to a new destination. |
| PDF processing and review | Merge, split, rotate, compress losslessly, add watermarks, extract UTF-8 text, render PNGs, and verify page count and visual content. |
| Searchable scans | Add a searchable text layer with the optional OCR dependencies. English and Simplified Chinese were verified in local acceptance. |

[![Overview of OfficeFlow PDF export, batch processing, PDF tools, OCR, and quality checks](docs/assets/officeflow-preview.png)](docs/assets/officeflow-preview.png)

*OfficeFlow workflow overview*

## Demo

In a local Windows Codex session, OfficeFlow converted **three Office files into three PDFs totaling seven pages**. Each source file had the same **SHA-256 hash and modification time** before and after export.

### Call the Office Workflow skill in Codex

Select **Office Workflow** from the Codex skill picker.

[![Office Workflow highlighted in the Codex skill picker](docs/assets/demo-skill.png)](docs/assets/demo-skill.png)

### Batch-export Office files to PDF

Ask OfficeFlow to export the Word, Excel, and PowerPoint files in a folder through desktop Microsoft Office and check the resulting PDFs.

[![Codex prompt invoking Office Workflow for native batch PDF export and verification](docs/assets/demo-output.png)](docs/assets/demo-output.png)

### Compare native export fidelity

In the demo, the exported page preserves the headings, paragraph layout, and table formatting shown in Word.

[![Word report on the left and PDF on the right for a side-by-side layout comparison](docs/assets/officeflow-word-vs-pdf.png)](docs/assets/officeflow-word-vs-pdf.png)

*Illustrated comparison of the Word original and its native PDF export*

### Review automated quality checks

OfficeFlow rendered and reviewed all seven pages across `Budget.pdf` (1), `Presentation.pdf` (4), and `Report.pdf` (2). The review flagged chart gridlines crossing labels in the Excel and PowerPoint exports and an Excel PDF page size that differed from the workbook's landscape Letter setting.

[![Codex results with PDF page counts, layout findings, and matching source hashes and modification times](docs/assets/demo-result.png)](docs/assets/demo-result.png)

## Install on Windows

Use a local Windows Codex session. Native export requires the activated desktop Office app for the format you are exporting. The initializer checks OfficeCLI, Python, PDF libraries, and optional OCR dependencies.

1. Download `OfficeFlow-1.0.0.zip` and `SHA256SUMS.txt` from [GitHub Releases](https://github.com/PeterZhao888/OfficeFlow/releases/tag/v1.0.0). Compare this result with the ZIP's entry in the checksum file before extracting.

   ```powershell
   Get-FileHash -Algorithm SHA256 .\OfficeFlow-1.0.0.zip
   ```

2. Extract the ZIP to a permanent directory. From the extracted root, or from this repository's root if you cloned the source, run the following in a Codex CLI version that supports local plugin commands.

   ```powershell
   codex plugin marketplace add .
   codex plugin add officeflow@officeflow-windows
   powershell.exe -NoProfile -File '.\plugins\officeflow\skills\office-workflow\scripts\Initialize-OfficeFlow.ps1'
   ```

3. Review any proposed dependency downloads before confirming setup. Add `-CheckOnly` to the initializer command for a dependency report. Then start a new local Windows thread and select **Office Workflow** from **OfficeFlow for Windows**.

See the [installation guide](plugins/officeflow/INSTALL.md) for desktop installation, manual dependency setup, and uninstall commands.

## Try in Codex

> Use OfficeFlow to export these Word, Excel, and PowerPoint files as separate PDFs. Render each PDF and check for clipped text.

> Use OfficeFlow to merge `Cover.pdf`, `Report.pdf`, and `Appendix.pdf` in that order. Check the page count and save the result as `Combined.pdf`.

> Use OfficeFlow to make this English and Simplified Chinese scan searchable. Save a new PDF and verify the recognized text on both pages.

OfficeFlow scripts process file contents on your machine. Codex may process information shared in a session under your account or workspace settings. See the [privacy policy](plugins/officeflow/PRIVACY.md).

## Source and tests

The [plugin source](plugins/officeflow/) includes the skill, command references, manifests, and test generators. The [marketplace manifest](.agents/plugins/marketplace.json) registers the repository as a local plugin source. See the [test commands](plugins/officeflow/tests/README.md) and [1.0.0 acceptance record](release/RELEASE_CHECKLIST.md).

For the discovery test, place the release ZIP in `dist/` or pass its path with `--archive`. To build both ZIPs and the checksum file locally, run `python .\release\build_release.py` from the repository root.

OfficeFlow source is distributed under [Apache-2.0](LICENSE). See [NOTICE](NOTICE) for separately installed software and license terms.

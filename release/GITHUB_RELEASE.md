# OfficeFlow 1.0.0 — First Public Release

OfficeFlow brings Office and PDF workflows to Codex on Windows. Use the **Office Workflow** skill to edit Office documents, export native PDFs, and check the results in a local Windows session.

## Highlights

- Edit and validate Word, Excel, and PowerPoint files through OfficeCLI.
- Export individual files or batches through your activated desktop Office apps. Native export opens source documents read-only and writes PDFs to new destinations.
- Merge, split, rotate, compress losslessly, watermark, extract text, and render PDFs to PNG. Check page counts and compare rendered pages.
- Add searchable text to scanned PDFs. English and Simplified Chinese OCR were verified in local acceptance.
- Detect local dependencies and review the initializer's setup plan before approving downloads.

## Install

Download **OfficeFlow-1.0.0.zip** and **SHA256SUMS.txt**, then compare the ZIP's SHA-256 with its entry in the checksum file. Extract the ZIP to a permanent directory and follow the [Windows installation guide](https://github.com/PeterZhao888/OfficeFlow/blob/v1.0.0/plugins/officeflow/INSTALL.md).

OfficeFlow requires a local Windows Codex session. Native export requires the corresponding activated desktop Office app. OCR uses optional dependencies and language data.

See the [project documentation](https://peterzhao888.github.io/OfficeFlow/), [acceptance record](https://github.com/PeterZhao888/OfficeFlow/blob/v1.0.0/release/RELEASE_CHECKLIST.md), and [Apache-2.0 license](https://github.com/PeterZhao888/OfficeFlow/blob/v1.0.0/LICENSE).

# OfficeFlow reviewer test material

Use a local Windows Codex session. Extract the user ZIP, register its marketplace, and install OfficeFlow in a fresh profile. Run the initializer with `-CheckOnly` and approve setup if dependencies are missing. Native export needs the corresponding activated Office desktop apps. For the automated tests, use an existing TrueType font with Simplified Chinese coverage.

The user ZIP's `plugins/officeflow/tests` directory includes fixture generators and the runner. It creates Office and PDF inputs from synthetic text and makes a two-page English and Simplified Chinese scan. No access credentials or real documents are needed.

| Test request | Expected checks |
| --- | --- |
| "Add sample content to new Word, Excel and PowerPoint documents and export all three as PDFs." | Edit and validate via OfficeCLI. Native export creates one readable and visibly non-uniform page per sample. Original SHA-256 values match. |
| "Merge these PDFs in order, split them into one-page PDFs, rotate page two, and add a REVIEW watermark." | Expected order and counts, selected page rotation, extractable watermark, valid PNG renders. |
| "Compress this repeated-content PDF and compare it to the original." | Positive fixture savings, unchanged extracted text, no changed pixels with the reference-render check. |
| "Make these English and Simplified Chinese scan pages searchable." | Run the relevant language on each page, merge the outputs, and verify both text markers, count, geometry, and raster comparison. |
| "Try corrupt inputs, a preexisting output and a deliberately tiny conversion timeout." | Clear failures, existing SHA-256 values unchanged, no partial outputs or scratch directories in the test sandbox. |
| "Initialize with missing features, then repeat the initialization." | Check-only and decline preserve state. Approved downloads verify integrity. A second run reuses installed dependencies. |

These are supplemental Skills-only test materials. The online metadata and skills scans are performed by the submission portal.


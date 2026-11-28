# OfficeFlow 1.0.0 release checklist

Local acceptance completed on 2026-11-28 on one Windows x64 host (build 26200), with Codex CLI 0.172.0, Python 3.14.2, OfficeCLI 1.0.161, and Office build 16.0.17932.21140. The six workflow tests ran against the final user ZIP as installed in the isolated Codex cache.

## Verified locally

- [x] The user ZIP installed, resolved the bundled skill and ran PDF inspection through Codex app-server in a fresh `CODEX_HOME`. A host-discovered OfficeCLI skill was disabled within that test profile. The final run passed discovery with the personal workflow skills unavailable, then uninstalled the plugin and marketplace.
- [x] OfficeCLI created, edited and validated DOCX, XLSX and PPTX. Native batch export produced three readable single-page PDFs. Renders were visually inspected, every source SHA-256 matched, and no new Office or Script Host processes remained after normal completion.
- [x] The native batch used a 374-character Word input path containing Chinese characters and spaces. Windows long-path policy was disabled on the test host. The long basename was preserved in the PDF output.
- [x] PDF merge order, one-page splitting, selected rotation, watermark text, UTF-8 extraction, PNG rendering and quality checks passed. The lossless compression test reduced 4,456 bytes to 1,813 bytes, with matching extracted text and zero changed pixels at the test threshold.
- [x] OCR recognized the expected English and Simplified Chinese strings on separate synthetic scan pages using their respective language models. Page count and raster dimensions matched. The changed-pixel fractions were 0.05625% and 0.06354%, both below 1%.
- [x] Missing Python imports and OCR models, damaged Office and PDF inputs, existing targets, duplicate batch names, and the conversion watchdog were exercised. Existing files kept their SHA-256 values, and the test failures produced no partial output or new staging directories. The timeout test used a deliberately tiny worker budget.
- [x] The final ZIP initializer reused available dependencies. Check-only and declined setup created no state directory. After approval in a separate state directory, it installed missing OfficeCLI, pypdf and the English and Simplified Chinese models from their listed sources. The OfficeCLI and OCR model SHA-256 values matched. A second check proposed no changes.
- [x] Both requirement files installed successfully in a fresh Python virtual environment. Both ZIPs passed file inventory, CRC and SHA-256 verification. The portable manifest passed the official JSON Schema check and the skill passed the skill-creator validator. The original 0.1.0 ZIP retained its SHA-256.

## Pending or outside the local test

- [ ] Exercise WinGet Python installation on a Windows machine with no suitable Python runtime. The branch was not run on the test host, which already had Python.
- [ ] Test other machines and architectures, Traditional Chinese OCR, and the desktop app's visual installation flow. The recorded installation used Codex CLI and app-server.
- [ ] Verify the publishing identity, publish the privacy policy and support channel, and rebuild with the verified publisher's metadata.
- [ ] Upload the submission ZIP, complete the OpenAI metadata and skills scans, obtain approval, and publish.


# OfficeFlow 1.0.0 redistribution audit

## What is shipped

The 0.1.0 archive inventory was compared with the working-source tree. The 1.0.0 allowlist contains the OfficeFlow manifests, skill, local scripts, English and Chinese manuals, Apache-2.0 license and notice, and original vector icon. The user archive adds the local marketplace and test sources. The portable submission archive places the manifest at its root. Neither package includes executable binaries, DLLs, Python wheels, fonts, trained data, prior exports, private plugin state or test run outputs.

- The 0.1.0 export wrapper required two external files, `Export-OfficePdf.ps1` and `Export-WordPdf.vbs`. The available local copies matched the personal skill copies by SHA-256 and had no accompanying redistribution grant. 1.0.0 does not load or distribute them. The original replacement is implemented against published Microsoft Word, Excel and PowerPoint COM API signatures, cited in the plugin's native export reference.
- The 0.1.0 OfficeCLI guide came from v1.0.161 and carried OfficeCLI's Apache-2.0 license and NOTICE. The archived package also carries the Apache-2.0 licensing for the vendored Anthropic PDF guide and scripts. 1.0.0 replaces those references with OfficeFlow-authored operating instructions for its own workflow.
- Microsoft Windows and Office are locally installed and governed by Microsoft terms. The script host is a Windows component.

## OfficeCLI binary

The [OfficeCLI v1.0.161 release](https://github.com/iOfficeAI/OfficeCLI/releases/tag/v1.0.161) supplies x64 and ARM64 Windows executables. Apache-2.0 §4 permits distribution in object form if the distributor retains the license and applicable notices. The tagged project is a self-contained .NET 10 single-file build. Its third-party notices identify DocumentFormat.OpenXml 3.4.1, System.CommandLine 3.0.0-preview.2.26159.112, and the embedded .NET runtime as MIT-licensed. The upstream notices support redistribution of the official asset with license and attribution obligations. A distributor bundling an asset must retain the tagged LICENSE, NOTICE and THIRD-PARTY-NOTICES and account for any additional notices applicable to the runtime build. [Tagged LICENSE](https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/v1.0.161/LICENSE) · [Tagged NOTICE](https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/v1.0.161/NOTICE) · [Third-party notices](https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/v1.0.161/THIRD-PARTY-NOTICES.txt) · [Apache-2.0 terms](https://www.apache.org/licenses/LICENSE-2.0)

| Approach | Consequences |
| --- | --- |
| Bundle the official binary | Avoids the OfficeCLI download after extraction. Adds about 32 MiB per architecture and requires binary component auditing, notices, separate architecture selection and rebuilds for binary fixes. Platform scanning still applies. |
| Reuse or initialize on approval | Keeps both OfficeFlow ZIPs source-only. Reuses a local OfficeCLI when present. If it is missing, downloads the selected official v1.0.161 asset and verifies its SHA-256. Initial download requires network access. |

1.0.0 uses the second approach. The pinned x64 and ARM64 SHA-256 values were taken from the upstream GitHub Releases asset records. The pre-existing x64 binary's SHA-256 matched the x64 asset. Runtime dependency updates remain separately reviewable.

## Separately installed dependencies

| Layer | Dependency and license |
| --- | --- |
| Windows initialization | Windows PowerShell and WinGet under their respective Microsoft terms. WinGet installs Python for the current user only if needed. |
| Python | Python Software Foundation and bundled component terms. |
| PDF | pypdf BSD-3-Clause, pypdfium2 with BSD-3-Clause and Apache-2.0/PDFium component notices, Pillow 13.0.0 MIT-CMU, and ReportLab BSD with charset-normalizer MIT. |
| OCR | PyMuPDF/MuPDF AGPL-3.0 or commercial Artifex terms. Embedded Tesseract and separately acquired tessdata_fast models are Apache-2.0. PyMuPDF pip dependencies remain subject to their own distributions' notices and are not included in OfficeFlow archives. |
| Test fixtures | Synthetic text and document generators. Tests may use a local Chinese font. No font is redistributed. |

The clean Python environment also installed flatbuffers (Apache-2.0), networkx (BSD-3-Clause), NumPy (BSD-3-Clause and bundled permissive component terms), ONNX Runtime (MIT), packaging (Apache-2.0 or BSD-2-Clause), protobuf and psutil (BSD-3-Clause), and PyYAML and tabulate (MIT). These are PyMuPDF transitive packages. The installed PyMuPDF4LLM and PyMuPDF Layout metapackage metadata did not declare a license field. They remain external packages. Read their upstream distribution terms before any separate redistribution.


# Install OfficeFlow on Windows

## Add the local plugin

1. Verify `OfficeFlow-1.0.0.zip` against the distributed `SHA256SUMS.txt` using `Get-FileHash -Algorithm SHA256 .\OfficeFlow-1.0.0.zip`.
2. Extract the ZIP into a new, permanent directory. Keep `.agents/plugins/marketplace.json` and `plugins/officeflow/` at their original relative paths.
3. From the extraction root, add the local marketplace and install OfficeFlow. Use the CLI commands below when your Codex version exposes them. In the ChatGPT desktop app, refresh the Plugins Directory, choose **OfficeFlow for Windows**, and install **OfficeFlow**.
4. Start a new thread that runs locally on Windows. Select **Office Workflow** from the skill picker. If multiple versions are enabled, select the one from **OfficeFlow for Windows**.

```powershell
codex plugin marketplace add .
codex plugin list --marketplace officeflow-windows --available --json
codex plugin add officeflow@officeflow-windows
```

This setup targets the Windows local executor. Use the regular Codex permissions for the files and commands you authorize.

## Install the features you use

Run the bundled initializer from the extracted user ZIP. It detects existing OfficeCLI, Python, PDF libraries, the integrated OCR engine, the two language models, and Office COM registration. If dependencies are missing, review the plan and type `YES` to install them. The initializer uses WinGet for a missing Python runtime, the OfficeCLI project's GitHub release, PyPI wheels, and Tesseract's upstream language data. It verifies the downloaded OfficeCLI and language-model SHA-256 values.

```powershell
$scripts = '.\plugins\officeflow\skills\office-workflow\scripts'
powershell.exe -NoProfile -File "$scripts\Initialize-OfficeFlow.ps1"
```

Use `-CheckOnly` to see the plan without installing. In Codex, ask OfficeFlow to initialize and review the planned downloads before authorizing them. The initializer reuses compatible programs and libraries and stores added OfficeFlow dependencies under `%LOCALAPPDATA%\OfficeFlow\1`. When Python itself is missing, WinGet installs it per user and may need Microsoft App Installer present. OfficeFlow leaves existing programs, language models, and Office licensing to their owners. A missing Office app affects only native export for its format.

If local script policy blocks it, review the extracted script and apply your administrator's policy. Dependencies can also be installed manually using the steps below.

### Manual setup

- **OfficeCLI.** Download the Windows binary for your architecture from [OfficeCLI Releases](https://github.com/iOfficeAI/OfficeCLI/releases). Place the executable, named `officecli.exe`, in a directory on your PATH and verify `officecli --version`. This avoids running the upstream installer that can also install skills into other environments. Version 1.0.161 was used in local acceptance.
- **Microsoft Office.** Install and activate your licensed desktop copy of the relevant app. Start each app once to finish setup, then close it before exporting. Windows Script Host must be available and permitted by local policy. Native export uses built-in Windows COM without Office interop downloads.
- **Python.** Install [64-bit Python](https://www.python.org/downloads/windows/) and choose a version for which the pinned packages offer Windows wheels. Python 3.14 x64 was used for local acceptance. Create a virtual environment outside the plugin cache. For native export only, install the `pypdf` version listed in the requirements file. For PDF operations, install the full file.

```powershell
$scripts = '.\plugins\officeflow\skills\office-workflow\scripts'
python -m venv .\.officeflow-venv
$officePython = '.\.officeflow-venv\Scripts\python.exe'
& $officePython -m pip install -r "$scripts\requirements.txt"
& $officePython "$scripts\officeflow_environment.py"
```

When using the skill, tell Codex which interpreter to use or start it from a shell with that environment activated. It need not run the activation script when you provide the executable path.

### OCR setup

Install the optional PyMuPDF requirements in the same environment. Review its AGPL-3.0 or commercial license. Place `eng.traineddata` and `chi_sim.traineddata` from [tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast) in one user-controlled directory. The embedded OCR engine uses these models. For Traditional Chinese, add `chi_tra.traineddata` and use `eng+chi_tra`. The workflow was tested with English and Simplified Chinese.

```powershell
& $officePython -m pip install -r "$scripts\requirements-ocr.txt"
$tessdata = (Resolve-Path '.\tessdata').Path
& $officePython "$scripts\officeflow_environment.py" --tessdata $tessdata --language 'eng+chi_sim'
```

Pass that absolute path with `--tessdata`, or set `TESSDATA_PREFIX` in the shell where you start Codex. Restart Codex when changing inherited PATH or environment variables. Package installation and optional model downloads contact their respective distribution services.

## Uninstall

Remove **OfficeFlow** from the **OfficeFlow for Windows** source in the desktop app, or use:

```powershell
codex plugin remove officeflow@officeflow-windows
codex plugin marketplace remove officeflow-windows
```

Delete the unpacked directory and any virtual environment or language data created specifically for this installation if you no longer need them. Remove any OfficeFlow-specific environment settings you added. Your output files and separate 0.1.0 plugin installation remain available.

You can remove the initializer's private state under `%LOCALAPPDATA%\OfficeFlow\1` after closing OfficeFlow. A Python runtime installed with WinGet is a separate user application. Keep it if anything else uses it.


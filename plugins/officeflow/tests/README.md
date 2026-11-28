# Local acceptance tests

Install the dependencies listed in the plugin [installation guide](../INSTALL.md). The tests generate synthetic inputs and keep outputs in a dedicated directory. Close the desktop Office apps before testing native export. The tests print the output location for inspection.

From the source workspace, run the discovery test using a Codex CLI executable and the final user ZIP. Adding the model path also runs the workflow tests from the installed plugin cache.

```powershell
python .\plugins\officeflow\tests\test_codex_discovery.py --archive .\dist\OfficeFlow-1.0.0.zip --codex $codexExe --tessdata $tessdata --work-dir .\.officeflow-test
```

For workflow-only testing use `test_workflows.py --plugin-root <installed-plugin-directory> --tessdata <data-directory>`. Use `--chinese-font` if your Windows installation supplies a different local font with Simplified Chinese glyphs. The `--skip-native` mode skips COM checks and does not imply native export passed.


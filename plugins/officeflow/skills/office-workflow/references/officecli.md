# Edit and validate Office files with OfficeCLI

Use the installed OfficeCLI binary for DOCX, XLSX and PPTX. To keep updates and resident sessions out of individual calls, set these variables in the shell running OfficeCLI.

```powershell
$env:OFFICECLI_SKIP_UPDATE = '1'
$env:OFFICECLI_NO_AUTO_RESIDENT = '1'
officecli --version
officecli view '.\Report copy.docx' outline
officecli validate '.\Report copy.docx'
```

Use `view`, `get` and `query` to find targets. Use `officecli help <docx|xlsx|pptx> <verb> <element>` for the mutation syntax supported by the installed version. For edits to an existing document, copy it to a new filename with no-overwrite semantics before using `add`, `set`, `remove`, or `batch`. Obtain explicit confirmation before editing a source in place. Read back the edited elements and validate the result. If a pre-existing resident session holds the file, ask the user to save or close it before another program opens it.

[OfficeCLI documentation and releases](https://github.com/iOfficeAI/OfficeCLI/tree/v1.0.161)


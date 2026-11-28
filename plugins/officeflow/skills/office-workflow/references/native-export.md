# Native Office export

Use the Python supervisor from an interactive Windows session with the required Office app installed, activated, and closed. Confirm the destination before running a batch. Include only the files authorized for the task.

```powershell
python $officeScript 'Work files\Quarterly report.xlsx' --output 'Output files\Quarterly report.pdf'
python $officeScript 'Brief.docx' 'Budget.xlsx' 'Deck.pptx' --output-dir '.\PDF output' --timeout 120
```

The output folder must exist. A single input defaults to a sibling PDF. A batch checks all source packages and output names first, processes in argument order, and stops at the first error. Completed outputs remain available. It refuses a destination that already exists and closes its documents without saving. For long source paths OfficeFlow stages a short-path copy and preserves its Windows zone marker. Office-specific link resolution, add-ins and fonts can affect exports. Review the output against the source.

On timeout OfficeFlow terminates its worker and discards staged output. Windows may keep an Office process that is waiting on a prompt. Check the desktop and close that prompt or app safely before retrying. OfficeFlow closes its document, restores automation settings, and calls the application's normal Quit method when the app has no other documents. It never force-kills Office applications.

Word exports document content in print quality. Excel uses the workbook's saved print areas and page setup. PowerPoint exports slides using the native PDF format. Apply different print settings or slide ranges to a separate editable copy first.

## Implementation references

The OfficeFlow COM worker was written from these public API signatures and enumeration values.

- [Word Documents.Open](https://learn.microsoft.com/en-us/office/vba/api/word.documents.open) and [Document.ExportAsFixedFormat](https://learn.microsoft.com/en-us/office/vba/api/word.document.exportasfixedformat)
- [Excel Workbooks.Open](https://learn.microsoft.com/en-us/office/vba/api/excel.workbooks.open) and [Workbook.ExportAsFixedFormat](https://learn.microsoft.com/en-us/office/vba/api/excel.workbook.exportasfixedformat)
- [PowerPoint Presentations.Open](https://learn.microsoft.com/en-us/office/vba/api/powerpoint.presentations.open) and [Presentation.SaveAs](https://learn.microsoft.com/en-us/office/vba/api/powerpoint.presentation.saveas)
- [PowerPoint PpSaveAsFileType](https://learn.microsoft.com/en-us/office/vba/api/powerpoint.ppsaveasfiletype) and [Office MsoAutomationSecurity](https://learn.microsoft.com/en-us/office/vba/api/office.msoautomationsecurity)


/* SPDX-License-Identifier: Apache-2.0
 * OfficeFlow native export worker. Run through officeflow_office.py.
 * API signatures and constants are documented in references/native-export.md.
 */
var SOURCE = WScript.Arguments.Item(0);
var TARGET = WScript.Arguments.Item(1);
var KIND = WScript.Arguments.Item(2);
var applications = {docx: "Word", xlsx: "Excel", pptx: "PowerPoint"};
var app, item, ownSession = false, failure = null;
var stage = "activation";
var security, alerts, updateLinks;

function cleanup(action) {
    try {
        action();
    } catch (error) {
        if (!failure) {
            failure = "COM cleanup: " + error.message;
        }
    }
}

try {
    app = new ActiveXObject(applications[KIND] + ".Application");
    stage = "checking Office session";
    var openItems = KIND === "docx" ? app.Documents.Count :
                    KIND === "xlsx" ? app.Workbooks.Count : app.Presentations.Count;
    if (openItems !== 0 || app.ProtectedViewWindows.Count !== 0) {
        throw new Error("Save and close open documents in " + applications[KIND] + " before export.");
    }
    ownSession = true;
    stage = "configuring read-only automation";
    security = app.AutomationSecurity;
    app.AutomationSecurity = 3; // msoAutomationSecurityForceDisable
    alerts = app.DisplayAlerts;
    // wdAlertsNone, false, ppAlertsNone respectively.
    app.DisplayAlerts = KIND === "docx" ? 0 : KIND === "xlsx" ? false : 1;
    stage = "opening input";
    if (KIND === "docx") {
        updateLinks = app.Options.UpdateLinksAtOpen;
        app.Options.UpdateLinksAtOpen = false;
        item = app.Documents.Open(SOURCE, false, true, false);
    } else if (KIND === "xlsx") {
        item = app.Workbooks.Open(SOURCE, 0, true);
    } else {
        item = app.Presentations.Open(SOURCE, -1, 0, 0);
    }
    if (!item) {
        throw new Error("Office did not open the document. Check Protected View and Office dialogs.");
    }
    stage = "writing PDF";
    if (KIND === "docx") {
        item.ExportAsFixedFormat(TARGET, 17, false, 0);
    } else if (KIND === "xlsx") {
        item.ExportAsFixedFormat(0, TARGET, 0, true, false);
    } else {
        item.SaveAs(TARGET, 32);
    }
} catch (error) {
    failure = stage + ": " + (error.message || error.description) +
        " (0x" + (error.number >>> 0).toString(16) + ")";
} finally {
    if (item) {
        cleanup(function () {
            if (KIND === "pptx") {
                item.Saved = -1;
                item.Close();
            } else {
                item.Close(0);
            }
        });
        item = null;
    }
    if (ownSession) {
        if (typeof updateLinks !== "undefined") {
            cleanup(function () { app.Options.UpdateLinksAtOpen = updateLinks; });
        }
        if (typeof security !== "undefined") {
            cleanup(function () { app.AutomationSecurity = security; });
        }
        if (typeof alerts !== "undefined") {
            cleanup(function () { app.DisplayAlerts = alerts; });
        }
        cleanup(function () {
            // Recheck in case the user opened another document during export.
            var count = KIND === "docx" ? app.Documents.Count :
                        KIND === "xlsx" ? app.Workbooks.Count : app.Presentations.Count;
            if (count === 0 && app.ProtectedViewWindows.Count === 0) {
                if (KIND === "docx") {
                    app.Quit(0);
                } else {
                    app.Quit();
                }
            }
        });
    }
    app = null;
    CollectGarbage();
}
if (failure) {
    WScript.StdErr.WriteLine(failure);
    WScript.Quit(1);
}


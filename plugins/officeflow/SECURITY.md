# OfficeFlow security

Use OfficeFlow on a signed-in Windows desktop with updated software and a user account that has access to the specific inputs and destinations. Review files from untrusted sources in accordance with your organization's practices before processing them.

- Native Office export opens supported Office files read-only, disables automation macros, and suppresses Word's link refresh and Excel's workbook link updates. Follow your Office security policy for protected, rights-managed and external content. Windows zone information is preserved on staged long-path inputs.
- The worker closes its document without saving and requests normal Office shutdown when no other documents are open. A timeout stops the worker. Office can still require manual closure if a dialog blocks COM cleanup.
- Outputs are staged and published with a Windows rename that refuses existing destinations. Temporary files are cleaned on normal completion and handled failures, subject to OS file locks.
- OfficeCLI editing should use a separate working copy. Read and validate changes before any confirmed replacement.
- Verify release SHA-256 values before installation. Check dependency publishers, keep dependencies updated and rebuild the release if substitutions are required.

Report a suspected security issue through the publisher's support channel when available. Provide OfficeFlow, Windows and dependency versions, the affected operation, and a minimal synthetic reproduction. Remove paths, personal data, tokens and sensitive contents from logs before sharing.


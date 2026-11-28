# OfficeFlow privacy policy

This policy describes OfficeFlow 1.0.0.

## Local file processing

OfficeFlow's scripts read the files and paths you specify. They process document and PDF contents, including page images and OCR text, to perform the operations you request. The scripts have no OfficeFlow service, telemetry endpoint, account, or analytics. The OfficeFlow publisher receives no data through these scripts.

Outputs stay where you choose until you delete them. Staged files normally last only for the job and are removed when it exits. A crash, lock or interrupted run may leave a directory with an `.officeflow-` or `of-` prefix. Remove the leftover staging folder after confirming that no related job is using it. The plugin does not create a separate persistent activity log.

You control the selected inputs, output locations, and whether to use extracted text. Keep protected health information, payment card data, government identifiers and authentication secrets outside the workflow.

## Codex and other software

The OpenAI service may process your prompts, tool calls and results, file paths, excerpts, or attachments that you share in the Codex session. OpenAI's policies and your account or organization settings govern its handling and retention. Use your [ChatGPT and Codex Data Controls](https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt) and review the [OpenAI Privacy Policy](https://openai.com/policies/privacy-policy/).

When you approve dependency setup, WinGet, PyPI and GitHub may receive normal download request data such as IP addresses and package names. The initializer does not send document contents. Microsoft Office, OfficeCLI, Windows, and any sync service may have their own network behavior, privacy settings and retention. Files saved to a synced location can be sent to that service according to its settings. Choose local folders and share only the task data needed.

For questions about OfficeFlow's policy, use the publisher support channel listed with the plugin or supplied by your distributor. Avoid sending real source files when synthetic examples will reproduce the issue.


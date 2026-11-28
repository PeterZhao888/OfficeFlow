# Submit OfficeFlow to the OpenAI Plugin Directory

Use `OfficeFlow-1.0.0-submission.zip`. It contains root `plugin.json`, `skills/` and `assets/`. The user ZIP contains a local marketplace for direct installation. OfficeFlow is Skills-only and declares `extensions.com.openai.requires_local_executor: true` for Windows desktop execution.

## Publisher tasks before upload

1. Verify the publishing individual or organization in OpenAI Platform. Use the correct organization and project with the required Apps Management permissions.
2. Publish the privacy policy from `plugins/officeflow/PRIVACY.md` at a public HTTPS URL and provide a working support channel. Confirm the listing publisher name against the verified developer identity. The generated local candidate uses the OfficeFlow project name and omits unpublished URLs.
3. Rebuild from the source workspace using your actual metadata, then recheck the ZIP and checksums. The build script only creates local artifacts.

```powershell
python .\release\build_release.py --require-public-metadata --publisher-name $publisherName --privacy-url $publicPrivacyUrl --support-url $publicSupportUrl
```

Optional flags accept a public product website and terms URL. For any changes to the skill or packaging, repeat the smoke tests with the rebuilt ZIP.

## Upload and review

1. In the [OpenAI Platform plugin portal](https://platform.openai.com/plugins), choose **Upload new or existing plugin**, select the verified identity, and upload the submission ZIP. If prompted for a plugin type, choose **Skills only**.
2. Confirm that the listing shows **Desktop only**. Inspect the required metadata and skills scan, resolve the findings, and re-upload a corrected ZIP if necessary. If the portal rejects the desktop-execution flag, contact OpenAI with the submitting organization ID to verify access.
3. Verify the English listing, icon, support and privacy details. See [marketplace copy](MARKETPLACE_EN.md) and [test material](REVIEW_TESTS.md). This Skills-only package does not populate MCP review metadata or require MCP test credentials.
4. Submit the draft for review and publish only after approval.

[Package guide](https://developers.openai.com/plugins/build/plugins) · [Upload and review](https://developers.openai.com/plugins/deploy/submission) · [Desktop-only plugins](https://developers.openai.com/plugins/deploy/desktop-only) · [Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)


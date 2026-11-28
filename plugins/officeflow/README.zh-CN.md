# OfficeFlow

OfficeFlow 是用于 Windows 的 Codex 插件。它通过 OfficeCLI 编辑和验证 Word、Excel、PowerPoint 文件，通过已安装的桌面 Office 原生导出 PDF，也可以合并、拆分、旋转、无损压缩、加水印、提取文字、渲染和检查 PDF，并为纯图像扫描件添加中英文可搜索文字层。

[English](README.md) · [安装及卸载](INSTALL.md) · [常见问题](FAQ.md) · [隐私](PRIVACY.md) · [安全](SECURITY.md)

## 安装

1. 在 Windows 上将用户分发 ZIP 解压到一个固定的新目录，保留 `.agents/plugins/marketplace.json` 和 `plugins/officeflow/` 的相对位置。
2. 用 Codex 将该目录添加为本地插件目录，从 **OfficeFlow for Windows** 安装 **OfficeFlow**。支持对应 CLI 命令的版本可以从解压根目录运行下面的命令。
3. 运行一次初始化。它检查已有依赖并列出缺项。确认安装计划后输入 `YES`，初始化脚本从官方渠道获取缺失的 OfficeCLI、Python、PDF 库和 OCR 模型。相应的 Word、Excel 或 PowerPoint 桌面应用已安装、激活时，即可使用原生导出。具体步骤见[安装说明](INSTALL.md)。
4. 在本地 Windows 会话打开新对话并选用 **Office Workflow**。如同时启用了旧版，请在对应目录中选择 1.0.0。该安装不需要旧版导出脚本或个人 Skill。

```powershell
codex plugin marketplace add .
codex plugin add officeflow@officeflow-windows
powershell.exe -NoProfile -File '.\plugins\officeflow\skills\office-workflow\scripts\Initialize-OfficeFlow.ps1'
```

## 示例

- 用 OfficeFlow 把项目文件夹里的这三份 Word、Excel 和 PowerPoint 文档分别导出为 PDF，检查分页是否正确。
- 用 OfficeFlow 依次合并封面和报告，检查页数，并保存到新文件。
- 用 OfficeFlow 识别这份包含英文和简体中文的扫描件，另存为可搜索 PDF。

转换脚本默认把输出写入新路径。编辑现有文档时先复制，原位编辑需要明确确认。批量任务失败时保留已完成的输出。原生转换超时后脚本会关闭转换子进程。若 Office 本身正在等待对话框，请在桌面关闭对话框并安全退出后再试。

文件运算在 Windows 本机进行。对话、交给 Codex 的文件片段和工具输出可能由 OpenAI 服务按账户或工作区设置处理。详情见[隐私政策](PRIVACY.md)。

## 卸载

在 Codex 的 **OfficeFlow for Windows** 目录中卸载插件，也可以运行 `codex plugin remove officeflow@officeflow-windows`，然后运行 `codex plugin marketplace remove officeflow-windows`。按需删除解压目录及专用虚拟环境。0.1.0 的安装目录及共用依赖可以继续使用。

一键初始化的专用目录为 `%LOCALAPPDATA%\OfficeFlow\1`，可在关闭 OfficeFlow 后按需删除。若初始化通过 WinGet 安装了 Python，是否卸载该应用取决于其他项目是否仍在使用。

OfficeFlow 自有源码采用 Apache-2.0。参见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。


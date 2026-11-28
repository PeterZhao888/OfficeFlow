<img src="plugins/officeflow/assets/officeflow.svg" alt="OfficeFlow 项目图标" width="88" height="88">

# OfficeFlow

OfficeFlow 是面向 Windows 本地 Codex 会话的 Office 和 PDF 插件。它通过 OfficeCLI 创建、编辑和验证 Word、Excel、PowerPoint 文件，通过已安装并激活的桌面 Microsoft Office 原生导出 PDF，并提供 PDF 合并、拆分、旋转、无损压缩、水印、文字提取、渲染及质量检查。安装可选 OCR 依赖后，可为英文和简体中文扫描件添加可搜索文字层。

[English](README.md) · [下载 v1.0.0](https://github.com/PeterZhao888/OfficeFlow/releases/tag/v1.0.0) · [完整中文说明](plugins/officeflow/README.zh-CN.md) · [安装指南](plugins/officeflow/INSTALL.md)

## 安装

从 GitHub Release 下载 `OfficeFlow-1.0.0.zip` 和 `SHA256SUMS.txt`。核对 ZIP 对应的 SHA-256 后，解压到固定目录。在解压根目录或本仓库根目录下，使用支持本地插件命令的 Codex CLI 执行下列命令。

```powershell
codex plugin marketplace add .
codex plugin add officeflow@officeflow-windows
powershell.exe -NoProfile -File '.\plugins\officeflow\skills\office-workflow\scripts\Initialize-OfficeFlow.ps1'
```

初始化脚本会检查现有依赖。确认安装计划后输入 `YES`。如需只查看计划，可在初始化命令末尾加上 `-CheckOnly`。完成后启动新的 Windows 本地会话，在 **OfficeFlow for Windows** 中选择 **Office Workflow**。

## 使用示例

- 用 OfficeFlow 把这三份 Word、Excel 和 PowerPoint 文档分别导出为 PDF，并检查分页是否正确。
- 用 OfficeFlow 依次合并封面、正文和附录，检查总页数并另存为 PDF。
- 用 OfficeFlow 识别这份包含英文和简体中文的扫描件，另存为可搜索 PDF。

OfficeFlow 脚本在本机处理文档，Codex 可能按账户或工作区设置处理会话中共享的信息。参见[隐私政策](plugins/officeflow/PRIVACY.md)、[测试说明](plugins/officeflow/tests/README.md)和 [GitHub 支持](https://github.com/PeterZhao888/OfficeFlow/issues)。

OfficeFlow 自有源码采用 [Apache-2.0](LICENSE)。独立安装的第三方依赖及条款见 [NOTICE](NOTICE)。

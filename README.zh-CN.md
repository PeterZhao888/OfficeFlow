<img src="docs/assets/officeflow-icon.png" alt="OfficeFlow 项目图标" width="88" height="88">

*OfficeFlow 项目图标*

# OfficeFlow

OfficeFlow 是面向 Windows 本地 Codex 会话的 Office 和 PDF 插件。它通过 OfficeCLI 创建、编辑和验证 Word、Excel、PowerPoint 文件，通过已安装并激活的桌面 Microsoft Office 原生导出 PDF，并提供 PDF 合并、拆分、旋转、无损压缩、水印、文字提取、渲染及质量检查。安装可选 OCR 依赖后，可为英文和简体中文扫描件添加可搜索文字层。

[English](README.md) · [下载 v1.0.0](https://github.com/PeterZhao888/OfficeFlow/releases/tag/v1.0.0) · [完整中文说明](plugins/officeflow/README.zh-CN.md) · [安装指南](plugins/officeflow/INSTALL.md)

[![OfficeFlow 的 PDF 导出、批量处理、PDF 工具、OCR 和质量检查功能](docs/assets/officeflow-preview.png)](docs/assets/officeflow-preview.png)

*OfficeFlow 功能一览*

## Demo 演示

在 Windows 本地 Codex 会话中，OfficeFlow 成功将 **3 个 Office 文件转换为 3 份 PDF，共 7 页**。导出前后，三个源文件的 **SHA-256 校验值和修改时间**均一致。

### 在 Codex 中调用技能

在 Codex 的技能列表中选择 **Office Workflow**。

[![Codex 技能列表中选中的 Office Workflow](docs/assets/demo-skill.png)](docs/assets/demo-skill.png)

### 批量将 Office 文件转为 PDF

请 OfficeFlow 通过桌面 Microsoft Office 批量导出同一目录中的 Word、Excel 和 PowerPoint 文件，再检查生成的 PDF。

[![在 Codex 中调用 Office Workflow 执行原生批量导出和检查的指令](docs/assets/demo-output.png)](docs/assets/demo-output.png)

### 对照检查原生导出的排版

在演示中，导出的 PDF 页面保留了 Word 原稿的标题、段落布局和表格样式。

[![左侧为 Word 报告，右侧为 PDF，便于对照页面排版](docs/assets/officeflow-word-vs-pdf.png)](docs/assets/officeflow-word-vs-pdf.png)

*Word 原稿与原生导出 PDF 的排版对照示意*

### 查看自动化质量检查结果

OfficeFlow 渲染并检查了全部 7 页，其中 `Budget.pdf` 1 页、`Presentation.pdf` 4 页、`Report.pdf` 2 页。检查发现，Excel 和 PowerPoint 导出件中有图表网格线穿过数据标签，Excel 导出件的页面尺寸也与工作簿设置的横向 Letter 纸张尺寸不同。

[![Codex 验收结果，包含各 PDF 页数、排版问题以及源文件校验值和修改时间的比对结论](docs/assets/demo-result.png)](docs/assets/demo-result.png)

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

# Frequently asked questions

## Why does OfficeFlow say Office is registered but export fails?

The dependency report reads COM registration. It cannot test license activation or Windows session permissions. Open and activate the desktop Office app, dismiss first-run dialogs, then exit the app. Retry from an authorized interactive Windows desktop. If your local policy blocks Windows Script Host or COM, consult the environment administrator.

## Why does a batch stop at one file?

OfficeFlow checks the names and Office file containers before converting. A runtime failure stops further work and preserves outputs already completed. After fixing the failing input, select only the remaining files or choose a new output directory. Paths must be quoted and output parents must already exist.

## Is there a maximum path length?

The scripts accept Unicode and spaces. Long Office input paths are staged at a short temporary path to accommodate Office's filename limits. The caller, filesystem and Python installation must support the original path length. Keep the extracted marketplace and Windows temporary directory paths short. Source documents with relative linked assets may render differently when staged, so check the result.

## What if the destination already exists?

Choose a different filename or directory. OfficeFlow's conversion commands require new destinations, including when a process places a file at that path during conversion.

## Why does my PDF barely compress?

The compression command retains image quality and tries to compress content streams and deduplicate objects. Photos that already use JPEG or a compact image encoding may leave little room for lossless savings.

## Why does OCR fail on a PDF with selectable text?

The OCR command is intended for image-only pages. If the PDF already has text, use `extract`. If it mixes digital text and scanned pages, split it, OCR the scanned pages and merge the pages in order.

## Why is the text or layout wrong?

Check the source fonts, Office print setup and original page orientation. For OCR, verify the language models and scan sharpness. Examine thumbnails and sample recognized text. Re-run a scan at a different DPI when the source resolution warrants it.

## Can I install 1.0.0 alongside 0.1.0?

The user ZIP uses the `officeflow-windows` marketplace name, while the 0.1.0 ZIP uses `officeflow-local`. Select the intended version in Codex. A fresh Codex profile with only the 1.0.0 marketplace avoids ambiguous selection.

## Is the complete Codex workflow offline?

The processing commands run on your Windows machine. Codex conversations, model requests and tool results may be processed by OpenAI. See the [privacy policy](PRIVACY.md).


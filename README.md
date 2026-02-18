# 📖 Kindle to PDF — Automated Screenshot & PDF Generator for Mac

[日本語はこちら / Japanese](#-日本語)

Automatically capture Kindle for Mac page-by-page screenshots and combine them into a single PDF. Perfect for importing books into **NotebookLM**, personal archiving, or offline reading.

## ✨ Features

- 🖥️ Kindle window-only capture
- ⏭️ Auto page turning
- 📄 PDF generation using macOS native APIs
- ⏸️ Resume support
- ⚡ Zero dependencies — Python 3 + macOS built-in tools only

## 📋 Requirements

- macOS
- Kindle for Mac (desktop app)
- Python 3 (pre-installed on macOS)

## 🚀 Quick Start
```bash
git clone https://github.com/YOUR_USERNAME/kindle-to-pdf.git
cd kindle-to-pdf
python3 kindle_to_pdf.py --pages 100 --output my_book.pdf
```

## ⚙️ Options

| Option | Description | Default |
|--------|-------------|---------|
| `--pages` | Number of pages to capture (required) | — |
| `--output` | Output PDF filename | `kindle_output.pdf` |
| `--delay` | Wait time (seconds) between pages | `1.5` |
| `--start` | Starting page number (for resuming) | `1` |

## 🔐 Required macOS Permissions

1. **System Settings → Privacy & Security → Accessibility** → Add your Terminal app
2. **System Settings → Privacy & Security → Screen Recording** → Add your Terminal app

## 💡 Tips

- Test first with `--pages 3`
- Set Kindle background to white for better OCR accuracy
- Don't touch keyboard/mouse during capture
- For large books, split into chapters for NotebookLM upload limits

## 🗑️ Cleanup
```bash
rm -rf ~/kindle_screenshots
```

---

## 🇯🇵 日本語

Kindle for Mac のページを自動スクリーンショット撮影し、PDFに変換するツールです。**NotebookLM** への読み込みに便利です。

### 使い方
```bash
python3 kindle_to_pdf.py --pages 100 --output my_book.pdf
```

### 初回設定（必須）

1. **システム設定 → プライバシーとセキュリティ → アクセシビリティ** → ターミナルを追加
2. **システム設定 → プライバシーとセキュリティ → 画面収録** → ターミナルを追加

### 注意事項

個人利用を目的としたツールです。著作権法およびKindleの利用規約を遵守してご利用ください。

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

#!/usr/bin/env python3
"""
Kindle for Mac スクリーンショット自動化 & PDF変換スクリプト
"""

import subprocess
import time
import os
import sys
import argparse
import glob


def countdown(seconds=5):
    print("\n" + "=" * 50)
    print("⚠️  Kindleアプリを前面にしてください！")
    print("    対象の本を開き、撮影開始ページを表示してください")
    print("=" * 50)
    for i in range(seconds, 0, -1):
        print(f"  開始まで {i} 秒...")
        time.sleep(1)
    print("\n🚀 撮影開始！Kindleウィンドウに触れないでください\n")


def activate_kindle():
    script = '''
    tell application "System Events"
        set frontmost of (first process whose name contains "Kindle") to true
    end tell
    '''
    subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
    time.sleep(0.3)


def capture_kindle_window(filepath):
    script = '''
    tell application "System Events"
        tell (first process whose name contains "Kindle")
            set frontmost to true
            delay 0.2
            set w to first window
            set {x, y} to position of w
            set {width, height} to size of w
        end tell
    end tell
    return (x as text) & "," & (y as text) & "," & (width as text) & "," & (height as text)
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=5
        )
        coords = result.stdout.strip().split(",")
        if len(coords) == 4:
            x, y, w, h = [int(c.strip()) for c in coords]
            subprocess.run(
                ["screencapture", "-x", "-R", f"{x},{y},{w},{h}", filepath],
                capture_output=True, timeout=10
            )
            return True
    except Exception as e:
        print(f"  ⚠️ ウィンドウ座標取得失敗: {e}")
    subprocess.run(["screencapture", "-x", filepath], capture_output=True, timeout=10)
    return False


def next_page():
    script = '''
    tell application "System Events"
        tell (first process whose name contains "Kindle")
            set frontmost to true
            key code 124
        end tell
    end tell
    '''
    subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)


def images_to_pdf(image_dir, output_pdf):
    images = sorted(glob.glob(os.path.join(image_dir, "page_*.png")))
    if not images:
        print("❌ 画像ファイルが見つかりません")
        return False

    print(f"\n📄 {len(images)} ページをPDFに変換中...")

    pdf_parts = []
    for img_path in images:
        pdf_path = img_path.replace(".png", ".pdf")
        subprocess.run(
            ["sips", "-s", "format", "pdf", img_path, "--out", pdf_path],
            capture_output=True, timeout=30
        )
        if os.path.exists(pdf_path):
            pdf_parts.append(pdf_path)

    if not pdf_parts:
        print("❌ PDF変換に失敗しました")
        return False

    if len(pdf_parts) == 1:
        os.rename(pdf_parts[0], output_pdf)
    else:
        join_pdfs_macos_native(pdf_parts, output_pdf)

    for p in pdf_parts:
        if os.path.exists(p):
            os.remove(p)

    if os.path.exists(output_pdf):
        size_mb = os.path.getsize(output_pdf) / (1024 * 1024)
        print(f"✅ PDF作成完了: {output_pdf} ({size_mb:.1f} MB)")
        return True
    else:
        print("❌ PDF結合に失敗しました")
        return False


def join_pdfs_macos_native(pdf_paths, output_path):
    abs_paths = [os.path.abspath(p) for p in pdf_paths]
    abs_output = os.path.abspath(output_path)
    script = f'''
import Quartz
import CoreFoundation

def combine_pdfs(input_paths, output_path):
    pdf_out = Quartz.CGPDFContextCreateWithURL(
        CoreFoundation.CFURLCreateFromFileSystemRepresentation(
            None, output_path.encode(), len(output_path.encode()), False
        ), None, None
    )
    for path in input_paths:
        pdf_url = CoreFoundation.CFURLCreateFromFileSystemRepresentation(
            None, path.encode(), len(path.encode()), False
        )
        pdf_doc = Quartz.CGPDFDocumentCreateWithURL(pdf_url)
        if pdf_doc:
            for i in range(1, Quartz.CGPDFDocumentGetNumberOfPages(pdf_doc) + 1):
                page = Quartz.CGPDFDocumentGetPage(pdf_doc, i)
                if page:
                    rect = Quartz.CGPDFPageGetBoxRect(page, Quartz.kCGPDFMediaBox)
                    Quartz.CGContextBeginPage(pdf_out, rect)
                    Quartz.CGContextDrawPDFPage(pdf_out, page)
                    Quartz.CGContextEndPage(pdf_out)
    Quartz.CGPDFContextClose(pdf_out)

combine_pdfs({abs_paths}, "{abs_output}")
'''
    subprocess.run(["/usr/bin/python3", "-c", script], capture_output=True, timeout=120)


def check_kindle_running():
    script = '''
    tell application "System Events"
        return (name of every process) contains "Kindle"
    end tell
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True, timeout=5
    )
    return "true" in result.stdout.lower()


def main():
    parser = argparse.ArgumentParser(
        description="Kindle for Mac のスクリーンショット自動化 & PDF変換"
    )
    parser.add_argument("--pages", type=int, required=True, help="撮影するページ数")
    parser.add_argument("--output", type=str, default="kindle_output.pdf", help="出力PDFファイル名")
    parser.add_argument("--delay", type=float, default=1.5, help="ページ送り後の待機秒数")
    parser.add_argument("--start", type=int, default=1, help="開始ページ番号")

    args = parser.parse_args()

    work_dir = os.path.join(os.path.expanduser("~"), "kindle_screenshots")
    os.makedirs(work_dir, exist_ok=True)

    print("📖 Kindle → PDF 自動変換ツール")
    print(f"   ページ数: {args.pages}")
    print(f"   出力先:   {args.output}")
    print(f"   待機時間: {args.delay}秒/ページ")
    print(f"   作業DIR:  {work_dir}")

    if not check_kindle_running():
        print("\n❌ Kindleアプリが起動していません。")
        print("   Kindle for Mac を起動し、対象の本を開いてから再実行してください。")
        sys.exit(1)

    countdown(5)
    activate_kindle()
    time.sleep(0.5)

    captured = 0
    for i in range(args.start, args.start + args.pages):
        filepath = os.path.join(work_dir, f"page_{i:04d}.png")
        capture_kindle_window(filepath)
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            captured += 1
            size_kb = os.path.getsize(filepath) / 1024
            print(f"  📸 {captured}/{args.pages} - page_{i:04d}.png ({size_kb:.0f} KB)")
        else:
            print(f"  ⚠️  page_{i:04d}.png の撮影に失敗")
        next_page()
        time.sleep(args.delay)

    print(f"\n✅ {captured} ページのスクリーンショット完了")

    output_path = os.path.abspath(args.output)
    images_to_pdf(work_dir, output_path)

    print(f"\n💡 スクリーンショット画像は {work_dir} に残っています")
    print(f"   不要なら: rm -rf {work_dir}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把中文 HTML 中的非 ASCII 字符转换为 HTML 数字实体。

Swing 的 JEditorPane 通过 URL 加载 HTML 时无法可靠地推断字符集，
将中文写成 &#NNNN; 数字实体后文件变为纯 ASCII，任何解析器都能正确显示。

用法: python encode_html_entities.py <目录>
"""
import os
import sys


def encode_text(text):
    out = []
    changed = 0
    for ch in text:
        code = ord(ch)
        if code < 128:
            out.append(ch)
        elif code <= 0xFFFF:
            out.append("&#%d;" % code)
            changed += 1
        else:
            # 超出 BMP 的字符用代理对表示
            code -= 0x10000
            hi = 0xD800 + (code >> 10)
            lo = 0xDC00 + (code & 0x3FF)
            out.append("&#%d;&#%d;" % (hi, lo))
            changed += 1
    return "".join(out), changed


def main():
    if len(sys.argv) < 2:
        print("用法: python encode_html_entities.py <目录>")
        sys.exit(1)

    root = sys.argv[1]
    total_files = 0
    total_chars = 0
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if not fn.lower().endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            encoded, changed = encode_text(text)
            if changed == 0:
                continue
            with open(path, "w", encoding="ascii", newline="") as f:
                f.write(encoded)
            total_files += 1
            total_chars += changed
            print("  %-16s %5d 字符已转实体" % (fn, changed))

    print("共处理 %d 个文件，%d 个字符" % (total_files, total_chars))


if __name__ == "__main__":
    main()

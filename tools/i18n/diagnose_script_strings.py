#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""诊断：找出内置脚本文件中被翻译的 ZKM Script 语法字符串。

内置排除项脚本（DefaultExcludes / TrimExcludes 等）中的字符串是 ZKM Script
源码，翻译会破坏语法或注释，必须保持原文。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape  # noqa: E402
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"((?:[^"\\]|\\.)*)"\s*\)')
# ZKM Script 语法特征
SCRIPT = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|\bimplements\b|\bextends\b")

FILES = [
    "src/main/java/com/zelix/tools/trim/TrimExcludes.java",
    "src/main/java/com/zelix/tools/excludes/DefaultExcludes.java",
]


def main():
    table = load(PROPS)
    total = 0
    for rel in FILES:
        path = os.path.join(BASE, rel)
        with open(path, encoding="utf-8") as f:
            src = f.read()

        bad = []
        for m in WRAPPED.finditer(src):
            lit = m.group(1)
            rt = java_unescape(lit)
            if not SCRIPT.search(rt):
                continue
            zh = table.get(rt)
            if zh and zh != rt:
                line = src.count("\n", 0, m.start()) + 1
                bad.append((line, rt, zh))

        print("%-22s 被翻译的脚本字符串: %d" % (os.path.basename(rel), len(bad)))
        for line, en, zh in bad:
            print("  L%-5d EN: %r" % (line, en[:76]))
            print("         ZH: %r" % zh[:76])
        total += len(bad)

    print("\n合计 %d 处脚本字符串被翻译" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全项目扫描：找出被翻译的 ZKM Script 源码字符串。

脚本源码字符串是机器生成的 ZKM Script，翻译会破坏语法（关键字被替换）
或让生成的脚本含非 ASCII 注释。必须保持原文。

与 fix_script_strings.py 共用同一套判定规则，便于交叉验证。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape  # noqa: E402
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, "src", "main", "java")
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"((?:[^"\\]|\\.)*)"\s*\)')
SCRIPT_SRC = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|@[\w.]+\.\w+|\*\.\w")
MESSAGE_HINT = re.compile(r"statement|cannot|will be|ignored|Consider|Invalid|"
                          r"already linked|but it is|You must|specified|Check|Code=")


def is_script_source(rt):
    if not SCRIPT_SRC.search(rt):
        return False
    return not MESSAGE_HINT.search(rt)


def main():
    table = load(PROPS)
    hits = []
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()
            if "I18n" not in src:
                continue
            for m in WRAPPED.finditer(src):
                rt = java_unescape(m.group(1))
                if not is_script_source(rt):
                    continue
                zh = table.get(rt)
                if zh and zh != rt:
                    line = src.count("\n", 0, m.start()) + 1
                    hits.append((os.path.relpath(path, SRC).replace("\\", "/"),
                                 line, rt, zh))

    print("全项目被翻译的脚本源码字符串: %d" % len(hits))
    for rel, line, en, zh in hits:
        print("  %s:%d" % (rel, line))
        print("     EN: %r" % en[:76])
        print("     ZH: %r" % zh[:76])
    return 0


if __name__ == "__main__":
    sys.exit(main())

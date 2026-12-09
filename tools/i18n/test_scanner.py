#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 Java 词法扫描器：确认注释/字符字面量中的字符串不会被误判。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
SRC = os.path.join(BASE, "src", "main", "java")

TEST_CASES = [
    # (源码, 期望捕获的字符串内容列表)
    ('String a = "real"; // "in comment"', ["real"]),
    ('String b = "x"; /* "block" */ String c = "y";', ["x", "y"]),
    ('char ch = \'"\'; String d = "z";', ["z"]),
    ('String e = "with \\" quote";', ['with \\" quote']),
    ('String f = "tab\\there";', ['tab\\there']),
    ('/* multi\nline "comment" */ String g = "w";', ["w"]),
    ('String h = "";', [""]),
    ('String i = "a" + "b";', ["a", "b"]),
]


def main():
    ok = True
    for src, expected in TEST_CASES:
        got = [c for (_, _, c) in scan_literals(src)]
        status = "OK " if got == expected else "FAIL"
        if got != expected:
            ok = False
        print("%s %-52s -> %s" % (status, src.replace("\n", "\\n")[:52], got))
        if got != expected:
            print("     期望: %s" % expected)

    # 真实文件抽样：确认扫描数量合理
    sample = os.path.join(SRC, "com", "zelix", "ui", "GUI.java")
    with open(sample, encoding="utf-8") as f:
        text = f.read()
    lits = scan_literals(text)
    naive = re.findall(r'"((?:[^"\\]|\\.)*)"', text)
    print("\nGUI.java: 状态机 %d 个字面量 / 朴素正则 %d 个" % (len(lits), len(naive)))
    diff = set(naive) - set(c for _, _, c in lits)
    if diff:
        print("状态机正确跳过的(注释/字符中的): %s" % list(diff)[:5])

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

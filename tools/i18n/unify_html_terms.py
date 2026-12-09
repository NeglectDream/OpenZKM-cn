#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统一中文帮助文档中的术语，与 tooltip_zh_CN.properties 及 GUI 标签保持一致。

只做精确的短语替换，不改动 HTML 标签、锚点名（如 name="extends"）与
ZKM Script 语法子句（如 extends 子句 / implements 子句）。
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
ZH_DIR = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "zh")

# (正则, 替换)：字段名引用 → 汉化；参数术语 → 与 tooltip 一致
RULES = [
    # GUI 标签引用：保留锚点 name="extends"，只汉化可见文本
    (re.compile(r"\b[Ee]xtends(\s*)字段"), r"继承\1字段"),
    (re.compile(r"\b[Ii]mplements(\s*)字段"), r"实现\1字段"),
    (re.compile(r"\b[Tt]hrows(\s*)字段"), r"抛出\1字段"),
    # 注解标签统一为 tooltip 里的「注解标注」
    (re.compile(r"被注解为"), "注解标注"),
    # 参数术语统一为 tooltip 的「包含参数 / 排除参数」
    (re.compile(r"包含项参数"), "包含参数"),
    (re.compile(r"排除项参数"), "排除参数"),
]


def main():
    if not os.path.isdir(ZH_DIR):
        print("目录不存在: %s" % ZH_DIR, file=sys.stderr)
        sys.exit(1)

    total = 0
    for fn in sorted(os.listdir(ZH_DIR)):
        if not fn.endswith(".html"):
            continue
        path = os.path.join(ZH_DIR, fn)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        original = text
        changed = 0
        for pattern, repl in RULES:
            text, n = pattern.subn(repl, text)
            changed += n
        if text != original:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            total += changed
            print("  %-12s %3d 处" % (fn, changed))

    print("共统一 %d 处术语" % total)


if __name__ == "__main__":
    main()

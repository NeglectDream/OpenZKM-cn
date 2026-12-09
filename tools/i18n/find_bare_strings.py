#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找出与 I18n.t() 处于同一拼接语句中的裸字符串。

例如：
    I18n.t("looking for method '")
        + signature
        + "' in class '"          <- 裸字符串，运行时夹杂英文
        + ownerName
        + I18n.t("' which is referenced in class '")

按「包含 I18n.t( 的语句」为单位检查其中的裸字符串字面量。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, "src", "main", "java")

# 匹配 "字面量" + 表达式 的拼接（字面量在前，后面跟着 + 或行尾）
BARE_IN_CHAIN = re.compile(r'"((?:[^"\\]|\\.)*)"\s*(?:\n\s*)?\+(?!\s*")')
WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"(?:[^"\\]|\\.)*"\s*\)')


def statement_ranges(text):
    """返回包含 I18n.t( 的语句范围（从上一个 ; 或 { 到下一个 ; 或 }）。"""
    out = []
    for m in WRAPPED.finditer(text):
        start = max(text.rfind(";", 0, m.start()), text.rfind("{", 0, m.start()),
                    text.rfind("}", 0, m.start())) + 1
        end = text.find(";", m.end())
        if end == -1:
            end = min(len(text), m.end() + 400)
        out.append((start, end))
    return out


def main():
    found = {}
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            rel = os.path.relpath(path, SRC).replace("\\", "/")

            for start, end in statement_ranges(text):
                stmt = text[start:end]
                if "I18n" not in stmt:
                    continue
                # 该语句内的裸字符串（未被 I18n.t 包裹）
                wrapped_spans = [(m.start(), m.end()) for m in WRAPPED.finditer(stmt)]
                for s, e, content in scan_literals(stmt):
                    if any(ws <= s and e <= we for ws, we in wrapped_spans):
                        continue
                    if not content or not re.search(r"[A-Za-z]", content):
                        continue
                    # 只关注片段特征：首尾带引号，或以连接词/介词结尾
                    if not (content.startswith(("'", '"')) or content.endswith(("'", '"'))
                            or re.search(r"[A-Za-z]\s$", content)):
                        continue
                    line = text.count("\n", 0, start + s) + 1
                    found.setdefault(content, []).append("%s:%d" % (rel, line))

    print("拼接语句中的裸字符串片段: %d 个唯一值\n" % len(found))
    for k in sorted(found)[:50]:
        print("  %-40s %s" % (repr(k)[:40], found[k][0]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

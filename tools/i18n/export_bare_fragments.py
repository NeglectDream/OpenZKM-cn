#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出拼接语句中遗漏的裸字符串片段，并过滤掉功能性内容。

输出待翻译清单，供后续补充翻译与包装使用。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals  # noqa: E402
from find_bare_strings import WRAPPED  # noqa: E402
from find_blocks import block_ranges  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, "src", "main", "java")
OUT = os.path.join(BASE, "analysis", "bare_fragments.json")

# ---- 功能性排除规则 ----
RE_SCRIPT_MODE = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|\*\.[A-Za-z_$]|@\w+\.")
RE_JAVA_KEYWORD = re.compile(
    r"^(?:!)?(?:public|private|protected|static|final|synchronized|volatile|transient|"
    r"native|abstract|strictfp|interface|enum|class|extends|implements|throws|"
    r"void|int|long|short|byte|char|boolean|float|double|new|return|this|super|"
    r"package|import|true|false|null)$")
RE_SCRIPT_VALUE = re.compile(
    r"^(?:none|light|normal|aggressive|heavy|extraAggressive|true|false|delete|keep|"
    r"scramble|enhanced|random|flowObfuscate|obfuscate|preverify|auto|manual|"
    r"minimal|maximum|default)$")
RE_IDENT = re.compile(r"^[A-Za-z_$][\w$]*$")
RE_PURE_SYMBOL = re.compile(r"^[\s\W]*$")
RE_JVM = re.compile(r"\(.*\).*;$|^\[*[A-Za-z_$][\w$]*(/[A-Za-z_$][\w$]*)+;?$")
RE_PATH = re.compile(r"^[\w./\\$-]+$")
# 脚本生成文件（整体为 ZKM Script 语法，不翻译）
SCRIPT_FILES = ("excludes/DefaultExcludes", "trim/TrimExcludes")


def is_functional(s):
    # 首尾带空格是拼接片段的典型特征（如 " while "、" in class "），
    # 不能按标识符/关键字排除，否则 " while " 会被 strip 后误判为 Java 标识符。
    if s != s.strip():
        return False
    t = s.strip()
    if RE_PURE_SYMBOL.match(t):
        return True
    if RE_SCRIPT_MODE.search(t):
        return True
    if RE_JAVA_KEYWORD.match(t):
        return True
    if RE_SCRIPT_VALUE.match(t):
        return True
    if RE_IDENT.match(t) or RE_PATH.match(t):
        return True
    if RE_JVM.search(t):
        return True
    return False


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
            if any(sf in rel for sf in SCRIPT_FILES):
                continue

            for s0, e0 in block_ranges(text):
                stmt = text[s0:e0]
                if "I18n" not in stmt:
                    continue
                spans = [(m.start(), m.end()) for m in WRAPPED.finditer(stmt)]
                for s, e, content in scan_literals(stmt):
                    if any(ws <= s and e <= we for ws, we in spans):
                        continue
                    if not content or not re.search(r"[A-Za-z]", content):
                        continue
                    # 跨行/含制表符的"字面量"是引号配对错位误识别的代码，不是字符串片段
                    if "\n" in content or "\r" in content or "\t" in content:
                        continue
                    if is_functional(content):
                        continue
                    line = text.count("\n", 0, s0 + s) + 1
                    found.setdefault(content, []).append("%s:%d" % (rel, line))

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(found, f, ensure_ascii=False, indent=1)

    print("需翻译的消息片段: %d 个唯一值" % len(found))
    for k in sorted(found):
        print("  %-48s %s" % (repr(k)[:48], found[k][0]))
    print("\n已写出: %s" % OUT)


if __name__ == "__main__":
    main()

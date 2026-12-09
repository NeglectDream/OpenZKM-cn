#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把拼接语句中遗漏的裸字符串片段包装为 I18n.t()。

只处理「与 I18n.t() 处于同一拼接语句」的裸字符串，不触碰其他位置的
同名字面量，避免误伤功能性字符串（脚本语法、参数值等）。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals, add_import, SRC  # noqa: E402
from find_bare_strings import WRAPPED  # noqa: E402
from find_blocks import block_ranges  # noqa: E402
from check_key_fragments import load  # noqa: E402
from build_messages import java_unescape  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAGMENTS = os.path.join(BASE, "analysis", "bare_fragments.json")
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")


def main():
    with open(FRAGMENTS, encoding="utf-8") as f:
        fragments = set(json.load(f).keys())

    # 清单里的键是 Java 字面量形式，翻译表的键是运行时字符串，
    # 含转义（\" \t 等）的片段必须解码后才能匹配上。
    translated = set(load(PROPS).keys())
    targets = {lit for lit in fragments if java_unescape(lit) in translated}
    print("片段总数: %d  已有译文可包装: %d" % (len(fragments), len(targets)))
    if not targets:
        print("没有可包装的片段")
        return 0

    total = 0
    touched = 0
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()

            hits = []
            for s0, e0 in block_ranges(src):
                stmt = src[s0:e0]
                if "I18n" not in stmt:
                    continue
                spans = [(m.start(), m.end()) for m in WRAPPED.finditer(stmt)]
                for s, e, content in scan_literals(stmt):
                    if content not in targets:
                        continue
                    if any(ws <= s and e <= we for ws, we in spans):
                        continue
                    hits.append((s0 + s, s0 + e, content))

            if not hits:
                continue

            # 去重（同一位置可能被多个块范围覆盖）并从后往前替换
            hits = sorted(set(hits), key=lambda x: x[0], reverse=True)
            for s, e, content in hits:
                src = src[:s] + 'I18n.t("' + content + '")' + src[e:]

            src = add_import(src)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(src)
            total += len(hits)
            touched += 1
            print("  %-72s %d" % (os.path.relpath(path, SRC).replace("\\", "/"), len(hits)))

    print("\n已包装 %d 处，涉及 %d 个文件" % (total, touched))
    return 0

    total = 0
    touched = 0
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()

            hits = []
            for s0, e0 in statement_ranges(src):
                stmt = src[s0:e0]
                if "I18n" not in stmt:
                    continue
                spans = [(m.start(), m.end()) for m in WRAPPED.finditer(stmt)]
                for s, e, content in scan_literals(stmt):
                    if content not in targets:
                        continue
                    if any(ws <= s and e <= we for ws, we in spans):
                        continue
                    hits.append((s0 + s, s0 + e, content))

            if not hits:
                continue

            # 去重（同一位置可能被多个语句范围覆盖）并从后往前替换
            hits = sorted(set(hits), key=lambda x: x[0], reverse=True)
            for s, e, content in hits:
                src = src[:s] + 'I18n.t("' + content + '")' + src[e:]

            src = add_import(src)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(src)
            total += len(hits)
            touched += 1
            print("  %-72s %d" % (os.path.relpath(path, SRC).replace("\\", "/"), len(hits)))

    print("\n已包装 %d 处，涉及 %d 个文件" % (total, touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())

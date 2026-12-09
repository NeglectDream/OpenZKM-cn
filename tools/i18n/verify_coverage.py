#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证：从源码提取所有 I18n.t() 包装的字符串，检查翻译表覆盖率。"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape  # noqa: E402
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
SRC = os.path.join(BASE, "src", "main", "java")
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"((?:[^"\\]|\\.)*)"')


def main():
    # 直接读 properties：translated_keys.json 是 build_messages 的副产物，
    # 增量合并片段翻译后不会更新它，用它校验会误报未翻译。
    table = set(load(PROPS).keys())

    wrapped = {}
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            for m in WRAPPED.finditer(text):
                lit = m.group(1)
                wrapped.setdefault(lit, []).append(
                    os.path.relpath(path, SRC).replace("\\", "/"))

    untranslated = {k: v for k, v in wrapped.items()
                    if java_unescape(k) not in table}

    print("已包装的唯一字符串: %d" % len(wrapped))
    print("已翻译: %d" % (len(wrapped) - len(untranslated)))
    print("未翻译(回退英文): %d\n" % len(untranslated))

    if untranslated:
        print("未翻译明细:")
        for k in sorted(untranslated)[:40]:
            loc = untranslated[k][0]
            print("  %-60s  %s" % (repr(k)[:60], loc))
    return 0


if __name__ == "__main__":
    sys.exit(main())

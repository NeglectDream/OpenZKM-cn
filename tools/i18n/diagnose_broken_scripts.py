#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找出翻译表中「改变了 ZKM Script 语法关键字」的条目。

ZKM Script 关键字（and / or / implements / extends / public / private 等）
一旦被翻译，生成的内置脚本就无法解析，会直接导致功能故障。
例如 `... set<link>(*) and` 被译为 `... set<link>(*) 以及`，
解析器随后报「期望以下之一: ";" ... "and" ...」。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

# ZKM Script 语法关键字
KEYWORDS = ["and", "or", "implements", "extends", "public", "private", "protected",
            "static", "final", "abstract", "throws", "interface", "native",
            "synchronized", "transient", "volatile", "strictfp"]
# 脚本通配符与语法标记
MARKS = ["*.*", "*(*)", "<link>", "^*"]

# 判定为「脚本源码」而非「错误消息」的特征：以空白开头（脚本缩进）或含通配符
SCRIPT_SRC = re.compile(r"^\s|\*\.\*|\*\(\*\)|<link>|\^\*|@\w+\.")


def main():
    table = load(PROPS)
    broken = []
    for en, zh in table.items():
        if not SCRIPT_SRC.search(en):
            continue
        for kw in KEYWORDS:
            if re.search(r"\b%s\b" % re.escape(kw), en) and \
                    not re.search(r"\b%s\b" % re.escape(kw), zh):
                broken.append((kw, en, zh))
                break

    print("翻译表中改变了脚本关键字的条目: %d\n" % len(broken))
    for kw, en, zh in broken:
        print("  [%s]" % kw)
        print("    EN: %r" % en[:88])
        print("    ZH: %r" % zh[:88])

    # 另查：含脚本语法标记但译文丢失标记的条目
    lost = []
    for en, zh in table.items():
        if not SCRIPT_SRC.search(en):
            continue
        for mk in MARKS:
            if mk in en and mk not in zh:
                lost.append((mk, en, zh))
                break
    print("\n译文丢失脚本语法标记的条目: %d" % len(lost))
    for mk, en, zh in lost[:20]:
        print("  [%s] %r -> %r" % (mk, en[:60], zh[:60]))

    return 0


if __name__ == "__main__":
    sys.exit(main())

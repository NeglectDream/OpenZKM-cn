#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修复：撤销内置 ZKM Script 源码字符串的汉化。

问题：内置排除项脚本（DefaultExcludes / TrimExcludes / *Excludes 等）中的
字符串是 ZKM Script 源码，不是用户界面文本。翻译它们会破坏语法：

    `... public set<link>(*) and`  ->  `... public set<link>(*) 以及`

`and` 是脚本关键字，翻译后解析器报「期望以下之一: ";" ... "and" ...」。

本脚本：
  1. 在脚本文件中找出被 I18n.t() 包装且含脚本语法标记的字符串
  2. 取消包装，恢复为原始字面量
  3. 从翻译表删除这些键（避免其他地方误用）
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape, props_escape_key, props_escape_value  # noqa: E402
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, "src", "main", "java")
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"((?:[^"\\]|\\.)*)"\s*\)')

# 脚本源码的强特征：类/方法通配符、link 语法、类型注解
SCRIPT_SRC = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|@[\w.]+\.\w+|\*\.\w")
# 这些是错误消息里引用的语法名，不是脚本源码本身
MESSAGE_HINT = re.compile(r"statement|cannot|will be|ignored|Consider|Invalid|"
                          r"already linked|but it is|You must|specified")


def is_script_source(runtime_text):
    if not SCRIPT_SRC.search(runtime_text):
        return False
    return not MESSAGE_HINT.search(runtime_text)


def main():
    # 1. 收集脚本文件：所有 *Excludes.java / *Exclude.java
    targets = []
    for root, _, files in os.walk(SRC):
        for fn in files:
            if fn.endswith("Excludes.java") or fn.endswith("Exclude.java"):
                targets.append(os.path.join(root, fn))

    removed_keys = set()
    unwrapped = 0
    touched = []

    for path in sorted(targets):
        with open(path, encoding="utf-8") as f:
            src = f.read()

        edits = []
        for m in WRAPPED.finditer(src):
            lit = m.group(1)
            rt = java_unescape(lit)
            if is_script_source(rt):
                edits.append((m.start(), m.end(), lit))
                removed_keys.add(rt)

        if not edits:
            continue

        # 从后往前还原为原始字面量
        for s, e, lit in reversed(edits):
            src = src[:s] + '"' + lit + '"' + src[e:]
        unwrapped += len(edits)
        touched.append((os.path.relpath(path, SRC).replace("\\", "/"), len(edits)))

        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(src)

    print("已取消包装 %d 处，涉及 %d 个文件" % (unwrapped, len(touched)))
    for rel, n in touched:
        print("  %-62s %d" % (rel, n))

    # 2. 从翻译表删除这些键
    if removed_keys:
        table = load(PROPS)
        before = len(table)
        for k in removed_keys:
            table.pop(k, None)

        lines = [
            "###########################################################",
            "# Zelix KlassMaster 简体中文翻译表                        #",
            "# 键为英文原文，值为中文译文；未收录的文本运行时回退英文  #",
            "###########################################################",
        ]
        for key in sorted(table):
            lines.append("%s=%s" % (props_escape_key(key), props_escape_value(table[key])))
        with open(PROPS, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")

        print("\n翻译表移除 %d 个脚本源码键: %d -> %d" % (before - len(table), before, len(table)))
        for k in sorted(removed_keys)[:12]:
            print("  %r" % k[:80])

    return 0


if __name__ == "__main__":
    sys.exit(main())

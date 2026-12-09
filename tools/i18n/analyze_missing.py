#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析清单中未翻译的条目，区分「本就不该翻译的脚本语法」与「真正漏译的文本」。"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
PLAN = os.path.join(BASE, "analysis", "wrap_plan.json")
TABLE = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

# ZKM Script 排除/包含模式语法特征
RE_SCRIPT_MODE = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|\*\.[A-Za-z_$]")
RE_SCRIPT_LOGIC = re.compile(r"\b(and|or|not|xor|andnot)\b")
RE_ANNOTATION_FQN = re.compile(r"@[\w.]+\s")
RE_JAVA_CODE = re.compile(r"\bnew\s+\w+\(|\bpublic\s+(static\s+)?\w+|\w+\s*=\s*\w+\s*;|"
                          r"System\.\w+|printWriter|jjstateSet|jjmatchedKind|"
                          r"StringBuilder|return\s+\w+\s*;")
RE_PURE_SYMBOL = re.compile(r"^[\s\W]*$")
RE_OS_NAME = re.compile(r"^(Windows|Mac OS|Linux|Solaris)\b")
RE_BYTECODE_OP = re.compile(r"^[a-z]+\d*$|^(aload|astore|iload|istore|dload|dstore|"
                            r"fload|fstore|lload|lstore|return|areturn|ireturn|"
                            r"goto|if\w+|new|putfield|getfield|invokevirtual)$")


def load_table():
    """读取 build_messages.py 输出的已翻译键清单（未转义形式）。"""
    keys_path = os.path.join(BASE, "analysis", "translated_keys.json")
    if not os.path.exists(keys_path):
        return set()
    with open(keys_path, encoding="utf-8") as f:
        return set(json.load(f))


def classify(t):
    """返回 (类别, 说明)"""
    if RE_PURE_SYMBOL.match(t):
        return "script_syntax", "纯符号/空白"
    if RE_JAVA_CODE.search(t):
        return "java_code", "Java 代码片段"
    if RE_SCRIPT_MODE.search(t) and (RE_SCRIPT_LOGIC.search(t) or RE_ANNOTATION_FQN.search(t)):
        return "script_syntax", "ZKM Script 排除模式"
    if RE_SCRIPT_MODE.search(t):
        return "script_syntax", "ZKM Script 模式语法"
    if RE_OS_NAME.match(t):
        return "proper_noun", "操作系统名"
    if RE_BYTECODE_OP.match(t):
        return "bytecode", "字节码助记符"
    return "needs_translation", "疑似需翻译"


def main():
    with open(PLAN, encoding="utf-8") as f:
        plan = json.load(f)
    all_items = plan["safe"] + plan["risky"]["static_final"]
    # 清单存 Java 字面量形式，与翻译表键比较前先解码为运行时字符串
    valid = sorted(set(java_unescape(c["text"]) for c in all_items))
    table = load_table()

    missing = [t for t in valid if t not in table]

    from collections import defaultdict
    groups = defaultdict(list)
    for t in missing:
        cat, _ = classify(t)
        groups[cat].append(t)

    print("清单唯一文本: %d" % len(valid))
    print("已翻译: %d" % (len(valid) - len(missing)))
    print("未翻译: %d\n" % len(missing))
    for cat in sorted(groups, key=lambda k: -len(groups[k])):
        items = groups[cat]
        print("  %-20s %4d 条" % (cat, len(items)))
        for t in items[:4]:
            print("      %r" % t[:72])

    out = os.path.join(BASE, "analysis", "missing.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in groups.items()}, f, ensure_ascii=False, indent=1)
    print("\n已写出: %s" % out)


if __name__ == "__main__":
    main()

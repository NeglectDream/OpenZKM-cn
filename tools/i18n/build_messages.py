#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并各组翻译结果，生成 messages_zh_CN.properties。

翻译表以「运行时字符串」为键，因此需要：
  1. 把 Java 字符串字面量形式解码为运行时字符串（处理 \\n \\t \\" \\uXXXX 等）
  2. 再按 properties 规则转义写入文件

未翻译的条目不会写入，运行时自动回退英文原文。
"""
import glob
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
TRANS_DIR = os.path.join(BASE, "analysis", "translate")
OUT = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                   "messages_zh_CN.properties")


def java_unescape(s):
    """把 Java 字符串字面量内容解码为运行时字符串。"""
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        i += 1
        if i >= n:
            out.append("\\")
            break
        e = s[i]
        simple = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f",
                  '"': '"', "'": "'", "\\": "\\"}
        if e in simple:
            out.append(simple[e])
            i += 1
        elif e == "u":
            k = i + 1
            while k < n and s[k] == "u":
                k += 1
            hexs = s[k:k + 4]
            if len(hexs) == 4 and all(ch in "0123456789abcdefABCDEF" for ch in hexs):
                out.append(chr(int(hexs, 16)))
                i = k + 4
            else:
                out.append("\\u")
                i += 1
        elif e in "01234567":
            k = i
            octs = ""
            while k < n and len(octs) < 3 and s[k] in "01234567":
                octs += s[k]
                k += 1
            out.append(chr(int(octs, 8)))
            i = k
        else:
            out.append("\\" + e)
            i += 1
    return "".join(out)


def props_escape_key(s):
    """properties 键转义。

    key 结束于第一个未转义的 = : 或空白，因此键中的所有空格都必须转义，
    否则 "Cancel save=x" 会被解析成 key="Cancel"、value="save=x"。
    """
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch in "=: ":
            out.append("\\" + ch)
        elif ch in "#!":
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def props_escape_value(s):
    """properties 值转义：反斜杠、换行、制表符，以及首尾空格。"""
    out = []
    for idx, ch in enumerate(s):
        if ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == " " and (idx == 0 or idx == len(s) - 1):
            out.append("\\ ")
        else:
            out.append(ch)
    return "".join(out)


def main():
    # 只接受当前清单中的文本，避免噪声行解析错位产生错误条目。
    # 清单里存的是 Java 字面量形式，需与翻译表键一样先解码为运行时字符串。
    plan_path = os.path.join(BASE, "analysis", "wrap_plan.json")
    with open(plan_path, encoding="utf-8") as f:
        plan = json.load(f)
    valid_keys = set(java_unescape(c["text"])
                     for c in plan["safe"] + plan["risky"]["static_final"])
    print("清单中的唯一文本: %d" % len(valid_keys))

    files = sorted(glob.glob(os.path.join(TRANS_DIR, "zh_*.txt")))
    if not files:
        print("未找到翻译结果文件", file=sys.stderr)
        sys.exit(1)

    table = {}
    conflicts = []
    skipped_same = 0
    skipped_unknown = 0
    total = 0

    for path in files:
        with open(path, encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                line = line.rstrip("\r\n")
                if not line:
                    continue
                if "\t" not in line:
                    print("格式错误(缺制表符) %s:%d" % (os.path.basename(path), lineno),
                          file=sys.stderr)
                    continue
                en_lit, zh_lit = line.split("\t", 1)
                total += 1
                key = java_unescape(en_lit)
                val = java_unescape(zh_lit)
                if key not in valid_keys:
                    skipped_unknown += 1
                    continue
                if key == val:
                    skipped_same += 1
                    continue
                if key in table and table[key] != val:
                    conflicts.append((key, table[key], val))
                    continue
                table[key] = val

    missing = valid_keys - set(table) - set()

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = [
        "###########################################################",
        "# Zelix KlassMaster 简体中文翻译表                        #",
        "# 键为英文原文，值为中文译文；未收录的文本运行时回退英文  #",
        "###########################################################",
    ]
    for key in sorted(table):
        lines.append("%s=%s" % (props_escape_key(key), props_escape_value(table[key])))

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    # 额外输出未转义的键清单，供后续校验使用
    keys_path = os.path.join(BASE, "analysis", "translated_keys.json")
    with open(keys_path, "w", encoding="utf-8") as f:
        json.dump(sorted(table.keys()), f, ensure_ascii=False, indent=1)

    print("读取翻译条目: %d" % total)
    print("写入翻译表: %d 条" % len(table))
    print("与英文相同(跳过): %d" % skipped_same)
    print("不在清单中(丢弃): %d" % skipped_unknown)
    print("清单中未翻译: %d" % len(missing))
    if missing:
        for k in sorted(missing)[:10]:
            print("   %r" % k[:70])
    if conflicts:
        print("译文冲突: %d 处" % len(conflicts))
        for k, a, b in conflicts[:5]:
            print("   %r\n     A: %s\n     B: %s" % (k[:50], a, b))
    print("输出: %s" % OUT)


if __name__ == "__main__":
    main()

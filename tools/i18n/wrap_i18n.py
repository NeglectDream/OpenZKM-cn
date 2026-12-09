#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把候选字符串字面量包装为 I18n.t("...") 调用。

使用状态机做 Java 词法扫描，确保只处理真实的字符串字面量：
  - 跳过 // 行注释与 /* */ 块注释中的内容
  - 跳过字符字面量 'x'
  - 正确处理字符串内的转义字符
已包装过的字面量不会重复处理。
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
SRC = os.path.join(BASE, "src", "main", "java")
PLAN = os.path.join(BASE, "analysis", "wrap_plan.json")

IMPORT_LINE = "import com.zelix.i18n.I18n;"

# static final 常量包装后会失去编译期常量性，单独处理
SKIP_STATIC_FINAL = True


def scan_literals(src):
    """状态机扫描，返回真实字符串字面量的 (start, end, content) 列表。

    start/end 指向包含两侧引号的完整字面量范围。
    """
    out = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        # 行注释
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j == -1 else j + 1
            continue
        # 块注释
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j == -1 else j + 2
            continue
        # 字符字面量
        if c == "'":
            j = i + 1
            while j < n and src[j] != "'":
                if src[j] == "\\":
                    j += 1
                j += 1
            i = j + 1
            continue
        # 字符串字面量
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                if src[j] == "\\":
                    j += 1
                j += 1
            end = j + 1
            content = src[i + 1:j]
            out.append((i, end, content))
            i = end
            continue
        i += 1
    return out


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
            # \uXXXX（可能连续多个 u）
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


def needs_wrap(src, start):
    """检查字面量前是否已经是 I18n.t( 调用。"""
    prefix = src[max(0, start - 12):start]
    return not re.search(r"I18n\s*\.\s*t\s*\(\s*$", prefix)


def add_import(src):
    """在 import 区域添加 I18n 的 import，保持字母序。"""
    if re.search(r"^\s*import\s+com\.zelix\.i18n\.I18n\s*;", src, re.M):
        return src

    lines = src.split("\n")
    # 找 package 行之后的第一个 import 块
    insert_at = None
    for idx, line in enumerate(lines):
        if line.startswith("import "):
            if insert_at is None:
                insert_at = idx
            if line > IMPORT_LINE:
                break
        elif insert_at is not None and not line.startswith("import "):
            break

    if insert_at is None:
        # 没有 import 块：放在 package 行之后
        for idx, line in enumerate(lines):
            if line.startswith("package "):
                insert_at = idx + 1
                lines.insert(insert_at, "")
                break
        if insert_at is None:
            return src
        lines.insert(insert_at, IMPORT_LINE)
    else:
        lines.insert(insert_at, IMPORT_LINE)
    return "\n".join(lines)


def process_file(path, texts):
    with open(path, encoding="utf-8") as f:
        src = f.read()

    literals = scan_literals(src)
    targets = [(s, e, c) for (s, e, c) in literals
               if c in texts and needs_wrap(src, s)]
    if not targets:
        return 0

    # 从后往前替换，避免偏移
    for s, e, c in reversed(targets):
        src = src[:s] + 'I18n.t("' + c + '")' + src[e:]

    src = add_import(src)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(src)
    return len(targets)


def main():
    # 只包装有中文翻译的文本：未收录的条目（脚本语法、Java 代码片段、
    # 专有名词等）保持源码原样，避免无意义的改动。
    keys_path = os.path.join(BASE, "analysis", "translated_keys.json")
    with open(PLAN, encoding="utf-8") as f:
        plan = json.load(f)
    # static final 常量已确认没有编译期常量需求（不用于 switch/注解），可一并包装
    all_items = plan["safe"] + plan["risky"]["static_final"]

    if os.path.exists(keys_path):
        with open(keys_path, encoding="utf-8") as f:
            translated = set(json.load(f))
        # translated_keys.json 存的是运行时字符串，清单里是 Java 字面量形式
        texts = set(c["text"] for c in all_items
                    if java_unescape(c["text"]) in translated)
        print("只包装有翻译的文本: %d / 清单 %d"
              % (len(texts), len(set(c["text"] for c in all_items))))
    else:
        texts = set(c["text"] for c in plan["safe"])
        print("未找到翻译表，包装全部候选: %d" % len(texts))

    files = sorted(set(c["file"] for c in all_items))
    total = 0
    touched = 0
    for rel in files:
        path = os.path.join(SRC, rel)
        if not os.path.exists(path):
            print("缺失: %s" % rel, file=sys.stderr)
            continue
        cnt = process_file(path, texts)
        if cnt:
            touched += 1
            total += cnt

    print("包装字符串总数: %d" % total)
    print("修改文件数: %d" % touched)


if __name__ == "__main__":
    main()

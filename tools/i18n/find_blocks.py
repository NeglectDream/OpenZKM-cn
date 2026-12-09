#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找出包含 I18n.t() 的最小包围块。

statement_ranges 只覆盖紧邻 I18n.t() 的单条语句，但很多消息是用
StringBuilder 跨多条语句逐步 append 的，例如：

    StringBuilder contextBuffer = new StringBuilder();
    if (context != null) {
        contextBuffer.append(" while ");            // 需要包装
        contextBuffer.append(context);
        if (version != null) {
            contextBuffer.append(I18n.t(" (multi-release version "));
        }
    }

此时 " while " 与 I18n.t() 不在同一条语句里，需要按包围块识别。

正向扫描并跳过字符串/字符/注释，保证大括号配对准确
（片段中确实存在 `}" clash with "{` 这类含大括号的字面量）。
"""
import re

WRAPPED = re.compile(r'I18n\s*\.\s*t\s*\(\s*"(?:[^"\\]|\\.)*"\s*\)')


def _scan_structure(src):
    """正向扫描，返回 (大括号位置栈快照点, 花括号配对表)。

    返回 brace_open: {开括号位置: 闭括号位置}，以及 token 列表供定位。
    """
    n = len(src)
    i = 0
    stack = []
    pairs = {}
    while i < n:
        ch = src[i]
        if ch == '"' or ch == "'":
            quote = ch
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if ch == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if ch == "{":
            stack.append(i)
            i += 1
            continue
        if ch == "}":
            if stack:
                pairs[stack.pop()] = i
            i += 1
            continue
        i += 1
    return pairs


def block_chain(src, pairs, pos):
    """返回包围 pos 的块链，按范围从小到大（内层在前）。"""
    chain = [(o, c) for o, c in pairs.items() if o < pos < c]
    chain.sort(key=lambda x: x[1] - x[0])
    return chain


def enclosing_block(src, pairs, pos):
    """返回包围 pos 的最内层块范围 (start, end)。"""
    chain = block_chain(src, pairs, pos)
    return chain[0] if chain else None


def block_ranges(src, expand=1):
    """返回包含 I18n.t() 的块范围（去重、合并）。

    expand 指定向外扩展的层数：消息常用 StringBuilder 跨嵌套块逐步 append，
    例如 `if (context != null) { append(" while "); if (version != null) {
    append(I18n.t(...)); } }`，此时 I18n.t() 在内层块，而 " while " 在外层，
    需要向外扩展一层才能覆盖。
    """
    positions = [m.start() for m in WRAPPED.finditer(src)]
    if not positions:
        return []
    pairs = _scan_structure(src)

    out = []
    for p in positions:
        chain = block_chain(src, pairs, p)
        if not chain:
            continue
        out.append(chain[min(expand, len(chain) - 1)])
    out.sort()
    merged = [out[0]]
    for s, e in out[1:]:
        if s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged

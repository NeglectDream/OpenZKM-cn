#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检测候选字符串所在位置是否存在「不能包装为方法调用」的编译期约束。

I18n.t(...) 是方法调用，以下位置要求编译期常量，包装后会导致编译失败：
  - switch 的 case 标签
  - 注解参数
  - static final String 常量的初始化（可包装但会失去常量性，需人工确认）
  - 数组初始化中的常量表达式（通常可包装）
"""
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
CAND = os.path.join(BASE, "analysis", "candidates.json")
SRC = os.path.join(BASE, "src", "main", "java")

RE_CASE = re.compile(r'\bcase\s+$')
RE_ANNOTATION = re.compile(r'@\w+(\.\w+)*\s*\(\s*$')
RE_STATIC_FINAL = re.compile(r'\bstatic\s+final\s+String\s+\w+\s*=\s*$')
RE_FINAL = re.compile(r'\bfinal\s+String\s+\w+\s*=\s*$')
RE_SWITCH_ON = re.compile(r'\bswitch\s*\([^)]*\)\s*\{\s*$')


def scan():
    with open(CAND, encoding="utf-8") as f:
        cands = json.load(f)

    # 按文件分组，避免重复读取
    by_file = {}
    for c in cands:
        by_file.setdefault(c["file"], []).append(c)

    risky = {"case": [], "annotation": [], "static_final": [], "final": []}
    ok = []

    for rel, items in by_file.items():
        path = os.path.join(SRC, rel)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
        except OSError:
            continue

        for c in items:
            ln = c["line"]
            # 取该行之前的内容作为上下文（跨行时需要往前找）
            prev = lines[ln - 1] if 0 < ln <= len(lines) else ""
            before = prev[: max(0, prev.find('"' + c["text"]))] if ('"' + c["text"]) in prev else prev
            # 向前看几行，处理跨行的 switch/注解
            window = "\n".join(lines[max(0, ln - 4):ln])
            window_before = window[: window.rfind('"')] if '"' in window else window

            if RE_CASE.search(before) or re.search(r'\bcase\s+[^:]*$', before):
                risky["case"].append(c)
            elif RE_ANNOTATION.search(window_before.strip()) or re.search(r'@\w+(\.\w+)*\s*\([^)]*$', window_before):
                risky["annotation"].append(c)
            elif RE_STATIC_FINAL.search(before):
                risky["static_final"].append(c)
            elif RE_FINAL.search(before):
                risky["final"].append(c)
            else:
                ok.append(c)

    print("候选总数: %d" % len(cands))
    print("可安全包装: %d" % len(ok))
    for k, v in risky.items():
        print("风险 %-14s: %d" % (k, len(v)))
        for c in v[:6]:
            print("    %s:%d  %s" % (c["file"], c["line"], c["text"][:70]))

    out = os.path.join(BASE, "analysis", "wrap_plan.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"safe": ok, "risky": risky}, f, ensure_ascii=False, indent=1)
    print("\n已写出: %s" % out)


if __name__ == "__main__":
    scan()

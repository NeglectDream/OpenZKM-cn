#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把片段翻译合并进 messages_zh_CN.properties，并应用拼接语序修正。

增量合并：保留现有翻译表，只做三件事
  1. 修正拼接后语序不成立的片段译文
  2. 补充此前遗漏的键
  3. 追加 453 个拼接片段的中文译文

键与值在翻译文件中是 Java 字面量形式，写入前统一解码为运行时字符串。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_messages import java_unescape, props_escape_key, props_escape_value  # noqa: E402
from check_key_fragments import load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")
REUSED = os.path.join(BASE, "analysis", "translate", "zh_frag_reused.txt")
MANUAL = os.path.join(BASE, "analysis", "translate", "zh_frag_manual.txt")

# 拼接后语序不成立 / 与相邻片段重复的译文
FIXES = {
    # `类 'X' 未找到，当时正在查找方法 ...` —— "同时"改为"当时"，末尾空格去掉
    "' not found while ": "' 未找到，当时",
    # 原译文「' 在检查类 ' 时未找到」语序完全反了；应为「X 未找到，当时正在检查类 Y」
    "' not found while examining class '": "' 未找到，当时正在检查类 '",
}

# 此前遗漏的拼接片段（源码中为裸字符串，未被 I18n.t 包装）
ADDITIONS = {
    # ClassRepository: `Class 'X' not found` + contextBuffer
    "' not found": "' 未找到",
    # contextBuffer / WideConstantPoolInsnNode: `... while {context}`
    " while ": "，当时",
    # 107 处： `{method}' in class '{class}`
    "' in class '": "'，位于类 '",
    " in class ": "，位于类 ",
    # RenameFilterParameter: `... at line N while analysing '{rule}' : class '{X}`
    " while analysing '": "，正在分析 '",
    "' : class '": "'：类 '",
    "' :  parameter '": "'：参数 '",
    " : Class '": "：类 '",
}

# 复查后补充的 5 条（Java 字面量形式）
MANUAL_FRAGMENTS = {
    "\\tAdding '": "\\t正在添加 '",
    "\\tClass '": "\\t类 '",
    "\\tFile '": "\\t文件 '",
    "\\tXML file '": "\\tXML 文件 '",
    "\\tafter : \\\"": "\\t之后 : \\\"",
}


def main():
    table = load(PROPS)
    before = len(table)

    changed = []
    for k, v in FIXES.items():
        old = table.get(k)
        if old != v:
            table[k] = v
            changed.append((k, old, v))

    # 追加片段翻译（覆盖此前解析错位写入的错误值）
    frag_added = 0
    frag_skipped_same = 0
    frag_fixed = []

    sources = []
    if os.path.exists(REUSED):
        sources.append(REUSED)
    if os.path.exists(MANUAL):
        sources.append(MANUAL)

    for path in sources:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\r\n")
                if not line or "\t" not in line:
                    continue
                en_lit, zh_lit = line.split("\t", 1)
                key = java_unescape(en_lit)
                val = java_unescape(zh_lit)
                if not key or not val:
                    continue
                if key == val:
                    frag_skipped_same += 1
                    continue
                if key in table:
                    if table[key] != val:
                        frag_fixed.append((key, table[key], val))
                        table[key] = val
                    continue
                table[key] = val
                frag_added += 1

    for en_lit, zh_lit in MANUAL_FRAGMENTS.items():
        key = java_unescape(en_lit)
        val = java_unescape(zh_lit)
        if key in table and table[key] != val:
            frag_fixed.append((key, table[key], val))
        if key not in table or table[key] != val:
            table[key] = val
            frag_added += 1

    # 手工设计的拼接片段最后生效，确保拼接后语序符合预期
    added = []
    for k, v in ADDITIONS.items():
        if table.get(k) != v:
            table[k] = v
            added.append((k, v))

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

    print("修正译文 %d 处:" % len(changed))
    for k, old, new in changed:
        print("  %r\n    旧: %r\n    新: %r" % (k, old, new))
    print("新增遗漏键 %d 个" % len(added))
    for k, v in added:
        print("  %-34r -> %r" % (k, v))
    print("追加片段翻译 %d 条（译文与原文相同跳过 %d）" % (frag_added, frag_skipped_same))
    if frag_fixed:
        print("修正已写入的错误译文 %d 处:" % len(frag_fixed))
        for k, a, b in frag_fixed[:15]:
            print("  %r\n    旧: %s\n    新: %s" % (k[:60], a, b))
    print("\n翻译表: %d -> %d 条" % (before, len(table)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

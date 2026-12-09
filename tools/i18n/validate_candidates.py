#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验候选清单质量：统计转义条目、残留的疑似功能性字符串。"""
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
PLAN = os.path.join(BASE, "analysis", "wrap_plan.json")

# 疑似仍属功能性的模式
SUSPECT = [
    (r"^[A-Za-z_$][\w$]*=", "布局 DSL"),
    (r"^[A-Za-z_$][\w$]*$", "纯标识符"),
    (r"^[A-Z][A-Z0-9_]*$", "常量名"),
    (r"^[a-z]+[A-Z]\w*$", "驼峰标识符"),
    (r"\(.*\).*;$", "JVM 签名"),
    (r"^[\w/]+\.\w{1,5}$", "文件名/内部名"),
    (r"^[0-9a-f]{16,}$", "哈希"),
    (r"^[\w.]+://", "协议前缀"),
]

RE_ESCAPE = re.compile(r"\\[ntr\"'\\]")


def main():
    with open(PLAN, encoding="utf-8") as f:
        plan = json.load(f)
    items = plan["safe"] + plan["risky"]["static_final"]
    texts = sorted(set(c["text"] for c in items))

    esc = [t for t in texts if RE_ESCAPE.search(t)]
    print("唯一文本: %d" % len(texts))
    print("含 Java 转义序列(\\n \\t \\\" 等): %d" % len(esc))
    for t in esc[:5]:
        print("    %s" % repr(t[:70]))

    print("\n残留疑似功能性字符串:")
    total = 0
    for pat, name in SUSPECT:
        hits = [t for t in texts if re.search(pat, t)]
        if hits:
            total += len(hits)
            print("  %-14s %4d 条" % (name, len(hits)))
            for t in hits[:3]:
                print("       %s" % t[:80])
    print("\n合计残留: %d" % total)


if __name__ == "__main__":
    main()

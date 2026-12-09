#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重新解析片段翻译，并找出仍需翻译的条目。

解析方式：frag_N.txt 与 zh_frag_N.txt 由子代理保证「行数相同、顺序一致」，
因此用 frag_N.txt 的第 i 行作为原文，从 zh_frag_N.txt 第 i 行剥离
「原文 + 制表符」前缀得到译文。

不用 split/rsplit 猜分隔符，是因为首次导出混入了含制表符的伪片段行，
按制表符切分会错配键（曾导致 `. Both '` 译出多余引号）。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRANS_DIR = os.path.join(BASE, "analysis", "translate")
FRAGMENTS = os.path.join(BASE, "analysis", "bare_fragments.json")

GROUPS = 4


def parse_pairs():
    """返回 {原文: 译文}，仅保留原文在当前清单中的条目。"""
    with open(FRAGMENTS, encoding="utf-8") as f:
        valid = set(json.load(f).keys())

    pairs = {}
    mismatched = 0
    for n in range(GROUPS):
        frag_path = os.path.join(TRANS_DIR, "frag_%d.txt" % n)
        zh_path = os.path.join(TRANS_DIR, "zh_frag_%d.txt" % n)
        if not (os.path.exists(frag_path) and os.path.exists(zh_path)):
            continue
        with open(frag_path, encoding="utf-8") as f:
            frag = f.read().split("\n")
        with open(zh_path, encoding="utf-8") as f:
            zh = f.read().split("\n")

        for i, key in enumerate(frag):
            if not key or i >= len(zh):
                continue
            line = zh[i]
            prefix = key + "\t"
            if not line.startswith(prefix):
                mismatched += 1
                continue
            val = line[len(prefix):]
            if not val or key not in valid:
                continue
            pairs[key] = val
    return pairs, valid, mismatched


def main():
    pairs, valid, mismatched = parse_pairs()
    print("清单片段: %d" % len(valid))
    print("成功解析: %d 条（前缀不匹配跳过 %d）" % (len(pairs), mismatched))

    reuse_path = os.path.join(TRANS_DIR, "zh_frag_reused.txt")
    with open(reuse_path, "w", encoding="utf-8", newline="\n") as f:
        for k in sorted(pairs):
            f.write("%s\t%s\n" % (k, pairs[k]))
    print("写出: %s" % os.path.basename(reuse_path))

    remaining = [k for k in sorted(valid) if k not in pairs]
    print("仍需翻译: %d" % len(remaining))
    for k in remaining:
        print("  %r" % k)

    if remaining:
        buckets = [[] for _ in range(GROUPS)]
        sizes = [0] * GROUPS
        for k in remaining:
            i = sizes.index(min(sizes))
            buckets[i].append(k)
            sizes[i] += len(k) + 20
        for i, b in enumerate(buckets):
            if not b:
                continue
            p = os.path.join(TRANS_DIR, "frag_fix_%d.txt" % i)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(b) + "\n")
            print("  %s: %d 条" % (os.path.basename(p), len(b)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

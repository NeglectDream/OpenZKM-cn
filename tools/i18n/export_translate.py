#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把候选字符串导出为待翻译清单，并按行数均衡切分为若干组，供并行翻译。"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
PLAN = os.path.join(BASE, "analysis", "wrap_plan.json")
OUT_DIR = os.path.join(BASE, "analysis", "translate")

GROUPS = 8


def main():
    with open(PLAN, encoding="utf-8") as f:
        plan = json.load(f)

    safe = plan["safe"]
    risky = plan["risky"]["static_final"]

    # 统计每个唯一文本出现的文件数（跨文件复用的排前面，便于保持术语一致）
    from collections import Counter
    count = Counter(c["text"] for c in safe + risky)
    texts = sorted(count.keys(), key=lambda t: (-count[t], t))

    os.makedirs(OUT_DIR, exist_ok=True)

    # 写全量清单（带出现次数）
    with open(os.path.join(OUT_DIR, "all_texts.txt"), "w", encoding="utf-8") as f:
        for i, t in enumerate(texts):
            f.write("%d\t%d\t%s\n" % (i, count[t], t.replace("\n", "\\n")))

    # 均衡分组（按文本长度贪心分配）
    buckets = [[] for _ in range(GROUPS)]
    sizes = [0] * GROUPS
    for t in texts:
        idx = sizes.index(min(sizes))
        buckets[idx].append(t)
        sizes[idx] += len(t)

    for gi, bucket in enumerate(buckets):
        path = os.path.join(OUT_DIR, "group_%d.txt" % gi)
        with open(path, "w", encoding="utf-8") as f:
            for t in bucket:
                f.write(t.replace("\n", "\\n") + "\n")
        print("group_%d.txt  %4d 条  %7d 字符" % (gi, len(bucket), sizes[gi]))

    print("\n唯一文本总数: %d" % len(texts))
    print("输出目录: %s" % OUT_DIR)


if __name__ == "__main__":
    main()

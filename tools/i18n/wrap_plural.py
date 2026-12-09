#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""包装英文复数标记 "s"。

中文没有复数，`count > 1 ? "s" : ""` 这类拼接在汉化后会留下悬空的 s
（如「在模块s」「的版本为s」）。把 "s" 包装为 I18n.t("s") 并在翻译表中
映射为空串，即可在中文环境下消除该标记。

这些片段被 is_functional 的标识符规则排除，不会进入 bare_fragments 清单，
因此需要单独处理。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import add_import, SRC  # noqa: E402

# `? "s" : ""` 形式的复数三元表达式
PLURAL = re.compile(r'\?\s*"s"\s*:\s*""')
REPLACEMENT = '? I18n.t("s") : ""'


def main():
    total = 0
    touched = 0
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()
            if not PLURAL.search(src):
                continue

            src, n = PLURAL.subn(REPLACEMENT, src)
            src = add_import(src)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(src)
            total += n
            touched += 1
            print("  %-70s %d" % (os.path.relpath(path, SRC).replace("\\", "/"), n))

    print("\n已包装复数标记 %d 处，涉及 %d 个文件" % (total, touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())

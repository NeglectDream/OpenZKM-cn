#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""包装英文复数标记与计数单位片段。

中文没有复数，以下拼接在汉化后会留下悬空的英文：

    count + " class" + (count == 1 ? "" : "es")     ->  77 classes
    count + " class" + (count > 1  ? "es" : "")     ->  77 classes

把 "s" / "es" 包装为 I18n.t(...) 并在翻译表中映射为空串，
把 " class" 包装并译为「个类」，即可得到「77 个类」。

这些片段被 is_functional 的标识符规则排除，不会进入 bare_fragments 清单，
因此需要单独处理。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import add_import, SRC  # noqa: E402

# 复数三元表达式的两种写法
RULES = [
    (re.compile(r'\?\s*"s"\s*:\s*""'), '? I18n.t("s") : ""'),
    (re.compile(r'\?\s*"es"\s*:\s*""'), '? I18n.t("es") : ""'),
    (re.compile(r'\?\s*""\s*:\s*"es"'), '? "" : I18n.t("es")'),
    # 计数单位片段：count + " class" + ...
    (re.compile(r'\+\s*" class"\s*\+'), '+ I18n.t(" class") +'),
]


def main():
    total = 0
    touched = []
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()

            n = 0
            for pattern, repl in RULES:
                src, k = pattern.subn(repl, src)
                n += k
            if not n:
                continue

            src = add_import(src)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(src)
            total += n
            touched.append((os.path.relpath(path, SRC).replace("\\", "/"), n))

    print("已包装 %d 处，涉及 %d 个文件" % (total, len(touched)))
    for rel, n in touched:
        print("  %-70s %d" % (rel, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())

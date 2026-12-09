#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查关键拼接片段在翻译表中的现状。"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROPS = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "i18n",
                     "messages_zh_CN.properties")

WANT = [
    "Class '",
    "' not found while ",
    "looking for method '",
    "' which is referenced in class '",
    "looking for class '",
    "looking for field '",
    "' not found while examining class '",
    "looking for class 'java/lang/invoke/MethodHandle' which is referenced in class '",
    "' in class '",
    "'. Please check the classpath option and reopen the classes. (1a)",
]


def unescape_key(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "n":
                out.append("\n")
            elif nxt == "t":
                out.append("\t")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "u":
                out.append(chr(int(s[i + 2:i + 6], 16)))
                i += 4
            else:
                out.append(nxt)
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def load(path):
    table = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#") or line.startswith("!"):
                continue
            idx = -1
            j = 0
            while j < len(line):
                ch = line[j]
                if ch == "\\":
                    j += 2          # 跳过转义序列，不作为分隔符
                    continue
                if ch in "=:":
                    idx = j
                    break
                j += 1
            if idx < 0:
                continue
            key = unescape_key(line[:idx])
            # 值同样需要反转义：写入时首尾空格被转义为 \ ，读取时必须还原，
            # 否则再次写出会造成双重转义。
            table[key] = unescape_key(line[idx + 1:])
    return table


def main():
    table = load(PROPS)
    for w in WANT:
        v = table.get(w)
        print("%-58s -> %s" % (repr(w)[:58], repr(v) if v is not None else "*** 缺失 ***"))


if __name__ == "__main__":
    main()

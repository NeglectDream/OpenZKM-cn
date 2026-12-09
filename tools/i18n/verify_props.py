#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 properties 文件：必须纯 ASCII，且 \\uXXXX 转义可正确还原。"""
import re
import sys


def unescape(s):
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)


def check(path):
    raw = open(path, "rb").read()
    try:
        txt = raw.decode("ascii")
    except UnicodeDecodeError as e:
        print("FAIL: 文件含非 ASCII 字节 -> %s" % e)
        return False

    n = 0
    bad = 0
    for line in txt.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        val = unescape(v.strip())
        n += 1
        if not val:
            bad += 1
            print("  空值: %s" % k.strip())
        if n <= 5:
            print("  %-34s -> %s" % (k.strip(), val))
    print("共 %d 条，ASCII 安全: OK%s" % (n, "" if bad == 0 else "，空值 %d 条" % bad))
    return bad == 0


if __name__ == "__main__":
    ok = True
    for p in sys.argv[1:]:
        print("=== %s ===" % p)
        ok = check(p) and ok
    sys.exit(0 if ok else 1)

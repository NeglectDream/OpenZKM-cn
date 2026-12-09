#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出拼接语句中遗漏的裸字符串片段，并过滤掉功能性内容。

输出待翻译清单，供后续补充翻译与包装使用。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals  # noqa: E402
from find_bare_strings import WRAPPED  # noqa: E402
from find_blocks import block_ranges  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, "src", "main", "java")
OUT = os.path.join(BASE, "analysis", "bare_fragments.json")

# ---- 功能性排除规则 ----
RE_SCRIPT_MODE = re.compile(r"\*\.\*|\*\(\*\)|<link>|\^\*|\*\.[A-Za-z_$]|@\w+\.")
RE_JAVA_KEYWORD = re.compile(
    r"^(?:!)?(?:public|private|protected|static|final|synchronized|volatile|transient|"
    r"native|abstract|strictfp|interface|enum|class|extends|implements|throws|"
    r"void|int|long|short|byte|char|boolean|float|double|new|return|this|super|"
    r"package|import|true|false|null)$")
RE_SCRIPT_VALUE = re.compile(
    r"^(?:none|light|normal|aggressive|heavy|extraAggressive|true|false|delete|keep|"
    r"scramble|enhanced|random|flowObfuscate|obfuscate|preverify|auto|manual|"
    r"minimal|maximum|default)$")
RE_IDENT = re.compile(r"^[A-Za-z_$][\w$]*$")
RE_PURE_SYMBOL = re.compile(r"^[\s\W]*$")
RE_JVM = re.compile(r"\(.*\).*;$|^\[*[A-Za-z_$][\w$]*(/[A-Za-z_$][\w$]*)+;?$")
RE_PATH = re.compile(r"^[\w./\\$-]+$")
# 布局 DSL：component.property=expression（可由 ; 分隔多项）
RE_LAYOUT = re.compile(r"^[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+=")
# JVM 方法描述符：(Ljava/lang/String;)V
RE_DESC = re.compile(r"^\([^)]*\)[ZBCSIJFDLV\[;/]")
# 词法 token：<INTEGER> <NAME>
RE_TOKEN = re.compile(r"^<[A-Za-z_][\w_]*>$")
# 带转义引号的脚本关键字/选项名：\"methodParameterChanges\"
RE_QUOTED_IDENT = re.compile(r'^\\"[\w$.-]+\\"$')
# 脚本参数赋值：keepInnerClassInfo=true / defaultCharset=
RE_PARAM_ASSIGN = re.compile(r"^[A-Za-z_$][\w$]*=\S*$")
# 脚本参数后跟注释：obfuscateReferences=none //can change from none
RE_SCRIPT_COMMENT = re.compile(r"^[A-Za-z_$][\w$]*=\S*\s+//")
# JVM 描述符片段：)V / I / [Ljava/lang/String;
RE_DESC_FRAG = re.compile(r"^\)?[ZBCSIJFDLV\[;/]+$")
# 带方法名/前缀的描述符：e(Ljava/util/Hashtable;)V
RE_DESC_PREFIXED = re.compile(r"^[\w$]*\([^)]*\)[ZBCSIJFDLV\[;/]+$")
# 转义前缀的脚本参数：\tkeepInnerClassInfo=
RE_PARAM_ESCAPED = re.compile(r"^(?:\\[ntr])*[A-Za-z_$][\w$]*=")
# 含正则转义序列：\\s*[,;:\"]\\s*
RE_REGEX_ESC = re.compile(r"\\\\[sSwWdDbBnrtfv]|\\\\s\*")
# 脚本语句带引号参数：open        \"
RE_SCRIPT_OPEN = re.compile(r"^[A-Za-z_$][\w$]*\s+\\\"")
# 变更日志段落名：\"Manufactured:\" \"Source:\"
RE_SECTION = re.compile(r'^\\"[\w ]+:\\"$')
# 布局 DSL 表达式：btnHeight=max(a.defaultHeight, b.defaultHeight)
RE_LAYOUT_EXPR = re.compile(r"^[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*=[^=]*\(")
# 脚本语句：obfuscate   changeLogFileOut=\"ChangeLog.txt\"
RE_SCRIPT_STMT = re.compile(r"^[A-Za-z_$][\w$]*\s+[A-Za-z_$][\w$]*=")
# 字符类正则：[a-zA-Z]*
RE_REGEX = re.compile(r"^\[[^\]]*\][*+?]?$")
# Java 类型：java.lang.Object[]
RE_JAVA_TYPE = re.compile(r"^[\w.$]+(?:\[\])+$")
# 控制字符转义：\u0006/\u0004
RE_CONTROL = re.compile(r"\\u00[0-1][0-9a-fA-F]")
# 版权声明（保持原文）
RE_COPYRIGHT = re.compile(r"rights reserved|copyright", re.I)
# 尾随脚本注释：\" //added automatically
RE_TRAILING_COMMENT = re.compile(r'\\"\s*//')
# 脚本/Java 字面量值：TRUE FALSE null
RE_VALUE_TOKEN = re.compile(r"^(?:TRUE|FALSE|null|true|false|NONE)$")
# 脚本生成文件（整体为 ZKM Script 语法，不翻译）
SCRIPT_FILES = ("excludes/DefaultExcludes", "trim/TrimExcludes")


def is_functional(s):
    t = s.strip()
    # 以下几类即使首尾带空格也是功能性内容，必须优先排除，
    # 不能被下面的「拼接片段」豁免放过。
    if RE_SCRIPT_MODE.search(t):
        return True
    if RE_SCRIPT_COMMENT.match(t) or RE_SCRIPT_STMT.match(t):
        return True
    if RE_PARAM_ASSIGN.match(t) or RE_LAYOUT_EXPR.match(t):
        return True
    if RE_CONTROL.search(s) or RE_REGEX.match(t) or RE_JAVA_TYPE.match(t):
        return True
    if RE_REGEX_ESC.search(s) or RE_SCRIPT_OPEN.match(t):
        return True
    if RE_DESC_PREFIXED.match(t):
        return True
    if RE_PARAM_ESCAPED.match(t):
        return True
    if RE_JAVA_KEYWORD.match(t):
        return True
    if RE_COPYRIGHT.search(t) or RE_TRAILING_COMMENT.search(t):
        return True
    if RE_VALUE_TOKEN.match(t):
        return True
    # 首尾带空格是拼接片段的典型特征（如 " while "、" in class "），
    # 不能按标识符/关键字排除，否则 " while " 会被 strip 后误判为 Java 标识符。
    if s != s.strip():
        return False
    if RE_PURE_SYMBOL.match(t):
        return True
    if RE_JAVA_KEYWORD.match(t):
        return True
    if RE_SCRIPT_VALUE.match(t):
        return True
    if RE_IDENT.match(t) or RE_PATH.match(t):
        return True
    if RE_JVM.search(t):
        return True
    if RE_LAYOUT.match(t):
        return True
    if RE_DESC.match(t) or RE_DESC_FRAG.match(t):
        return True
    if RE_TOKEN.match(t):
        return True
    if RE_QUOTED_IDENT.match(t) or RE_SECTION.match(t):
        return True
    return False


def main():
    found = {}
    for root, _, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            rel = os.path.relpath(path, SRC).replace("\\", "/")
            if any(sf in rel for sf in SCRIPT_FILES):
                continue

            for s0, e0 in block_ranges(text):
                stmt = text[s0:e0]
                if "I18n" not in stmt:
                    continue
                spans = [(m.start(), m.end()) for m in WRAPPED.finditer(stmt)]
                for s, e, content in scan_literals(stmt):
                    if any(ws <= s and e <= we for ws, we in spans):
                        continue
                    if not content or not re.search(r"[A-Za-z]", content):
                        continue
                    # 跨行/含制表符的"字面量"是引号配对错位误识别的代码，不是字符串片段
                    if "\n" in content or "\r" in content or "\t" in content:
                        continue
                    if is_functional(content):
                        continue
                    line = text.count("\n", 0, s0 + s) + 1
                    found.setdefault(content, []).append("%s:%d" % (rel, line))

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(found, f, ensure_ascii=False, indent=1)

    print("需翻译的消息片段: %d 个唯一值" % len(found))
    for k in sorted(found):
        print("  %-48s %s" % (repr(k)[:48], found[k][0]))
    print("\n已写出: %s" % OUT)


if __name__ == "__main__":
    main()

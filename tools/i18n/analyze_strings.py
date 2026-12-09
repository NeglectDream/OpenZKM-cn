#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确分析 OpenZKM 源码中的字符串字面量。
双重判定：调用上下文（UI 构造/日志/对话框）+ 文本特征（句子/短语），
并用功能性黑名单（签名/DSL/标识符/哈希/路径）排除不可改的字符串。
"""
import os, re, sys, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrap_i18n import scan_literals  # noqa: E402  状态机：正确处理注释与字符字面量

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
SRC = os.path.join(BASE, "src", "main", "java")
OUT = os.path.join(BASE, "analysis")

# 匹配 Java 字符串字面量（含转义），跳过字符字面量
STR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')

# ---------- 功能性黑名单 ----------
RE_JVM_DESC = re.compile(r'^\(?\[*([A-Za-z_$][\w$]*/)*[A-Za-z_$][\w$]*;?(\(|\[|;|$)')
RE_SIG = re.compile(r'\(.*\).*;?$')                      # 方法签名 (Ljava/lang/String;)V
RE_FIELD_DESC = re.compile(r'^\[*([A-Za-z_$][\w$]*/)+[A-Za-z_$][\w$]*;$|^\[*[ZBCSIJFD]$')  # 字段描述符
RE_LAYOUT = re.compile(r'^[A-Za-z_$][\w$]*(\.[a-zA-Z]+)?=')  # 布局 DSL
# 跨行/多重的布局 DSL 赋值，如 higherLevelExcludeChk.left = annotatedByLbl.left;...
RE_LAYOUT_ATTR = re.compile(r'^[\w$]+(\.[\w$]+)+\s*=')
RE_IDENT = re.compile(r'^[A-Za-z_$][\w$]*$')              # 纯标识符
RE_CONST = re.compile(r'^[A-Z][A-Z0-9_]*$')               # 常量名
RE_CAMEL = re.compile(r'^[a-z][A-Za-z0-9]*$')             # 驼峰标识符
RE_HEX = re.compile(r'^[0-9a-fA-F]{12,}$')                # 哈希
RE_PATH = re.compile(r'^[/\w.$*?\\-]+$')                  # 路径/内部名
RE_FILE = re.compile(r'^[\w./\\$-]+\.(ser|class|jar|zip|xml|html|png|gif|properties|txt|java|json)$', re.I)
RE_EXT = re.compile(r'^\*?\.\w{1,6}$')
RE_UNICODE_ESC = re.compile(r'\\u[0-9a-fA-F]{4}')
RE_ENCODED = re.compile(r'^[A-Za-z0-9_\'~+.,()\[\]{}<>/\\=!@#$%^&*-]{40,}$')  # 加密/编码数据
RE_KEYWORD = re.compile(r'^(abstract|assert|boolean|break|byte|case|catch|char|class|const|'
                        r'continue|default|do|double|else|enum|extends|final|finally|float|for|'
                        r'goto|if|implements|import|instanceof|int|interface|long|native|new|'
                        r'package|private|protected|public|return|short|static|strictfp|super|'
                        r'switch|synchronized|this|throw|throws|transient|try|void|volatile|'
                        r'while|true|false|null|var|record|yield|sealed|permits)$')
RE_MODIFIER = re.compile(r'^[!]?(public|private|protected|static|final|synchronized|volatile|'
                         r'transient|native|abstract|strictfp|interface|enum|annotation|'
                         r'bridge|varargs|synthetic|mandated|enum|record)$')
RE_SCRIPT_PAT = re.compile(r'^\s*[\w$.*<>()\[\]{}|^+\-]+\s+(and|or|not|xor|andnot)\s')  # 脚本排除模式
# ZKM Script 语句片段：会被写进生成的脚本文件，翻译会破坏脚本语法
ZKM_KEYWORDS = (r'exclude|trimExclude|obfuscate|openClass|classpath|saveAll|archive|saveAs|'
                r'delete|print|changeLog|obfuscateFlow|stringEncryption|encryptIntegerConstants|'
                r'encryptLongConstants|obfuscateReferences|obfuscateParameters|changePackage|'
                r'changeClass|changeMethod|changeField|assumeRuntimeVersion|setClassPath|'
                r'trim|excludeParam|obfuscateNames|excludeClass|include')
RE_SCRIPT_STMT = re.compile(r'^\s*(?:' + ZKM_KEYWORDS + r')\b')
# ZKM Script 模式语法：*.* / ^* / <link> 等通配与链接语法
RE_SCRIPT_SYNTAX = re.compile(r'\*|\.<link>|<link>')
# 版权声明与产品/公司名保持原文
RE_COPYRIGHT = re.compile(r'Copyright\s+\d{4}|All rights reserved|ACN\s+\d+|ABN\s+\d+|Zelix Pty Ltd', re.I)
RE_PRODUCT_NAME = re.compile(r'^(Zelix\s+)?KlassMaster(\s+TM)?$|^Zelix$|^ZKM$|^ZKM Script$|^ProGuard$', re.I)
# JAR Manifest 属性名（如 Launcher-Agent-Class:）
RE_MANIFEST_ATTR = re.compile(r'^[A-Z][A-Za-z0-9]*(-[A-Za-z0-9]+)+:?$')

def is_hard_functional(s):
    """任何上下文下都不能翻译的功能性字符串。"""
    t = s.strip()
    if len(t) < 2:
        return True
    if RE_SIG.search(t) and ('/' in t or ';' in t or t.startswith('(')):
        return True
    if RE_FIELD_DESC.match(t):
        return True
    if RE_LAYOUT.match(t) or RE_LAYOUT_ATTR.match(t):
        return True
    if RE_HEX.match(t):
        return True
    if RE_FILE.match(t) or RE_EXT.match(t):
        return True
    if RE_UNICODE_ESC.search(t):
        return True
    if RE_ENCODED.match(t):
        return True
    # 脚本语句片段（写入生成的脚本文件）不可翻译
    if RE_SCRIPT_STMT.match(t) and RE_SCRIPT_SYNTAX.search(t):
        return True
    # 版权声明、产品名与公司名保持原文
    if RE_COPYRIGHT.search(t) or RE_PRODUCT_NAME.match(t):
        return True
    if RE_MANIFEST_ATTR.match(t):
        return True
    return False


def is_functional(s):
    """在非 UI 上下文下视为功能性的字符串（标识符、常量名、路径等）。

    注意：UI 组件构造/文本设置/日志等强上下文中不能套用这些规则，
    否则 Cancel、Next、Error 这类单个单词的界面标签会被误杀。
    """
    if is_hard_functional(s):
        return True
    t = s.strip()
    if RE_IDENT.match(t) or RE_CONST.match(t) or RE_CAMEL.match(t):
        return True
    if RE_MODIFIER.match(t):
        return True
    if RE_KEYWORD.match(t):
        return True
    # 脚本排除模式需同时含逻辑运算符与模式语法（*、<link> 等），
    # 否则 "Missing or empty ..." 里的 or 会被误判为脚本逻辑词
    if RE_SCRIPT_PAT.match(t) and RE_SCRIPT_SYNTAX.search(t):
        return True
    # 无空格的点分/斜杠路径、内部名、属性名
    if RE_PATH.match(t) and ' ' not in t:
        return True
    return False

# ---------- 上下文：强信号 ----------
UI_WIDGETS = (r'JMenu|JMenuItem|JLabel|JButton|JCheckBox|JRadioButton|JTabbedPane|'
              r'JTextField|JTextArea|JPasswordField|JComboBox|JList|JTable|JDialog|JFrame|'
              r'JOptionPane|TitledBorder|ImageIcon|JRadioButtonMenuItem|JCheckBoxMenuItem')
UI_METHODS = (r'setText|setTitle|setToolTipText|setLabel|setMnemonic|setAccessibleName|'
              r'showMessageDialog|showConfirmDialog|showInputDialog|showOptionDialog|'
              r'showMessage|showWarning|showError|'
              r'logWarning|logError|logMessage|logInfo|logDebug|fatal|error|warn|message|'
              r'logWarningInternal|logErrorInternal|errorWithDetails|fatalErrorWithDetails|'
              r'addItem|addTab|addElement|setStatus|setProgress')
# 项目自定义 UI 组件的类名后缀（Prompt/Dialog/Frame/Panel 等）
UI_SUFFIX = (r'Prompt|Dialog|Frame|Panel|Label|Button|Field|List|View|Box|Area|Table|'
             r'Tree|Tab|Pane|Menu|Item|CheckBox|RadioButton|Text|Editor|Selector|'
             r'Chooser|Browser|Splitter|Scroll|ToolBar|StatusBar|Component|Container')
UI_CTX = re.compile(
    r'(?:new\s+(?:' + UI_WIDGETS + r')\s*\(|(?:' + UI_METHODS + r')\s*\()\s*$'
    # 自定义 UI 组件构造：允许字符串出现在任意参数位置（括号未闭合）
    r'|new\s+[A-Z]\w*(?:' + UI_SUFFIX + r')\s*\([^()]*$'
    # 已包装过的字面量
    r'|I18n\s*\.\s*t\s*\(\s*$'
)
# 弱信号：赋值给变量/字段
ASSIGN_CTX = re.compile(r'(?:String\s+\w+|[\w.]+)\s*=\s*$')

WORD_RE = re.compile(r'[A-Za-z]{2,}')

def word_count(s):
    return len(WORD_RE.findall(s))

def classify(text, ctx):
    """返回 (是否面向用户, 置信度, 理由)"""
    s = text.strip()
    strong = bool(UI_CTX.search(ctx))
    weak = bool(ASSIGN_CTX.search(ctx))

    # 硬功能性内容在任何上下文都不翻译
    if is_hard_functional(s):
        return False, 0, "硬功能性"

    # 强 UI 上下文：按钮/标签/菜单/日志等，短标签也要收录
    if strong:
        return True, 3, "强UI上下文"

    if is_functional(s):
        return False, 0, "功能性模式"

    wc = word_count(s)
    # 完整句子：多词 + 空格/标点
    sentence = wc >= 3 and (' ' in s or s.endswith(('.', '?', '!', ':')))
    # 短语标签：1-4 词，首字母大写或全大写
    label = 1 <= wc <= 4 and re.match(r'^[A-Z]', s) and '\n' not in s

    if sentence:
        return True, 2, "句子特征"
    if weak and label:
        return True, 1, "弱上下文+标签特征"
    if label and wc >= 2 and ' ' in s:
        return True, 1, "标签特征"
    return False, 0, "特征不足"

def analyze_file(path, rel):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    out = []
    for start, end, s in scan_literals(text):
        if not s or not re.search(r'[A-Za-z]', s):
            continue
        line = text.count("\n", 0, start) + 1
        # 上下文：取字面量前 90 个字符
        ctx = text[max(0, start - 90):start].replace("\n", " ")
        ok, conf, reason = classify(s, ctx)
        if ok:
            out.append({
                "file": rel.replace("\\", "/"),
                "line": line,
                "text": s,
                "conf": conf,
                "reason": reason,
                "ctx": ctx[-60:],
            })
    return out

def main():
    records = []
    for root, dirs, files in os.walk(SRC):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, SRC)
            records.extend(analyze_file(p, rel))

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "candidates.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=1)

    print(f"候选（面向用户）总数: {len(records)}")
    print(f"去重唯一文本: {len(set(r['text'] for r in records))}")
    print("\n按置信度:")
    for c in (3, 2, 1):
        sub = [r for r in records if r["conf"] == c]
        print(f"  置信度{c}: {len(sub)} 条 / {len(set(r['text'] for r in sub))} 唯一")

    pkg = collections.Counter("/".join(r["file"].split("/")[:4]) for r in records)
    print("\n按目录分布:")
    for k, v in pkg.most_common(25):
        print(f"  {v:5d}  {k}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 tooltip_zh_CN.properties。

Java 8 的 PropertyResourceBundle 以 ISO-8859-1 读取 properties，
因此所有非 ASCII 字符写成 \\uXXXX 转义，保证任何 JDK 版本下都正确。
"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
SRC = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "tooltip.properties")
DST = os.path.join(BASE, "src", "main", "resources", "com", "zelix", "tooltip_zh_CN.properties")

TRANSLATION = {
    "PREVIOUS_SCREEN": "返回上一个窗口",
    "OK_TRIM_EXCLUDE": "接受当前的裁剪排除项",
    "TEST_TRIM_EXCLUDE": "测试当前的裁剪排除项",
    "SKIP_TO_NEXT": "跳过此步骤",
    "CANCEL_DIALOG": "取消此对话框",
    "SCREEN_HELP": "查看此窗口的帮助",
    "ADD_EXCLUSION_PARAM": "添加排除参数",
    "MODIFY_EXCLUSION_PARAM": "修改选中的排除参数",
    "DELETE_EXCLUSION_PARAM": "删除选中的排除参数",
    "CURRENT_EXCLUSION_PARAMS": "当前的排除参数",
    "EXPLAIN_SELECTED_EXCLUSION_PARAM": "选中排除参数的说明",
    "EXPLAIN_EXCLUSION_PARAM": "目前为止排除参数的说明",
    "ADD_INCLUSION_PARAM": "添加包含参数",
    "MODIFY_INCLUSION_PARAM": "修改选中的包含参数",
    "DELETE_INCLUSION_PARAM": "删除选中的包含参数",
    "CURRENT_INCLUSION_PARAMS": "当前的包含参数",
    "EXPLAIN_SELECTED_INCLUSION_PARAM": "选中包含参数的说明",
    "EXPLAIN_INCLUSION_PARAM": "目前为止包含参数的说明",
    "OK_EXCLUDE": "接受当前的排除项",
    "OK_INCLUDE": "接受当前的包含项",
    "OPEN_SELECTED_LIST": "已选中的文件夹和归档文件",
    "OPEN_ADD_SELECTION": "将选中项添加到列表",
    "OPEN_ADD_SELECTION_PLUS": "将选中项及其所有子文件夹添加到列表",
    "OPEN_REMOVE_SELECTION": "移除选中项",
    "OPEN_REMOVE_SELECTION_PLUS": "移除所有项",
    "OK_OPEN": "打开选中文件夹和归档文件中的类",
    "OK_PROCEED": "进入下一步",
    "BROWSER_FIELD_LIST": "类的字段",
    "BROWSER_METHOD_LIST": "类的方法",
    "BROWSER_CONSTANTS_LIST": "类的常量",
    "BROWSER_CLASS_HIERARCHY": "已打开的类（按层次结构排列）",
    "BROWSER_CLASS_PROPERTIES": "选中类的属性",
    "BROWSER_VIEW_CLASS": "选中类的高级定义",
    "BROWSER_VIEW_FIELD": "选中字段的定义",
    "BROWSER_VIEW_METHOD": "选中方法的汇编代码",
    "CHANGE_DESC": "应用更改",
    "RESTORE_DESC": "撤销更改",
    "ACCESS_MODIFIERS": "访问修饰符",
    "PERFORM_TRIM": "执行裁剪",
    "SELECT_CHANGE_LOG_IN": "选择输入变更日志",
    "SELECT_CHANGE_LOG_OUT": "选择输出变更日志",
    "PERFORM_OBFUSCATE": "执行混淆",
    "CLASSPATH_MSG": "Zelix KlassMaster 将使用的类路径。",
    "REMOVE_FROM_CLASSPATH": "从当前类路径中移除选中项",
    "MOVE_UP_IN_LIST": "上移选中项",
    "MOVE_DOWN_IN_LIST": "下移选中项",
    "BROWSE_CLASSPATH": "浏览新的类路径项",
    "ADD_CLASSPATH": "将文件添加到类路径",
    "SET_CLASSPATH": "设置 Zelix KlassMaster 类路径",
    "PARAMETER_COMPLETE": "参数已完成",
    "CONTAINING_PACKAGE_PART_OF_PARAM": "所在包规范",
    "CONTAINING_CLASS_PART_OF_PARAM": "所在类规范",
    "CLASS_PART_OF_PARAM": "类规范",
    "METHOD_PART_OF_PARAM": "方法规范",
    "FIELD_PART_OF_PARAM": "字段规范",
    "CLASS_SUFFIX_PART_OF_PARAM": "类链接前缀和后缀规范",
    "CHANGELOG_FLD_CHANGELOG_TRANSLATE": "包含旧名称到新名称映射的变更日志",
    "PROGUARD_SCRIPT_FLD_PROGUARD_SCRIPT_TRANSLATE": "ProGuard 配置文件名",
    "PROGUARD_AREA_PROGUARD_SCRIPT_TRANSLATE": "打开 ProGuard 配置文件或在此粘贴内容",
    "RESULTS_PROGUARD_SCRIPT_TRANSLATE": "转换后的 ZKM Script 将显示在此处",
    "OPEN_PROGUARD_SCRIPT_TRANSLATE": "选择要转换的 ProGuard 配置文件",
    "SAVE_PROGUARD_SCRIPT_TRANSLATE": "保存转换后的 ZKM Script",
    "CLASSPATH_CHK_CHANGELOG_TRANSLATE": "选中以使用混淆后字节码的类路径",
    "CLASSPATH_MSG_CHANGELOG_TRANSLATE": "用于查找并分析混淆后字节码的类路径。",
    "TRACE_CHANGELOG_TRANSLATE": "在此粘贴原始堆栈跟踪",
    "RESULTS_CHANGELOG_TRANSLATE": "转换后的堆栈跟踪将显示在此处",
    "BROWSE_CHANGELOG_TRANSLATE": "选择要使用的变更日志",
    "PASTE_CONTENTS": "粘贴剪贴板内容",
    "COPY_PROGUARD_SCRIPT_TRANSLATE": "将转换后的 ZKM Script 复制到剪贴板",
    "TRANSLATE_PROGUARD_SCRIPT_TRANSLATE": "转换 ProGuard 脚本",
    "COPY_CHANGELOG_TRANSLATE": "将转换后的堆栈跟踪复制到剪贴板",
    "BROWSE_BYTECODE_CHANGELOG_TRANSLATE": "指定混淆后字节码的路径",
    "BROWSE_BYTECODE_OK_CHANGELOG_TRANSLATE": "设置堆栈跟踪转换的类路径",
    "TRANSLATE_CHANGELOG_TRANSLATE": "转换堆栈跟踪",
    "SAVE_SCRIPT": "保存 ZKM Script",
    "SAVE_CLASSES": "将类保存到选中的文件夹",
    "EXCLUSION_APPLICATION_TYPE": "根据应用程序类型添加排除参数",
    "CURRENT_EXCLUDE_PARAM": "ZKM Script 格式的当前参数",
    "EXCLUDE_PACKAGE_NAMES_LIST": "添加排除参数到列表，用于排除包限定符",
    "EXCLUDE_MAIN_CLASS_NAME_LIST": "添加排除参数，用于排除全限定的 main 类名",
    "TRIM_EXCLUDE_MAIN_CLASS_LIST": "添加排除参数，用于排除入口点类",
    "HELP_EXIT": "关闭帮助",
    "HELP_BACK": "返回上一个帮助页",
    "HELP_FORWARD": "前进到下一个帮助页",
    "ADD_CHANGELOG": "添加变更日志",
    "REMOVE_CHANGELOG": "移除变更日志",
    "CHANGELOG_LIST": "变更日志列表（至少指定一个）",
    "COPY_TEXT": "将文本复制到剪贴板",
    "IMPORT_DIALOG": "从文件导入列表",
    "EXPORT_DIALOG": "将列表导出到文件",
    "OPEN_NESTED": "打开已打开归档中嵌套的归档",
}


def escape_properties_value(s):
    """转义 properties 值中的特殊字符，非 ASCII 转为 \\uXXXX。"""
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 128:
            out.append(ch)
        else:
            out.append("\\u%04X" % ord(ch))
    return "".join(out)


def main():
    with open(SRC, encoding="utf-8") as f:
        lines = f.read().splitlines()

    out_lines = [
        "###########################################################",
        "# " + escape_properties_value("工具提示文本（简体中文）"),
        "# (c) Copyright 2011-2023 Zelix Pty Ltd (ACN 078 740 093) #",
        "###########################################################",
    ]

    seen = set()
    missing = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in stripped:
            continue
        key = stripped.split("=", 1)[0].strip()
        if key in seen:
            continue
        seen.add(key)
        if key not in TRANSLATION:
            missing.append(key)
            continue
        out_lines.append("%s = %s" % (key, escape_properties_value(TRANSLATION[key])))

    with open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out_lines) + "\n")

    extra = [k for k in TRANSLATION if k not in seen]
    print("已生成: %s" % DST)
    print("条目数: %d" % len(seen & set(TRANSLATION)))
    if missing:
        print("源文件中未翻译的键: %s" % missing)
    if extra:
        print("翻译表中多余的键: %s" % extra)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成补充翻译文件 zh_extra2.txt。

只收录真正的界面文本与消息；ZKM Script 语法、Java 关键字/修饰符、
脚本参数值、专有名词等一律不收录（运行时自动回退英文原文）。
"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
OUT = os.path.join(BASE, "analysis", "translate", "zh_extra2.txt")

# 英文原文 -> 中文译文（键必须与源码中的字面量完全一致，含首尾空格）
TRANSLATION = {
    # 窗口标题后缀
    " - Classpath": " - 类路径",
    " - Open Classes": " - 打开类",
    " - Select a Folder": " - 选择文件夹",
    " - Trim Exclusions": " - 裁剪排除项",
    # 消息片段（保持首尾结构以便拼接）
    " already exists.": " 已存在。",
    "\" clashes with ": "\" 与以下内容冲突：",
    "<access not specified>": "<未指定访问权限>",
    "Class ": "类 ",
    "Class not found.": "找不到类。",
    "Could not change parameter list in method '": "无法更改方法 ' 中的参数列表",
    "Could not create temporary file in '": "无法在 ' 中创建临时文件",
    "Could not rename method '": "无法重命名方法 '",
    "Could not update property '": "无法更新属性 '",
    "Did not remap line numbers in class '": "未重新映射类 ' 中的行号",
    "Does not support more complicated <n> syntax in '": "不支持在 ' 中使用更复杂的 <n> 语法",
    "Filters not supported in ProGuard '": "ProGuard ' 不支持过滤器",
    "Removed ": "已移除 ",
    # 菜单 / 按钮 / 标签
    "About": "关于",
    "About ": "关于 ",
    "Add": "添加",
    "Cancel": "取消",
    "Change": "更改",
    "Class": "类",
    "Classpath": "类路径",
    "Classpath...": "类路径...",
    "Close": "关闭",
    "Copy": "复制",
    "Delete": "删除",
    "Error": "错误",
    "Exit": "退出",
    "Export": "导出",
    "Field": "字段",
    "File": "文件",
    "Help": "帮助",
    "Import": "导入",
    "Method": "方法",
    "Modify": "修改",
    "Next": "下一步",
    "OK": "确定",
    "Obfuscate...": "混淆...",
    "Open": "打开",
    "Open...": "打开...",
    "Options": "选项",
    "Package": "包",
    "Paste": "粘贴",
    "Previous": "上一步",
    "Remove": "移除",
    "Restore": "还原",
    "Save": "保存",
    "Skip": "跳过",
    "Status": "状态",
    "Test": "测试",
    "Tools": "工具",
    "Translate": "转换",
    "Trim...": "裁剪...",
}

# 明确不翻译的类别（仅作记录，不写入翻译表）
NOT_TRANSLATED = [
    "ZKM Script 排除/包含模式语法（含 *.* 与 <link>）",
    "Java 关键字与访问修饰符（public/private/abstract/final 等，含 ! 前缀形式）",
    "脚本参数取值（none/light/normal/aggressive/heavy/true/false/delete/keep 等）",
    "专有名词（J2ME MIDlet、Mac OS、Windows NT/XP、ProGuard、ZKM.jar）",
    "调试标记（<token of kind N>）与日期格式、随机字符集",
    "方法签名与脚本语句示例",
]


def main():
    lines = ["%s\t%s" % (k, v) for k, v in TRANSLATION.items()]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    print("写入 %d 条补充翻译 -> %s" % (len(lines), OUT))
    print("\n明确保留英文的类别:")
    for item in NOT_TRANSLATED:
        print("  - %s" % item)


if __name__ == "__main__":
    main()

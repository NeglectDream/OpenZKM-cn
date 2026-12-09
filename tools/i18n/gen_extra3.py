#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成补充翻译 zh_extra3.txt：修复脚本逻辑词误判后新增的消息。"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 仓库根目录
OUT = os.path.join(BASE, "analysis", "translate", "zh_extra3.txt")

TRANSLATION = {
    ") or in its hierarchy. Such a reference occurs in class '": ") 或其继承层次中。该引用出现在类 '",
    "Analysis not yet implemented": "尚未实现分析",
    "Could not create directory \"": "无法创建目录 \"",
    "Could not delete '": "无法删除 '",
    "Could not determine element position at AALOAD": "无法确定 AALOAD 处的元素位置",
    "Could not determine element position at AALOAD : ": "无法确定 AALOAD 处的元素位置 : ",
    "Could not find field '": "无法找到字段 '",
    "Could not find java.lang.Object : '": "无法找到 java.lang.Object : '",
    "Could not find java/lang/Object": "无法找到 java/lang/Object",
    "Could not find method '": "无法找到方法 '",
    "Could not get contents of  '": "无法获取  ' 的内容",
    "Could not get read contents of  '": "无法读取  ' 的内容",
    "Could not identify bean class in : '": "无法识别 bean 类，位于 : '",
    "Could not open '": "无法打开 '",
    "Could not open ZipFile '": "无法打开 ZipFile '",
    "Could not process existing serialized classes : '": "无法处理已存在的序列化类 : '",
    "Could not read file '": "无法读取文件 '",
    "Could not rename '": "无法重命名 '",
    "Could not retain bean format for property '": "无法保留属性 ' 的 bean 格式",
    "Could not successfully parse '": "无法成功解析 '",
    "Could not update '": "无法更新 '",
    "Could not update method name \"": "无法更新方法名 \"",
    "Could not write to \"": "无法写入 \"",
    "Element or attribute has no name : '": "元素或属性没有名称 : '",
    "Entry not found in ": "在以下位置找不到条目：",
    "Expanded and preprocessed ProGuard style input. Any line numbers in error messages will refer to this content.":
        "已展开并预处理的 ProGuard 风格输入。错误消息中的行号均指向此内容。",
    "Folders and Java archive files": "文件夹和 Java 归档文件",
    "Instruction not handled 1) : ": "未处理的指令 1) : ",
    "Instruction not handled 2) : ": "未处理的指令 2) : ",
    "Instruction not handled: ": "未处理的指令: ",
    "Method not found in unopened class": "在未打开的类中找不到方法",
    "Missing or empty ProGuard configuration": "缺少或为空的 ProGuard 配置",
    "Missing or empty ZKM Script file name": "缺少或为空的 ZKM Script 文件名",
    "Node not a member of Tree": "节点不是 Tree 的成员",
    "Source and destination files are the same : '": "源文件和目标文件相同 : '",
    "String not terminated at the end of the line.": "字符串在行尾未终止。",
    "Wildcard not in final directory qualifier : '": "通配符不在最终目录限定符中 : '",
}

# 明确保留英文（不写入翻译表）
NOT_TRANSLATED = [
    "Java 修饰符及其 ! 前缀形式（!abstract、public、final 等）",
    "脚本参数取值（none/light/normal/aggressive/heavy/delete/keep 等）",
    "专有名词（J2ME MIDlet、Mac OS、Windows NT/XP、ProGuard、ZKM.jar）",
    "调试标记（<token of kind N>）、日期格式、随机字符集",
    "方法签名与脚本语句示例",
]


def main():
    lines = ["%s\t%s" % (k, v) for k, v in TRANSLATION.items()]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("写入 %d 条 -> %s" % (len(lines), OUT))
    print("\n保留英文的类别:")
    for item in NOT_TRANSLATED:
        print("  - %s" % item)


if __name__ == "__main__":
    main()

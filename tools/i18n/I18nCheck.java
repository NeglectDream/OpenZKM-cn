import com.zelix.i18n.I18n;

/** 验证用户反馈的「中英混杂 + 语序错误」消息链在运行时的实际输出。 */
public class I18nCheck {

    static int fail = 0;

    static void expect(String label, String actual, String mustNotContain, String... mustContain) {
        boolean ok = true;
        for (String s : mustContain) {
            if (!actual.contains(s)) {
                ok = false;
                System.out.println("  [缺失] " + label + " 应包含: " + s);
            }
        }
        if (mustNotContain != null && actual.contains(mustNotContain)) {
            ok = false;
            System.out.println("  [残留] " + label + " 仍含英文: " + mustNotContain);
        }
        System.out.println((ok ? "  OK   " : "  FAIL ") + label);
        System.out.println("       " + actual);
        if (!ok) {
            fail++;
        }
    }

    public static void main(String[] args) {
        String X = "org.bukkit.event.Event";
        String S = "void <init>()";
        String C = "org.bukkit.event.Event";
        String P = "D:\\MineCraft\\...\\ItemDamageEvent.class";

        // ClassRepository.java:198 的完整拼接链
        String lookup = I18n.t("looking for method '") + S
                + I18n.t("' in class '") + C
                + I18n.t("' which is referenced in class '") + P + "'";
        String contextBuffer = I18n.t(" while ") + lookup;
        String msg = I18n.t("Class '") + X + I18n.t("' not found") + contextBuffer
                + I18n.t(". Check the classpath option and reopen classes. (1a)");

        System.out.println("=== 用户反馈的消息链 ===");
        expect("ClassRepository (1a)", msg, "not found while",
                "未找到", "查找方法", "位于类", "它被类", "请检查类路径选项");

        // Hierarchy.java:939
        String h = I18n.t("Class '") + X + I18n.t("' not found while ") + lookup + ". (1)";
        System.out.println("=== Hierarchy (1) ===");
        expect("Hierarchy", h, "not found while", "未找到", "查找方法");

        // RenameFilterParameter.java:3555
        String r = "at line 12 while analysing 'RULE' : class '" + X
                + I18n.t("' not found while examining class '") + C + "'. (G)";
        System.out.println("=== RenameFilterParameter (G) ===");
        expect("examining", r, "not found while examining", "未找到", "检查类");

        // 基础 UI 词条
        System.out.println("=== 基础词条 ===");
        expect("Cancel", I18n.t("Cancel"), "Cancel", "取消");
        expect("Next", I18n.t("Next"), "Next", "下一步");

        // 复数标记必须映射为空串，否则会拼出「在模块s」「的版本为s」
        System.out.println("=== 复数标记 ===");
        expect("s 为空", I18n.t("s"), "s", "");
        String modulePlural = I18n.t(" in module") + I18n.t(2 > 1 ? "s '" : " '");
        expect("in module 复数", modulePlural, "s", "在模块");
        String msgPlural = I18n.t(" message") + I18n.t(2 > 1 ? "s" : "");
        expect("message 复数", msgPlural, "s", "条消息");
        // `count + " class" + (count == 1 ? "" : "es")` -> 「77 个类」
        String clsPlural = "77" + I18n.t(" class") + I18n.t(77 > 1 ? "es" : "");
        expect("class 复数", clsPlural, "classes", "77 个类");
        String modPlural = "5" + I18n.t(" module-info.class class") + I18n.t(5 > 1 ? "es" : "");
        expect("module-info 复数", modPlural, "es", "5 个 module-info.class 类");
        String verPlural = I18n.t(") has version") + I18n.t(2 > 1 ? "s" : "");
        expect("has version 复数", verPlural, "s", "的版本为");

        // not 片段：保留英文会拼出「显示 not 参数已混淆」
        System.out.println("=== not 片段 ===");
        String notMsg = I18n.t("' says ") + I18n.t("not ")
                + I18n.t("parameter obfuscated but '");
        expect("not 拼接", notMsg, "not ", "未参数已混淆");

        System.out.println(fail == 0 ? "\n全部通过" : "\n失败 " + fail + " 项");
        System.exit(fail == 0 ? 0 : 1);
    }
}

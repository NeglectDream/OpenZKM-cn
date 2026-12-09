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

        System.out.println(fail == 0 ? "\n全部通过" : "\n失败 " + fail + " 项");
        System.exit(fail == 0 ? 0 : 1);
    }
}

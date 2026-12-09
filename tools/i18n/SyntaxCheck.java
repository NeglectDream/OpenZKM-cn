import com.sun.source.tree.CompilationUnitTree;
import com.sun.source.util.JavacTask;

import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.StandardJavaFileManager;
import javax.tools.ToolProvider;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Stream;

/**
 * 纯语法检查：只做 parse，不做符号绑定，因此不需要类路径上的依赖。
 *
 * 用于验证「字符串字面量包装为 I18n.t(...)」这类改动没有破坏语法。
 * 误识别引号配对会导致替换位置落在非字面量上，parse 阶段即可暴露。
 */
public class SyntaxCheck {

    public static void main(String[] args) throws IOException {
        Path root = Paths.get(args.length > 0 ? args[0] : "src/main/java");
        List<File> files = new ArrayList<>();
        try (Stream<Path> s = Files.walk(root)) {
            s.filter(p -> p.toString().endsWith(".java"))
             .forEach(p -> files.add(p.toFile()));
        }
        System.out.println("待检查文件: " + files.size());

        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        DiagnosticCollector<JavaFileObject> diagnostics = new DiagnosticCollector<>();
        StandardJavaFileManager fm = compiler.getStandardFileManager(diagnostics, null, null);

        Iterable<? extends JavaFileObject> units = fm.getJavaFileObjectsFromFiles(files);
        JavacTask task = (JavacTask) compiler.getTask(
                null, fm, diagnostics, Arrays.asList("-proc:none"), null, units);

        int parsed = 0;
        for (CompilationUnitTree cu : task.parse()) {
            parsed++;
        }

        int errors = 0;
        for (Diagnostic<? extends JavaFileObject> d : diagnostics.getDiagnostics()) {
            if (d.getKind() == Diagnostic.Kind.ERROR) {
                errors++;
                if (errors <= 30) {
                    System.out.println("ERROR " + d.getSource()
                            + ":" + d.getLineNumber() + " " + d.getMessage(null));
                }
            }
        }

        System.out.println("已解析: " + parsed);
        System.out.println("语法错误: " + errors);
        fm.close();
        System.exit(errors == 0 ? 0 : 1);
    }
}

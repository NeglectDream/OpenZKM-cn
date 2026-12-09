package com.zelix.i18n;

import com.zelix.klassmaster.changelogs.MethodKey;
import com.zelix.klassmaster.changelogs.MethodMappingInfo;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.klassmaster.script.ScriptParser;
import com.zelix.klassmaster.script.statements.exclusion.ExcludeStatement;
import com.zelix.klassmaster.script.statements.exclusion.ObfuscateReferencesIncludeStatement;
import com.zelix.klassmaster.script.statements.exclusion.TrimExcludeStatement;
import com.zelix.klassmaster.script.statements.specifier.RenameFilterParameter;
import com.zelix.tools.excludes.DefaultExcludes;
import com.zelix.tools.parameterChanger.ParameterChangerExcludes;
import com.zelix.tools.proguardConfigurationTranslate.ProguardConfigUtils;
import com.zelix.tools.retrace.ChangeLogInput;
import com.zelix.tools.retrace.StacktraceElement;
import com.zelix.tools.retrace.lines.AbstractLineAnalyzer;
import com.zelix.tools.trim.TrimExcludes;
import com.zelix.ui.dataset.ParameterModel;
import com.zelix.utils.collections.MultiMap;
import org.junit.Test;

import java.io.BufferedReader;
import java.io.PrintWriter;
import java.io.StringReader;
import java.io.StringWriter;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Properties;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class LocaleInvariantTextTest {
    private final ScriptContext context = new ScriptContext(null, null, false, null, new PrintWriter(new StringWriter()));

    @Test
    public void generatedStatementsKeepAllRules() throws Exception {
        List<String> rules = Arrays.asList("public *.*", "*.* public *", "*.* public *(*)");
        assertEquals(3, Collections.list(TrimExcludeStatement.parseTrimExcludeStatement(
            TrimExcludeStatement.buildStatementText(rules, 12), context).getRenameFilterParameters()).size());
        assertEquals(3, Collections.list(ExcludeStatement.parseExcludeStatement(
            ExcludeStatement.buildStatementText(rules, 8), context).getRenameFilterParameters()).size());
        assertEquals(3, Collections.list(ObfuscateReferencesIncludeStatement.parseIncludeStatement(
            ObfuscateReferencesIncludeStatement.buildStatementText(rules, 27), context).getRenameFilterParameters()).size());
    }

    @Test
    public void linkSearchRuleCanBeParsedAfterSerialization() throws Exception {
        RenameFilterParameter rule = parseSearchRule("*.<link>_Stub search examples.api, examples.fallback");
        assertEquals(Arrays.asList("examples/api", "examples/fallback"), rule.searchPaths);
        assertEquals("*.<link>_Stub search examples.api, examples.fallback", rule.toRuleString());
        assertEquals(rule.searchPaths, parseSearchRule(new ParameterModel(rule).getRuleString()).searchPaths);
    }

    @Test
    public void proGuardTranslationPreservesContainingClause() {
        String script = ProguardConfigUtils.translateProGuardConfig(
            "-keepclasseswithmembers class example.Service { public void run(); }", new Properties());
        assertTrue(script, script.contains(" containing {"));
        new ScriptParser(new BufferedReader(new StringReader(script))).parseScript();
    }

    @Test
    public void builtInRulesCanBeParsed() throws Exception {
        for (String script : Arrays.asList(DefaultExcludes.DEFAULT_CLASSLIB_EXCLUDES,
                DefaultExcludes.DEFAULT_FRAMEWORK_EXCLUDES, DefaultExcludes.DEFAULT_MIDLET_EXCLUDES,
                DefaultExcludes.DEFAULT_FALLBACK_EXCLUDES, TrimExcludes.DEFAULT_CLASSLIB_EXCLUDES,
                TrimExcludes.DEFAULT_FRAMEWORK_EXCLUDES, TrimExcludes.DEFAULT_MIDLET_EXCLUDES,
                TrimExcludes.DEFAULT_PACKAGEINFO_EXCLUDES, TrimExcludes.DEFAULT_FALLBACK_EXCLUDES)) {
            new ScriptParser(new BufferedReader(new StringReader(script))).parseScript();
        }
        new ScriptParser(new BufferedReader(new StringReader("methodParameterChangesExclude"
            + ParameterChangerExcludes.DEFAULT_CHANGE_EXCLUSIONS))).parseDefaultMethodParameterChangesExcludeInput();
        new ScriptParser(new BufferedReader(new StringReader("methodParameterObfuscationExclude"
            + ParameterChangerExcludes.DEFAULT_OBFUSCATION_EXCLUSIONS))).parseDefaultMethodParameterObfuscationExcludeInput();
    }

    @Test
    public void retraceRecognizesEnglishJvmNullPointerMessage() {
        ChangeLogInput changeLog = new ChangeLogInput("test");
        changeLog.addClassMapping("A", "example.Service");
        MultiMap<MethodKey, MethodMappingInfo> methods = new MultiMap<>();
        methods.put(new MethodKey("run", "", "void", 0), new MethodMappingInfo("a"));
        changeLog.addMethodMappings("example.Service", methods);

        AbstractLineAnalyzer analyzer = new AbstractLineAnalyzer() { };
        analyzer.stacktraceElement = new StacktraceElement(
            "Exception in thread \"main\" java.lang.NullPointerException: Cannot invoke \"A.a()\" because \"obj\" is null");
        assertEquals("Exception in thread \"main\" java.lang.NullPointerException: Cannot invoke \"example.Service.run()\" because \"obj\" is null",
            analyzer.getTranslatedLine(1, changeLog, null).trim());
    }

    private RenameFilterParameter parseSearchRule(String rule) throws Exception {
        return ExcludeStatement.parseExcludeStatement("exclude " + rule + ";", context)
            .getRenameFilterParameters().nextElement();
    }
}

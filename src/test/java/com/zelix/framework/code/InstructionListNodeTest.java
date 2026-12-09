package com.zelix.framework.code;

import com.zelix.event.EventRegistry;
import com.zelix.framework.analyzer.MethodAnalyzer;
import com.zelix.framework.tree.ClasspathResource;
import com.zelix.framework.wrappers.ClassNode;
import com.zelix.framework.wrappers.MethodNode;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.repository.ClasspathManager;
import com.zelix.utils.collections.MultiMap;
import com.zelix.utils.collections.ThreeLevelMultiMap;
import com.zelix.utils.dataset.ByteDataBuffer;
import com.zelix.utils.references.AtomicReference;
import com.zelix.workspace.Workspace;
import org.junit.Test;

import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.Random;

import static org.junit.Assert.assertEquals;

public class InstructionListNodeTest {
    @Test
    public void doesNotReplaceGotoWhenFallThroughHasDifferentStackHeight() throws Exception {
        byte[] bytes = Files.readAllBytes(Paths.get(InstructionListNodeTest.class.getResource(
            "InstructionListNodeTest$Fixture.class").toURI()));
        PrintWriter log = new PrintWriter(new StringWriter());
        ClassNode node = new ClassNode(ByteDataBuffer.fromBytes(bytes, false),
            ClasspathResource.createSynthetic("Fixture.class"), new AtomicReference<>(),
            new EventRegistry(), log, log, new ThreeLevelMultiMap<>());
        MethodNode method = (MethodNode) Arrays.stream(node.getMethods())
            .filter(candidate -> candidate.getName().equals("withFallback")).findFirst().get();
        ClasspathManager classpath = new ClasspathManager("");
        Workspace workspace = new Workspace(new AtomicReference<>(), classpath, false, false, false, false, null);
        ScriptContext context = new ScriptContext(workspace, classpath, false, null, log);
        Map<InstructionListNode, MethodAnalyzer> analyzers = new HashMap<>();
        try {
            assertEquals(0, method.getInstructionList().analyzeControlFlow(new MultiMap<>(),
                workspace.getTypeResolver(), context, workspace, 1, 1, false, true, analyzers, new Random(1)));
        } finally {
            analyzers.values().forEach(MethodAnalyzer::release);
            workspace.cleanup();
        }
    }

    private static class Fixture {
        static String withFallback(String input) {
            return input == null ? "fallback" : input;
        }
    }
}

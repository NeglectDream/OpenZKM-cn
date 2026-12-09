package com.zelix.workspace.writer;

import com.zelix.event.EventRegistry;
import com.zelix.exceptions.MethodAnalyzerException;
import com.zelix.exceptions.ProcessingException;
import com.zelix.framework.hierarchy.ClassHierarchy;
import com.zelix.framework.hierarchy.TypeResolver;
import com.zelix.framework.tree.ClasspathResource;
import com.zelix.framework.wrappers.ClassNode;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.utils.collections.ThreeLevelMultiMap;
import com.zelix.utils.dataset.ByteDataBuffer;
import com.zelix.utils.references.AtomicReference;
import org.junit.Test;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.PrintWriter;
import java.io.StringWriter;

import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class WorkspaceWriterTest {
    @Test
    public void failedClassGenerationPreservesAnalyzerError() throws IOException {
        MethodAnalyzerException original = new MethodAnalyzerException("test stack height mismatch", "buildInfo(java.lang.String)");
        PrintWriter log = new PrintWriter(new StringWriter());
        ClassNode classNode = new ClassNode(ByteDataBuffer.fromBytes(fixtureBytes(), false),
            ClasspathResource.createSynthetic("Fixture.class"), new AtomicReference<>(),
            new EventRegistry(), log, log, new ThreeLevelMultiMap<>()) {
            @Override
            public void write(DataOutputStream output, TypeResolver resolver, ClassHierarchy hierarchy, ScriptContext context) {
                throw original;
            }
        };

        ProcessingException failure = assertThrows(ProcessingException.class, () ->
            WorkspaceWriter.generateClassBytes(new ClassNode[]{classNode}, null, null, null));
        assertSame(original, failure.getCause());
        assertTrue(failure.getMessage().contains("test stack height mismatch"));
        assertTrue(failure.getMessage().contains("buildInfo(java.lang.String)"));
    }

    private byte[] fixtureBytes() throws IOException {
        try (InputStream source = Fixture.class.getResourceAsStream("WorkspaceWriterTest$Fixture.class")) {
            ByteArrayOutputStream buffer = new ByteArrayOutputStream();
            byte[] chunk = new byte[1024];
            int count;
            while ((count = source.read(chunk)) != -1) {
                buffer.write(chunk, 0, count);
            }
            return buffer.toByteArray();
        }
    }

    private static class Fixture { }
}

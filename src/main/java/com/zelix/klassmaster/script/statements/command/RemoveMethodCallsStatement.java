package com.zelix.klassmaster.script.statements.command;

import com.zelix.i18n.I18n;
import com.zelix.exceptions.ProcessingException;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.klassmaster.script.base.AbstractScriptNode;
import com.zelix.klassmaster.script.base.ScriptNode;
import com.zelix.klassmaster.script.statements.base.ScriptCommand;
import com.zelix.logging.LogContextLogger;
import com.zelix.utils.function.EmptyConsumer;
import com.zelix.workspace.Workspace;
import java.io.PrintWriter;

public class RemoveMethodCallsStatement extends ScriptCommand {
	public RemoveMethodCallsStatement(int nodeType) {
		super(nodeType);
	}

	@Override
	public void parseArguments(ScriptNode parent, ScriptContext scriptContext) {
		int initialMessageCount = scriptContext.getMessageCount();
		int initialWarningCount = scriptContext.getWarningCount();
		int initialErrorCount = scriptContext.getErrorCount();
		this.executeCommand(scriptContext, initialMessageCount, initialWarningCount, initialErrorCount);
	}

	@Override
	public String getCommandName() {
		return "removeMethodCalls";
	}

	@Override
	protected void executeCommand(ScriptContext scriptContext, int initialMessageCount, int initialWarningCount, int initialErrorCount) {
		Workspace workspace = scriptContext.getWorkspace();
		if (!workspace.hasWorkspaceClasses()) {
			scriptContext.logFatalError(I18n.t("Attempt to use \"") + this.getCommandName() + I18n.t("\" statement at line ") + this.getLineNumber() + I18n.t(" before opening classes"));
		} else if (workspace.isEmpty()) {
			scriptContext.logFatalError(I18n.t("Attempt to use \"") + this.getCommandName() + I18n.t("\" statement at line ") + this.getLineNumber() + I18n.t(" with no classes opened"));
		} else if (!workspace.isErrorEmpty()) {
			scriptContext.logFatalError(I18n.t("Attempt to use \"") + this.getCommandName() + I18n.t("\" statement at line ") + this.getLineNumber() + I18n.t(" with unusable classes : ") + workspace.getError());
		} else if (!workspace.hasClasses()) {
			scriptContext.logMessage(
				I18n.t("Only module-info.class classes opened. Statement \"") + this.getCommandName() + I18n.t("\" statement at line ") + this.getLineNumber() + I18n.t(" will have no effect.")
			);
			return;
		}

		PrintWriter writer = scriptContext.getWriter();
		String logMessage = AbstractScriptNode.getTimestampPrefix() + I18n.t(" Removing method calls...");
		writer.println(logMessage);
		System.out.println(logMessage);
		LogContextLogger logger = new LogContextLogger(scriptContext, AbstractScriptNode.getTimestampPrefix().length());
		EmptyConsumer emptyConsumer = EmptyConsumer.create();

		try {
			workspace.performRemoveMethodCallAnalysis(scriptContext.getRemoveMethodCallsIncludeStatements(), scriptContext.getRemoveMethodCallsExcludeStatements(), logger, emptyConsumer, null, scriptContext);
		} catch (ProcessingException processingException) {
			scriptContext.logFatalError(processingException.getMessage());
		}

		this.reportCountChanges(scriptContext, initialMessageCount, initialWarningCount, initialErrorCount, I18n.t("while executing"));
	}
}

package com.zelix.klassmaster.script.statements.command;

import com.zelix.i18n.I18n;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.klassmaster.script.base.AbstractScriptNode;
import com.zelix.klassmaster.script.base.ScriptNode;
import com.zelix.klassmaster.script.statements.base.ScriptCommand;
import java.io.PrintWriter;

public class ResetObfuscateExceptionsExclusionsStatement extends ScriptCommand {
	public ResetObfuscateExceptionsExclusionsStatement(int nodeType) {
		super(nodeType);
	}

	@Override
	public String getCommandName() {
		return "resetObfuscateExceptionsExclusions";
	}

	@Override
	public void parseArguments(ScriptNode parent, ScriptContext scriptContext) {
		this.executeCommand(scriptContext, scriptContext.getMessageCount(), scriptContext.getWarningCount(), scriptContext.getErrorCount());
	}

	@Override
	protected void executeCommand(ScriptContext scriptContext, int initialMessageCount, int initialWarningCount, int initialErrorCount) {
		PrintWriter writer = scriptContext.getWriter();
		String logMessage = AbstractScriptNode.getTimestampPrefix() + I18n.t(" Resetting exception obfuscation exclusions...");
		writer.println(logMessage);
		System.out.println(logMessage);
		scriptContext.clearObfuscateExceptionsExclusions();
	}
}

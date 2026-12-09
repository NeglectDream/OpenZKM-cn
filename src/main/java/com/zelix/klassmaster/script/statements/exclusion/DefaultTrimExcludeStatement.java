package com.zelix.klassmaster.script.statements.exclusion;

import com.zelix.i18n.I18n;
import com.zelix.klassmaster.script.ScriptContext;
import com.zelix.klassmaster.script.statements.base.ExclusionInclusionStatement;

public class DefaultTrimExcludeStatement extends ExclusionInclusionStatement {
	public DefaultTrimExcludeStatement(int nodeType) {
		super(nodeType);
	}

	@Override
	public String getCommandName() {
		return I18n.t("default trim exclude");
	}

	@Override
	protected void printStatementMessage(ScriptContext scriptContext) {
	}

	@Override
	protected void executeCommand(ScriptContext scriptContext, int initialMessageCount, int initialWarningCount, int initialErrorCount) {
	}
}

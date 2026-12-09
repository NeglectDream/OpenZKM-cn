package com.zelix.tools.proguardConfigurationTranslate.commands;

import com.zelix.i18n.I18n;
import com.zelix.tools.proguardConfigurationTranslate.ProguardScriptTranslator;
import com.zelix.tools.proguardConfigurationTranslate.base.KeepCommand;
import com.zelix.tools.proguardConfigurationTranslate.parser.QuotedStringNode;

public class Include extends KeepCommand {
	public Include(int commandId) {
		super(commandId);
	}

	@Override
	public String getProguardCommandName() {
		return "-include";
	}

	@Override
	protected void executeCommand(ProguardScriptTranslator scriptTranslator, int initialMessageCount, int initialWarningCount, int initialErrorCount) {
		scriptTranslator.logSpecialError(
			I18n.t("ProGuard command '")
				+ this.getProguardCommandName()
				+ I18n.t("' should have already been expanded : '")
				+ (this.getChildrenCount() > 0 ? ((QuotedStringNode)this.getChild(0)).getValue() : "")
				+ "'"
		);
	}
}

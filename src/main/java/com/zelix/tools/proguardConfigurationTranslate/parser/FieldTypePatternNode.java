package com.zelix.tools.proguardConfigurationTranslate.parser;

import com.zelix.i18n.I18n;
import com.zelix.tools.proguardConfigurationTranslate.ProguardNode;
import com.zelix.tools.proguardConfigurationTranslate.ProguardScriptTranslator;

public class FieldTypePatternNode extends StringValueNode {
	public FieldTypePatternNode(int commandId) {
		super(commandId);
	}

	@Override
	public final void parseArguments(ProguardNode parent, ProguardScriptTranslator scriptTranslator) {
		scriptTranslator.logWarning(I18n.t("Invalid syntax. Field type '") + this.getValue() + I18n.t("' appears with '<fields>'. Field type ignored."));
	}
}

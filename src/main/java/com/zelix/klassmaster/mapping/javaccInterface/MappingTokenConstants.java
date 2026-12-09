package com.zelix.klassmaster.mapping.javaccInterface;
import com.zelix.i18n.I18n;


public interface MappingTokenConstants {
	String[] tokenImage = new String[]{
		"<EOF>",
		"\" \"",
		"\"\\t\"",
		"\"\\f\"",
		"\"//\"",
		I18n.t("<token of kind 5>"),
		"\"/*\"",
		"<SINGLE_LINE_COMMENT>",
		"\"*/\"",
		"\"*/\"",
		"<token of kind 10>",
		"\"\\ufeff\"",
		"\"\\n\"",
		"\"\\r\"",
		"\"(\"",
		"\")\"",
		"\"[\"",
		"\"]\"",
		"\",\"",
		"\"/\"",
		"\".\"",
		"\":\"",
		"\"->\"",
		"\"<init>\"",
		"\"<clinit>\"",
		"\"package-info\"",
		"\"\\\"\"",
		"\"\\\"\"",
		I18n.t("<token of kind 28>"),
		"<INTEGER_LITERAL>",
		"<NAME>"
	};
}

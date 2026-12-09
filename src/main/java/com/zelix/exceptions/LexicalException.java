package com.zelix.exceptions;

import com.zelix.i18n.I18n;
import com.zelix.klassmaster.config.Options;
import com.zelix.klassmaster.constant.CopyrightConstants;
import com.zelix.klassmaster.script.ZKMScriptTokenList;

public class LexicalException extends Error implements ZKMScriptTokenList {
	protected static String lineSeparator = Options.lineSeparator;
	public int errorCode;

	public LexicalException(boolean eofSeen, int lexState, int errorLine, int errorColumn, String errorAfter, char curChar, int errorCode) {
		this(formatLexicalErrorMessage(eofSeen, lexState, errorLine, errorColumn, errorAfter, curChar), errorCode);
	}

	public LexicalException(String message, int errorCode) {
		super(message);
		this.errorCode = errorCode;
	}

	protected static String formatLexicalErrorMessage(boolean eofSeen, int lexState, int errorLine, int errorColumn, String errorAfter, int curChar) {
		String lexStateDescription = null;
		String detailMessage = null;
		switch (lexState) {
			case 0:
				break;
			case 1:
			case 2:
			case 3:
				lexStateDescription = "comment";
				break;
			case 4:
				lexStateDescription = I18n.t("string literal");
				if (curChar == 10 || curChar == 13) {
					detailMessage = I18n.t("String not terminated at the end of the line.");
				}
				break;
			default:
				lexStateDescription = I18n.t("unknown lexical state");
		}

		return CopyrightConstants.NAME + I18n.t(" encountered ")
			+ (eofSeen ? I18n.t("unexpected <EOF> ") : "\"" + escapeString(String.valueOf((char)curChar)) + I18n.t("\" (ascii ") + curChar + "),")
			+ lineSeparator
			+ I18n.t("\tat line ")
			+ errorLine
			+ I18n.t(", column ")
			+ errorColumn
			+ (eofSeen ? "" : lineSeparator + I18n.t("\tafter : \"") + escapeString(errorAfter) + "\"")
			+ lineSeparator
			+ I18n.t("LEXICAL ERROR ")
			+ (lexStateDescription == null ? "" : I18n.t("while inside a ") + lexStateDescription + ".")
			+ (detailMessage == null ? "" : " " + detailMessage);
	}

	protected static final String escapeString(String value) {
		StringBuffer escapedBuffer = new StringBuffer();

		for (int i = 0; i < value.length(); i++) {
			switch (value.charAt(i)) {
				case '\u0000':
					break;
				case '\b':
					escapedBuffer.append("\\b");
					break;
				case '\t':
					escapedBuffer.append("\\t");
					break;
				case '\n':
					escapedBuffer.append("\\n");
					break;
				case '\f':
					escapedBuffer.append("\\f");
					break;
				case '\r':
					escapedBuffer.append("\\r");
					break;
				case '"':
					escapedBuffer.append("\\\"");
					break;
				case '\'':
					escapedBuffer.append("\\'");
					break;
				case '\\':
					escapedBuffer.append("\\\\");
					break;
				default:
					char currentChar;
					if ((currentChar = value.charAt(i)) >= ' ' && currentChar <= '~') {
						escapedBuffer.append(currentChar);
					} else {
						String hexCode = "0000" + Integer.toString(currentChar, 16);
						escapedBuffer.append("\\u" + hexCode.substring(hexCode.length() - 4, hexCode.length()));
					}
			}
		}

		return escapedBuffer.toString();
	}

	@Override
	public String getMessage() {
		switch (this.errorCode) {
			case 1:
			case 2:
			case 3:
				return CopyrightConstants.NAME + I18n.t(" internal parser error (") + this.errorCode + ")";
			default:
				return super.getMessage();
		}
	}
}

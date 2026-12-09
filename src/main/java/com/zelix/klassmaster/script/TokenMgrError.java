package com.zelix.klassmaster.script;
import com.zelix.i18n.I18n;


public class TokenMgrError extends Error {
	public int errorCode;

	public TokenMgrError(String message, int errorCode) {
		super(message);
		this.errorCode = errorCode;
	}

	public TokenMgrError(boolean eofSeen, int lexState, int errorLine, int errorColumn, String errorAfter, char curChar, int errorCode) {
		this(formatLexicalErrorMessage(eofSeen, lexState, errorLine, errorColumn, errorAfter, curChar), errorCode);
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
						String hexDigits = "0000" + Integer.toString(currentChar, 16);
						escapedBuffer.append("\\u" + hexDigits.substring(hexDigits.length() - 4, hexDigits.length()));
					}
			}
		}

		return escapedBuffer.toString();
	}

	protected static String formatLexicalErrorMessage(boolean eofSeen, int lexState, int errorLine, int errorColumn, String errorAfter, int curChar) {
		return I18n.t("Lexical error at line ")
			+ errorLine
			+ I18n.t(", column ")
			+ errorColumn
			+ I18n.t(".  Encountered: ")
			+ (eofSeen ? "<EOF> " : "\"" + escapeString(String.valueOf((char)curChar)) + "\" (" + curChar + "), ")
			+ I18n.t("after : \"")
			+ escapeString(errorAfter)
			+ "\"";
	}

	@Override
	public String getMessage() {
		return super.getMessage();
	}
}

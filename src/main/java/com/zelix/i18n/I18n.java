package com.zelix.i18n;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;

/**
 * 轻量级国际化支持。
 *
 * <p>翻译表以「英文原文」为键，因此未翻译的文本会自动回退为英文，不会出现空串。
 * 默认使用简体中文，可通过系统属性 {@code -Dzkm.language=en} 切换回英文。
 */
public final class I18n {
	/** 翻译表资源路径 */
	private static final String TABLE_RESOURCE = "/com/zelix/i18n/messages_zh_CN.properties";
	/** 语言覆盖用的系统属性 */
	public static final String LANGUAGE_PROPERTY = "zkm.language";

	private static final Map<String, String> TABLE = new HashMap<>();
	private static final boolean ENABLED;

	static {
		String language = System.getProperty(LANGUAGE_PROPERTY, "zh_CN");
		ENABLED = !language.toLowerCase(Locale.ROOT).startsWith("en");
		if (ENABLED) {
			loadTable();
		}
	}

	private static void loadTable() {
		try (InputStream in = I18n.class.getResourceAsStream(TABLE_RESOURCE)) {
			if (in == null) {
				return;
			}
			Properties properties = new Properties();
			properties.load(new InputStreamReader(in, StandardCharsets.UTF_8));
			for (String key : properties.stringPropertyNames()) {
				TABLE.put(key, properties.getProperty(key));
			}
		} catch (IOException ignored) {
			// 翻译表缺失或损坏时保持英文原文，不影响程序运行
		}
	}

	/**
	 * 将用于展示的英文原文翻译为当前语言。未收录的文本原样返回。
	 * 不用于脚本语法、文件格式标记或外部输入的匹配。
	 *
	 * @param english 英文原文
	 * @return 翻译后的文本，未收录时返回原文
	 */
	public static String t(String english) {
		if (!ENABLED || english == null) {
			return english;
		}
		String translated = TABLE.get(english);
		return translated != null ? translated : english;
	}

	/**
	 * 当前语言对应的 Locale，供 ResourceBundle 等标准机制使用。
	 */
	public static Locale locale() {
		return ENABLED ? Locale.SIMPLIFIED_CHINESE : Locale.ENGLISH;
	}

	/**
	 * 当前语言的资源目录后缀，中文为 {@code "zh"}，英文为空串。
	 */
	public static String resourceSuffix() {
		return ENABLED ? "zh/" : "";
	}

	private I18n() {
	}
}

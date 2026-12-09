package com.zelix.ui.filefilters;

import com.zelix.i18n.I18n;
import java.io.File;

public class TextFile extends FileFilterBase {
	private static String description = I18n.t("Text files (*.txt)");

	@Override
	public boolean accept(File pathname) {
		return pathname.isDirectory() || pathname.getName().endsWith(".txt");
	}

	@Override
	public String getDescription() {
		return description;
	}
}

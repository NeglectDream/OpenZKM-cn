package com.zelix.ui.filefilters;

import com.zelix.i18n.I18n;
import java.io.File;

public class AllFiles extends FileFilterBase {
	private static String description = I18n.t("All files (\"*.*\")");

	@Override
	public boolean accept(File pathname) {
		return true;
	}

	@Override
	public String getDescription() {
		return description;
	}
}

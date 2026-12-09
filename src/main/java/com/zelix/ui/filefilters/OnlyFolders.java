package com.zelix.ui.filefilters;

import com.zelix.i18n.I18n;
import java.io.File;

public class OnlyFolders extends FileFilterBase {
	private static String description = I18n.t("Only Folders");

	@Override
	public boolean accept(File pathname) {
		return pathname.isDirectory();
	}

	@Override
	public String getDescription() {
		return description;
	}
}

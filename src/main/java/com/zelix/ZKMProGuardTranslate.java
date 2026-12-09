package com.zelix;

import com.zelix.i18n.I18n;
import com.zelix.tools.proguardConfigurationTranslate.ProguardConfigUtils;
import com.zelix.utils.FileUtils;
import com.zelix.utils.TempFileManager;
import com.zelix.utils.references.AtomicReference;
import java.io.File;
import java.io.IOException;
import java.util.Properties;

public class ZKMProGuardTranslate {
	public static void main(String[] args) throws IOException {
		if (args.length != 2) {
			System.out.println(I18n.t("Usage: java com.zelix.ZKMProGuardTranslate <proguardConfigFileName> <outputFileName>"));
			System.exit(1);
		}

		File configFile = new File(args[0]);
		File outputFile = new File(args[1]);
		if (!configFile.exists() || configFile.isDirectory()) {
			System.out.println(I18n.t("File '") + configFile.getAbsolutePath() + I18n.t("' doesn't exist or is a directory"));
		} else if (outputFile.isDirectory()) {
			System.out.println(I18n.t("File '") + outputFile.getAbsolutePath() + I18n.t("' is a directory"));
		} else {
			String translatedConfig = ProguardConfigUtils.translateProGuardConfig(FileUtils.readToString(configFile), new Properties());
			AtomicReference<String> errorMessage = new AtomicReference<>();
			FileUtils.writeStringToFile(translatedConfig, outputFile, errorMessage);
			if (errorMessage.isNull()) {
				System.out.println(I18n.t("Translated contents of '") + configFile.getAbsolutePath() + I18n.t("' written to '") + outputFile.getAbsolutePath() + "'");
			} else {
				System.out.println(I18n.t("ERROR: '") + errorMessage.get() + "'");
			}
		}
	}

	public void close() {
		TempFileManager.cleanupOldTempFiles();
	}

	public String getTranslatedStackTrace(String configText) {
		return ProguardConfigUtils.translateProGuardConfig(configText, new Properties());
	}
}

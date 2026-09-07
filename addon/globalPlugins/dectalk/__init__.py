"""First-run prompt and automatic ROM loading for the DECtalk DTC-01 driver.

This module looks for the DECtalk firmware directly inside the NVDA add-on's 
ROMS folder path, logs discovered firmwares, and initializes the synthesizer 
seamlessly.
"""

import os
import subprocess
import globalPluginHandler
import gui
import wx
from logHandler import log
import addonHandler

try:
	addonHandler.initTranslation()
except Exception:
	def _(text):
		return text
	def ngettext(singular, plural, n):
		return singular if n == 1 else plural

try:
	from synthDrivers.dectalkDtc01 import (
		configuredRomDir, defaultRomDir, ensureConfigSpec,
		installedFirmwares, refreshRomDirs,
	)
	from synthDrivers.dectalkDtc01.emu import rom_loader
	_AVAILABLE = True
except Exception:
	log.error("DTC-01: synthesizer driver unavailable", exc_info=True)
	_AVAILABLE = False

try:
	from gui.message import MessageDialog, DialogType
	_HAVE_MESSAGE_DIALOG = True
except Exception:
	_HAVE_MESSAGE_DIALOG = False

_promptedThisSession = False

def _getCustomRomPath():
	"""Returns the fixed path inside the user's NVDA addons roaming directory."""
	try:
		import globalVars
		base = globalVars.appArgs.configPath
	except Exception:
		appdata = os.environ.get("APPDATA")
		if not appdata:
			return ""
		base = os.path.join(appdata, "nvda")
	# Target: C:\Users\<user>\AppData\Roaming\nvda\addons\dectalkDtc01\ROMS\dectalk
	return os.path.join(base, "addons", "dectalkDtc01", "ROMS", "dectalk")

def _openFolder(path):
	try:
		os.makedirs(path, exist_ok=True)
	except Exception:
		log.error("DTC-01: could not create %s" % path, exc_info=True)
		return False
	try:
		os.startfile(path)
		return True
	except Exception:
		try:
			subprocess.Popen(["explorer", path])
			return True
		except Exception:
			log.error("DTC-01: could not open %s" % path, exc_info=True)
			return False

def _firmwareLabel(version):
	try:
		return rom_loader.ROM_SETS[version].description
	except Exception:
		return version

def _logFirmwareStatus():
	"""Scans for firmwares, logs them clearly, and configures the hardcoded path."""
	if not _AVAILABLE:
		log.error("DTC-01: Driver not available, cannot scan ROMs.")
		return False

	targetPath = _getCustomRomPath()
	log.info(f"DTC-01: Checking ROM path -> {targetPath}")

	# Force configuration to look into our specific ROM directory
	try:
		ensureConfigSpec()
		import config
		if CONFIG_SECTION := "dectalkDtc01":
			if CONFIG_SECTION not in config.conf:
				config.conf[CONFIG_SECTION] = {}
			config.conf[CONFIG_SECTION]["romDir"] = targetPath
	except Exception:
		log.error("DTC-01: Could not set config romDir programmatically", exc_info=True)

	try:
		refreshRomDirs()
		found = installedFirmwares()
	except Exception:
		log.error("DTC-01: Exception occurred while scanning for firmwares", exc_info=True)
		found = []

	if found:
		names = ", ".join(_firmwareLabel(v) for v in found)
		log.info(f"DTC-01 SUCCESS: Found firmware version(s): [{names}] in path: {targetPath}")
		return True
	else:
		log.warning(f"DTC-01 WARNING: No valid firmware found in {targetPath}. Please place your ROM files there.")
		return False

def _showFirstRunPrompt(romDir):
	if not _HAVE_MESSAGE_DIALOG:
		return
	text = _(
		"The DECtalk DTC-01 synthesizer needs the original firmware ROMs to work.\n\n"
		"Please place your ROM files inside the following folder, then select "
		"the DECtalk DTC-01 synthesizer in NVDA:\n\n{path}").format(path=romDir)
	dialog = MessageDialog(
		gui.mainFrame,
		text,
		_("DECtalk DTC-01: Firmware Required"),
		dialogType=DialogType.WARNING,
		buttons=None,
	)
	dialog.addButton(wx.ID_ANY, _("&Open ROM Folder"), callback=lambda: _openFolder(romDir), closesDialog=False)
	dialog.addCloseButton(fallbackAction=True)
	wx.CallAfter(dialog.Show)

class GlobalPlugin(globalPluginHandler.GlobalPlugin):

	def __init__(self):
		super().__init__()
		if not _AVAILABLE:
			return
		wx.CallAfter(self._initializeDtc01)

	def _initializeDtc01(self):
		global _promptedThisSession
		try:
			os.makedirs(_getCustomRomPath(), exist_ok=True)
			hasFirmware = _logFirmwareStatus()
			
			if not hasFirmware and not _promptedThisSession:
				_promptedThisSession = True
				_showFirstRunPrompt(_getCustomRomPath())
		except Exception:
			log.error("DTC-01: Initialization failed", exc_info=True)

	def terminate(self):
		super().terminate()
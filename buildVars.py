from site_scons.site_tools.NVDATool.typings import AddonInfo, BrailleTables, SymbolDictionaries, SpeechDictionaries

from site_scons.site_tools.NVDATool.utils import _

addon_info = AddonInfo(
	addon_name="dectalk-text-to-speech",
	addon_summary=_("dectalk tts for nvda"),
	addon_description=_("""this addon provides a DECtalk speech synthesizer direct into nvda.
no hardware and rom files are required."""),
	addon_version="1.1",
	addon_changelog=_("initial release"),
	addon_author="Umesh rathore <umeshrathore897@gmail.com>",
	addon_url="https://github.com/umesh-rathore/DECtalkTts",
	addon_sourceURL="https://github.com/umesh-rathore/DECTalkTts",
	addon_docFileName="readme.html",
	addon_minimumNVDAVersion=2025.1,
	addon_lastTestedNVDAVersion=2026.2,
	addon_updateChannel=None,
)

pythonSources: list[str] = []

i18nSources: list[str] = pythonSources + ["buildVars.py"]

excludedFiles: list[str] = []

baseLanguage: str = "en"

markdownExtensions: list[str] = []

brailleTables: BrailleTables = {}

symbolDictionaries: SymbolDictionaries = {}

speechDictionaries: SpeechDictionaries = {}
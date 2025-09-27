####################################################################
# Cura-Tevo-Little-Monster-Plugin for Ultimaker Cura
#
# A plugin that adds the Tevo Little Monster printer to Cura.
#
# Written by mirdoc (adapted)
####################################################################

import sys
import os
import os.path
import zipfile
import stat
import json
import copy
import struct

from distutils.version import StrictVersion

from UM.i18n import i18nCatalog
from UM.Extension import Extension
from UM.Message import Message
from UM.Resources import Resources
from UM.Logger import Logger
from UM.Mesh.MeshWriter import MeshWriter
from UM.Settings.InstanceContainer import InstanceContainer
from UM.PluginRegistry import PluginRegistry

from UM.Application import Application
from cura.CuraApplication import CuraApplication

from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QObject, QUrl, pyqtSlot

catalog = i18nCatalog("cura")


class TevoLittleMonsterPlugin(QObject, Extension):
    version = "0.1.0"
    _website_url = "https://github.com/your-repo/TevoLittleMonsterPlugin"

    def __init__(self) -> None:
        super().__init__()
        self._application = Application.getInstance()
        self._name = "TevoLittleMonsterPlugin"

        if self.getPreferenceValue("curr_version") is None:
            self.setPreferenceValue("curr_version", "0.0.0")

        Logger.log("i", self._name + " - Initialising...")

        self.this_plugin_path = os.path.join(
            Resources.getStoragePath(Resources.Resources),
            "plugins",
            self._name,
            self._name
        )

        self.local_meshes_path = os.path.join(Resources.getStoragePathForType(Resources.Resources), "meshes")
        self.local_printer_def_path = Resources.getStoragePath(Resources.DefinitionContainers)
        self.local_extruder_path = os.path.join(Resources.getStoragePath(Resources.Resources), "extruders")

        plugin_install_required = False

        if self.isInstalled():
            if not self.versionsMatch():
                Logger.log("i", self._name + " - Plugin needs upgrade")
                plugin_install_required = True
        else:
            Logger.log("i", self._name + " - Some files are NOT installed")
            plugin_install_required = True

        if plugin_install_required:
            self.installPluginFiles()

    def versionsMatch(self):
        installedVersion = self._application.getPreferences().getValue(self._name + "/curr_version")
        if StrictVersion(installedVersion) == StrictVersion(TevoLittleMonsterPlugin.version):
            Logger.log("i", self._name + " - Versions match: " + installedVersion)
            return True
        else:
            Logger.log("i", self._name + " - Version mismatch: " + installedVersion)
            return False

    def isInstalled(self):
        install_file_locations = {
            "Tevo Little Monster definition file": os.path.join(self.local_printer_def_path, "tevo_little_monster.def.json"),
            "Tevo Little Monster extruder file": os.path.join(self.local_extruder_path, "tevo_little_monster_extruder_0.def.json"),
            "Tevo Little Monster bed mesh": os.path.join(self.local_meshes_path, "tevo_little_monster_bed.stl")
        }

        for name, location in install_file_locations.items():
            if not os.path.isfile(location):
                Logger.log("i", self._name + " - " + name + " is NOT installed")
                return False

        Logger.log("i", self._name + " - All files ARE installed")
        return True

    def getPreferenceValue(self, preferenceName):
        return self._application.getPreferences().getValue(self._name + "/" + str(preferenceName))

    def setPreferenceValue(self, preferenceName, preferenceValue):
        if preferenceValue is None:
            return False
        name = self._name + "/" + str(preferenceName)
        if self.getPreferenceValue(preferenceName) is None:
            self._application.getPreferences().addPreference(name, preferenceValue)
        self._application.getPreferences().setValue(name, preferenceValue)
        return self.getPreferenceValue(preferenceName) == preferenceValue

    def installPluginFiles(self):
        Logger.log("i", self._name + " - Installing printer files")
        try:
            zipdata = os.path.join(self.this_plugin_path, self._name + ".zip")
            Logger.log("i", self._name + " - Found zipfile: " + zipdata)
            with zipfile.ZipFile(zipdata, "r") as zip_ref:
                for info in zip_ref.infolist():
                    folder = None
                    if info.filename.endswith(".def.json"):
                        if "_extruder_" in info.filename:
                            folder = self.local_extruder_path
                        else:
                            folder = self.local_printer_def_path
                    elif info.filename.endswith(".stl"):
                        folder = self.local_meshes_path
                        if not os.path.exists(folder):
                            os.mkdir(folder)

                    if folder is not None:
                        extracted_path = zip_ref.extract(info.filename, path=folder)
                        permissions = os.stat(extracted_path).st_mode
                        os.chmod(extracted_path, permissions | stat.S_IEXEC)
                        Logger.log("i", self._name + " - Installed " + info.filename + " to " + extracted_path)

            if self.isInstalled():
                self.setPreferenceValue("curr_version", TevoLittleMonsterPlugin.version)

        except Exception as e:
            Logger.logException("w", "Error installing files for " + self._name)
            message = Message(catalog.i18nc("@warning:status", self._name + " experienced an error installing files"))
            message.show()

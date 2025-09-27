# Copyright (c) 2023 UltiMaker
# Cura is released under the terms of the LGPLv3 or higher.

import sys

from UM.Logger import Logger
try: 
    from . import TevoLittleMonsterPlugin
except ImportError:
    Logger.log("w", "Could not import TevoLittleMonsterPlugin")

from UM.i18n import i18nCatalog
catalog = i18nCatalog("cura")

def getMetaData():
    return {}

def register(app):
    if "TevoLittleMonsterPlugin.TevoLittleMonsterPlugin" not in sys.modules:
        return {}
    return {"extension": TevoLittleMonsterPlugin.TevoLittleMonsterPlugin()}

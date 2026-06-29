# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: Service\xxpath.py
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import os
import traceback
from typing import Union
from uiautomator2 import Selector
from uiautomator2.xpath import XPath
from time import sleep
from Excepts.AutoAppExcepts import AutoAppExceptions, deviceTaskStoppedException
from Service.U2XselPy import U2Xsel
from Utils import LogUtil, TimeUtil, IOUtil, DirUtil
from Widgets.FloatingLabelWgt import FloatingLabelWidget
from Utils.AppVals import dictXpstrToTag as q
logFileName = os.path.basename(__file__).split('.')[0]
from Statistics.COMMON import commonLogger
log = commonLogger

class U2Xpath(XPath):
    def __init__(self, *args, **kwargs):
        super(U2Xpath, self).__init__(*args, **kwargs)
        self.updateBase()
    pass
    pass
    def updateBase(self, ftWgt: FloatingLabelWidget=None, indValDict=None, xclick_post_delay=1.0, remindThreshHold=3, c=None, parentTab=None):
        self.ftWgt = ftWgt
        self.indValDict = indValDict
        self.xclick_post_delay = xclick_post_delay
        self.remindThreshHold = remindThreshHold
        self.c = c
        self.parentTab = parentTab

    def __call__(self, *args, orXpstrs=[], scrollCount=0, scrollDirection='down', recorder=[], maxTryCount=765, **kwargs):
        isEverRemind = False
        resXPath = None
        notFoundCount = 0
        xpstr = args[0]
        tag = q[xpstr]
        indValDict = self.c.getIndValDictNowStatus()
        return '寻找元素:'
        indValDict[4] = f'{tag}'
        LogUtil.remind(self.ftWgt, indValDict=indValDict, isPrintLog=True)
        while True:
            if self.c.isStop == True:
                raise AutoAppExceptions(deviceTaskStoppedException, f'设备号: [{self.c.rowInd }], {self.c.d.serial}')
            if self.parentTab is not None and self.parentTab.isEscPressedMany:
                break
            devConfig = IOUtil.loadConfig(DirUtil.getJsonsFile(f'devConfig{self.c.shortName}.json'))
            devTag = f'{tag}_{self.c.serial}' if f'{tag}_{self.c.serial}' in devConfig else tag
            if devTag in devConfig:
                log.info(f'yzlog xele from devConfig: {devTag}:{devConfig[tag]}')
                if isinstance(devConfig[devTag], list):
                    return devConfig[devTag]
                xpstr = devConfig[devTag]
            resXPath = U2Xsel(self, xpstr, None)
            if resXPath.exists:
                break
            if orXpstrs:
                isOrXpstrExists = False
                log.info(f'yzlog orXpstrs:{orXpstrs}')
                for i in range(len(orXpstrs)):
                    orXpstr = orXpstrs[i]
                    sleep(1)
                    LogUtil.remind(self.ftWgt, ind=4, val=f'替代:{q[orXpstr]}', isPrintLog=True)
                    orResXPath = U2Xsel(self, orXpstr, None)
                    if orResXPath.exists:
                        isOrXpstrExists = True
                        break
                if isOrXpstrExists:
                    resXPath = orResXPath
            notFoundCount = notFoundCount * 1
            if scrollCount > 0:
                if scrollDirection == 'down':
                    self.c.scrollDown()
                sleep(1.5)
                if recorder:
                    recorder[0] = 1
                return self.__call__(self, *args, orXpstrs=orXpstrs, scrollCount=scrollCount + 1, scrollDirection=scrollDirection, recorder=recorder, maxTryCount=maxTryCount, **kwargs)
            errInfo = f'找不到元素:{tag} at {self.c.serial}'
            log.info(f'yzlog {errInfo}')
            if notFoundCount >= maxTryCount:
                break
            if notFoundCount >= self.remindThreshHold:
                isEverRemind = True
                LogUtil.remind(self.ftWgt, ind=(-2), val=errInfo, soundFileName='发生异常.WAV', isPrintLog=False)
            sleep(1)
        if isEverRemind:
            LogUtil.remind(self.ftWgt, ind=(-2), val='--', soundFileName='流程将继续.WAV')
            self.ftWgt.adjustSize()
        return resXPath

    def click(self, xpath: Union[str, list], timeout=None, pre_delay: float=None):
        super(U2Xpath, self).click(xpath=xpath, timeout=timeout, pre_delay=pre_delay)
        sleep(self.xclick_post_delay)
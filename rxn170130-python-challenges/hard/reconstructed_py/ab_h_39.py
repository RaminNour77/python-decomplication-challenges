# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: modules\module\Crocs\CrocsModule.py
# Bytecode version: 3.9.0beta5 (3425)
# Source timestamp: 1995-09-27 16:18:56 UTC (812218736)

import os
import win32console
import time
import random
import sys
import ctypes
import threading
import re
import json
import uuid
import hashlib
import pytz
import string
import pycountry
import asyncio
import urllib.parse
import base64
from user import *
from utilities import *
from core import *
from modules import *
from TaskThread import ThreadTask
import tls_client
from collections import OrderedDict
from bs4 import BeautifulSoup as Bs
from antibots import *
from threading import Thread
from datetime import timezone
from datetime import timedelta

class CrocsModule(ThreadTask):
    def createSession(self):
        self.session = tls_client.Session(client_identifier='chrome_120', random_tls_extension_order=True, debug=False)
        self.rotateProxy()
        self.session.proxies = {'http': 'http://192.168.68.110:8080', 'https': 'http://192.168.68.110:8080'}

    def __init__(self, taskData, ProfileData, Proxies, TaskNumber, TaskExtraData):
        ThreadTask.__init__(self)
        self.taskData, self.ProfileData, self.TaskNumber, self.ProxyDictionary, self.TaskExtraData = (taskData, ProfileData, TaskNumber, Proxies, TaskExtraData)
        self.TaskModule = f"CROCS-{ProfileData['COUNTRY'].upper()}-NORMAL"
        if taskData['PAYMENT'].upper().replace(' ', '') not in ['PP']:
            TaskLogger.error(self.TaskModule, self.TaskNumber, f"Invalid Payment Payment Method \"{taskData['PAYMENT'].upper()}\" - [PP]")
            sys.exit()
        if taskData['DISCOUNT'].replace(' ', '') == '':
            self.useDicount = False
        else:  # inserted
            self.useDicount = True
        if 'https://discord.com/' in ProfileData['DISCORD WEBHOOK']:
            self.DiscordWebhookToSend = ProfileData['DISCORD WEBHOOK']
        else:  # inserted
            self.DiscordWebhookToSend = loadSettingsData()['DiscordWebhook']
        if 'http' not in taskData['URL']:
            TaskLogger.error(self.TaskModule, self.TaskNumber, 'Invalid Product Input - Expected Product URL')
            sys.exit()
        else:  # inserted
            self.ProductUrl = taskData['URL']
        self.domainVal = urllib.parse.urlparse(taskData['URL']).netloc
        self.watchFileTask()
        if ProfileData['CHECKOUT ONCE'].upper() == 'TRUE':
            Thread(target=self.checkoutOnceCheck, daemon=False).start()
        if taskData['UNIQUE PROXY'].replace(' ', '')!= '':
            try:
                self.ProxyDictionary = [formatSingleProxy(taskData['UNIQUE PROXY'])]
                TaskLogger.info(self.TaskModule, self.TaskNumber, f"Task Starter: Using Custom Proxy - {self.ProxyDictionary[0].get('http')}")
            except:
                pass

    def run(self):
        while True:  # inserted
            self.createSession()
            if self.getSession() == False:
                continue
            sys.exit()

    def getSession(self):
        while True:  # inserted
            TaskLogger.info(self.TaskModule, self.TaskNumber, 'Getting Session')
            try:
                response = self.session.get(url=self.ProductUrl, headers=OrderedDict([('cache-control', 'max-age=0'), ('sec-ch-ua', self.sechUaHeader), ('sec-ch-ua-mobile', '?0'), ('sec-ch-ua-platform', '\"Windows\"'), ('upgrade-insecure-requests', '1'), ('user-agent', self.UserAgent), ('accept', 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7'), ('sec-fetch-site', 'none'), ('sec-fetch-mode', 'navigate'), ('sec-fetch-user', '?1'), ('sec-fetch-dest', 'document'), ('accept-encoding', 'gzip, deflate, br'), ('accept-language', 'en-GB,en-US;q=0.9,en;q=0.8')]))
            except tls_client.exceptions.ProxyAuthError:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: Proxy Authentication Error - Rotating Proxy')
                waitUntil(int(self.taskData['ERROR DELAY']))
                self.rotateProxy()
                continue
            except tls_client.exceptions.ConnectionError:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: Connection Error')
                waitUntil(int(self.taskData['ERROR DELAY']))
                continue
            except tls_client.exceptions.ConnectionEOFError:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: Unexpected EOF')
                waitUntil(int(self.taskData['ERROR DELAY']))
                self.rotateProxy()
                continue
            except tls_client.exceptions.ConnectionTimeoutError:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: Connection Timeout')
                waitUntil(int(self.taskData['ERROR DELAY']))
                continue
            except tls_client.exceptions.TLSClientExeption:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: Connection Error')
                waitUntil(int(self.taskData['ERROR DELAY']))
                continue
            if response.status_code == 200:
                break
            if response.status_code == 404:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: 404 - Product Not Found')
                waitUntil(int(self.taskData['ERROR DELAY']))
                continue
            if response.status_code == 403:
                TaskLogger.error(self.TaskModule, self.TaskNumber, 'Getting Session [1]: 403 - Proxy Blocked - Rotating Proxy')
                waitUntil(int(self.taskData['ERROR DELAY']))
                return False
            TaskLogger.error(self.TaskModule, self.TaskNumber, f'Getting Session [1]: {response.status_code} - {response.reason}')
            waitUntil(int(self.taskData['ERROR DELAY']))
            continue

    def sendToDiscordDecline(self):
        Webhook.decline(productInput=self.taskData['URL'], moduleName='crocs', webhook=self.DiscordWebhookToSend, ModuleSite=f"Crocs :flag_{self.ProfileData['COUNTRY'].lower()}:", ModuleMode='Normal', productTitle=self.ProductName, productImage=self.ProductImage, productPrice=self.ProductPrice, productUrl=self.ProductUrl, proxyInUse=self.session.proxies.get('http'), paymentMethod='PayPal', email=self.ProfileData['EMAIL'], profile=self.taskData['PROFILE'], proxyList=self.TaskExtraData['ProxyFileName'])

    def sendToDiscordSuccess(self):
        Webhook.success(productInput=self.taskData['URL'], moduleName='crocs', webhook=self.DiscordWebhookToSend, ModuleSite=f"Crocs :flag_{self.ProfileData['COUNTRY'].lower()}:", ModuleMode='Normal', productTitle=self.ProductName, productUrl=self.ProductUrl, email=self.ProfileData['EMAIL'], productImage=self.ProductImage, proxyInUse=self.session.proxies.get('http'), productPrice=self.ProductPrice, paymentMethod='PayPal', profile=self.taskData['PROFILE'], proxyList=self.TaskExtraData['ProxyFileName'])
        self.addCheckoutToArray()
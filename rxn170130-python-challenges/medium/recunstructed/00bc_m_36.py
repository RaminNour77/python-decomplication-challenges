# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: login.py
# Bytecode version: 3.6rc1 (3379)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import json
import multiprocessing
import sys
import time
import traceback
from PySide2.QtCore import Qt, QThread, Signal
from PySide2.QtWidgets import QMainWindow, QApplication, QMessageBox, QWidget
from auth_utils import get_device_info, register, login, use_card_number, heart, check_update, get_last_version, get_reply, soft_init, up_data, verify_sign, verify_result_sign
from common_utils import QSSLoader, save_data, pickle_load, update_soft, int_become_format_time
from config import VERSION
from login_ui import Ui_LoginSoftWindow

class HeartThread(QThread):
    """
    心跳线程
    """
    heart_signal = Signal(str)

    def __init__(self, token, device_info, device_code, heart_time, parent=None):
        super().__init__(parent)
        self.token = token
        self.device_info = device_info
        self.device_code = device_code
        self.heart_time = heart_time

    def run(self):
        while True:
            try:
                time.sleep(self.heart_time - 60)
                result_json = heart(self.token, self.device_info, self.device_code)
                if result_json['msg'] == '心跳成功':
                    continue
                else:
                    self.heart_signal.emit(result_json['msg'])
                    break
            except:
                traceback.print_exc()
                self.heart_signal.emit('网络异常..')

class UploadDataThread(QThread):
    """
    上传数据线程
    """

    def __init__(self, account, device_info, device_code, parent=None):
        super().__init__(parent)
        self.account = account
        self.device_info = device_info
        self.device_code = device_code

    def run(self):
        communication_upload_time = '1990-01-01 00:00:00'
        agree_upload_time = '1990-01-01 00:00:00'
        try:
            with open('data.log', 'r', encoding='utf-8') as f:
                text = f.read()
            communication_upload_time = text.split(',')[0]
            agree_upload_time = text.split(',')[1]
        except:
            traceback.print_exc()
        print('上次communication_upload_time:', communication_upload_time)
        print('上次agree_upload_time:', agree_upload_time)
        communication_info_list = []
        with open('已采集达人记录', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for line in lines[1:]:
            if '|||' not in line:
                continue
            result = line.replace('\n', '').split('|||')
            if result[0] > communication_upload_time:
                communication_info_list.append((self.account, *result))
        if len(communication_info_list) > 0:
            communication_upload_time = communication_info_list[-1][1]
        agree_info_list = []
        with open('同意合作达人记录', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for line in lines[1:]:
            if '|||' not in line:
                continue
            result = line.replace('\n', '').split('|||')
            if result[0] > agree_upload_time:
                agree_info_list.append((self.account, *result))
        if len(agree_info_list) > 0:
            agree_upload_time = agree_info_list[-1][1]
        print('本次communication_upload_time:', communication_upload_time)
        print('本次agree_upload_time:', agree_upload_time)
        print('本次communication_info_list:', len(communication_info_list))
        print('本次agree_info_list:', len(agree_info_list))
        buffer_list = []
        for i, info in enumerate(communication_info_list):
            if '是' in info[4] or '否' in info[4]:
                if '*' not in info[3] and info[3] != '' or ('*' not in info[5] and info[5] != ''):
                    buffer_list.append(info)
            elif '*' not in info[3] and info[3] != '' or ('*' not in info[4] and info[4] != ''):
                buffer_list.append(info)
            if len(buffer_list) == 10 or len(communication_info_list) == i + 1:
                print('buffer_list：', buffer_list)
                up_data('shop_daren_data', {'data': buffer_list}, self.device_info, self.device_code)
                buffer_list.clear()
                time.sleep(6)
        for i, info in enumerate(agree_info_list):
            if '*' not in info[3] and info[3] != '' or ('*' not in info[4] and info[4] != ''):
                buffer_list.append(info)
            if len(buffer_list) == 10 or len(agree_info_list) == i + 1:
                up_data('shop_daren_agree_data', {'data': buffer_list}, self.device_info, self.device_code)
                buffer_list.clear()
                time.sleep(6)
        with open('data.log', 'w', encoding='utf-8') as f:
            f.write(communication_upload_time + ',' + agree_upload_time)
            f.flush()
        print('上传数据完成！')

class LoginWindow(QMainWindow):

    def __init__(self, main_window):
        super(LoginWindow, self).__init__()
        start = time.time()
        self.main_window = main_window
        self.ui = Ui_LoginSoftWindow()
        self.ui.setupUi(self)
        self.init_data()
        self.check_version_and_update_soft()
        self.init_ui_data()
        self.bind_event()
        self.main_window_need_init = True
        print('LoginWindow初始化耗时：', time.time() - start)

    def check_version_and_update_soft(self):
        """
        检测软件版本并更新
        :return:
        """
        result_json = check_update(self.datas['device_info'], self.datas['device_code'])
        for version in result_json['result']['list']:
            if VERSION == version['ver']:
                self.datas['update_log'] = version['updLog']
        if result_json['msg'] == '检测到有新版本':
            last_version_result = get_last_version(self.datas['device_info'], self.datas['device_code'])
            if last_version_result['msg'] == '获取成功':
                if last_version_result['result']['list'][0]['updType'] == 0:
                    choice = QMessageBox.information(self, '信息', '检测到新版本，是否立即更新?', QMessageBox.Yes | QMessageBox.No)
                    if choice == QMessageBox.Yes:
                        self.close()
                        update_soft()
                        sys.exit(-1)
                elif last_version_result['result']['list'][0]['updType'] == 1:
                    choice = QMessageBox.warning(self, '警告', '检测到新版本，若不更新，软件将不可用，是否立即更新?', QMessageBox.Yes | QMessageBox.No)
                    if choice == QMessageBox.Yes:
                        self.close()
                        update_soft()
                    sys.exit(-1)

    def init_data(self):
        """
        初始化数据
        :return:
        """
        self.datas = pickle_load()
        device_info, device_code = get_device_info()
        result_json = soft_init(device_info, device_code)
        self.datas['soft_name'] = result_json['result']['Name'] + 'V' + VERSION
        self.datas['heart_time'] = result_json['result']['HeartTime']
        if result_json['result']['extraInfo']:
            print('我进来了')
            extra_info_json = json.loads(result_json['result']['extraInfo'])
            self.datas['download_chrome_url'] = extra_info_json['download_chrome_url']
            self.datas['video_tutorial_url'] = extra_info_json['video_tutorial_url']
            self.datas['contact'] = extra_info_json['contact']
            self.datas['notice'] = extra_info_json['notice']
            self.datas['brand'] = extra_info_json['brand']
        if 'account' not in self.datas.keys():
            self.ui.account_lineEdit.setText('')
        elif self.datas['account'] == '':
            self.ui.account_lineEdit.setText('')
        else:
            self.ui.account_lineEdit.setText(self.datas['account'])
        self.datas['device_info'] = device_info
        self.datas['device_code'] = device_code
        save_data(self.datas)
        self.ui.activation_code_lineEdit.setText(self.datas['card_number'] if 'card_number' in self.datas.keys() else '')

    def init_ui_data(self):
        """
        初始化界面数据
        :return:
        """
        self.ui.label_2.hide()
        self.ui.account_lineEdit.hide()
        self.ui.unbind_pushButton.hide()
        self.setWindowTitle(self.datas['soft_name'])
        self.style_sheet = QSSLoader.read_qss_file('./dark.qss')
        self.setStyleSheet(self.style_sheet)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)

    def bind_event(self):
        self.ui.unbind_pushButton.clicked.connect(self.unbind_event)
        self.ui.login_pushButton.clicked.connect(self.login_event)

    def login_event(self):
        print('login_event')
        card_number = self.ui.activation_code_lineEdit.text().strip()
        account = card_number
        register(account, card_number, self.datas['device_info'], self.datas['device_code'])
        use_card_number(account, card_number, self.datas['device_info'], self.datas['device_code'])
        result_json = login(account, card_number, self.datas['device_info'], self.datas['device_code'])
        if result_json['msg'] == '登录成功':
            try:
                flag = verify_result_sign(result_json)
                if not flag:
                    QMessageBox.warning(self, '提示', '登录失败.')
                    return
            except:
                traceback.print_exc()
                QMessageBox.warning(self, '提示', '服务器异常.')
                return
            self.datas['account'] = account
            self.datas['card_number'] = card_number
            if result_json['result']['extraInfo']:
                print('进来了')
                extra_info_json = json.loads(result_json['result']['extraInfo'])
                self.datas['soft_name'] = extra_info_json['soft_name'] + 'V' + VERSION if 'soft_name' in extra_info_json.keys() else self.datas['soft_name']
                self.datas['download_chrome_url'] = extra_info_json['download_chrome_url'] if 'download_chrome_url' in extra_info_json.keys() else self.datas['download_chrome_url']
                self.datas['video_tutorial_url'] = extra_info_json['video_tutorial_url'] if 'video_tutorial_url' in extra_info_json.keys() else self.datas['video_tutorial_url']
                self.datas['contact'] = extra_info_json['contact'] if 'contact' in extra_info_json.keys() else self.datas['contact']
                self.datas['notice'] = extra_info_json['notice'] if 'notice' in extra_info_json.keys() else self.datas['notice']
                self.datas['brand'] = extra_info_json['brand'] if 'brand' in extra_info_json.keys() else self.datas['brand']
            self.datas['deadline'] = int_become_format_time(result_json['result']['authTime'])
            self.datas['token'] = result_json['result']['token']
            save_data(self.datas)
            self.ht = HeartThread(self.datas['token'], self.datas['device_info'], self.datas['device_code'], self.datas['heart_time'], self)
            self.ht.heart_signal.connect(self.heart_fail_event)
            self.ht.start()
            self.ud = UploadDataThread(self.datas['account'], self.datas['device_info'], self.datas['device_code'], self)
            self.ud.start()
            print('进入主界面')
            print('self.datas_login:', self.datas)
            self.main_window.datas = self.datas
            if self.main_window_need_init:
                self.main_window.init()
                self.main_window_need_init = False
            self.hide()
            self.main_window.show()
        else:
            QMessageBox.warning(self, '提示', result_json['msg'])

    def heart_fail_event(self, msg):
        """
        心跳失败事件处理（一般就是授权到期）
        :return:
        """
        self.main_window.stop_event()
        QMessageBox.warning(self.main_window, '提示', msg)
        self.main_window.hide()
        self.show()

    def unbind_event(self):
        choice = QMessageBox.information(self, '信息', '确定要解绑吗?', QMessageBox.Yes | QMessageBox.No)
        if choice == QMessageBox.Yes:
            self.ui.account_lineEdit.setDisabled(False)
if __name__ == '__main__':
    multiprocessing.freeze_support()
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_EnableHighDpiScaling)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
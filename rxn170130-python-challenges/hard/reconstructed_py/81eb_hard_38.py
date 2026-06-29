# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: 超级文本对比.py
# Bytecode version: 3.8.0rc1+ (3413)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import base64
from difflib import SequenceMatcher
from io import BytesIO
import json
import os
import re
import shutil
import subprocess
import sys
from PySide2.QtWidgets import QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QTextEdit, QPushButton, QColorDialog, QLineEdit, QSplitter, QMessageBox
from PySide2.QtWebEngineWidgets import QWebEngineView
from PySide2.QtCore import Qt
from bs4 import BeautifulSoup
import pandas as pd
from PySide2.QtGui import QFont, QColor, QBrush, QTextCharFormat
from PySide2.QtGui import QTextBlockFormat, QTextCursor, QIcon
from diff_match_patch import diff_match_patch
from PIL import Image

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.icon_path = os.path.join(os.path.dirname(__file__), 'cc.png')
        if os.path.exists(self.icon_path):
            self.setWindowIcon(QIcon(self.icon_path))
        else:  # inserted
            b64_string = 'iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAACXBIWXMAAAsTAAALEwEAmpwYAAAD20lEQVR4nO2b+08TQRDH+xP/qpg24CsGhNgggba2FwnUH9pCj8eB2ICgQEGlCAIBLWB4BRBBCLZR9K6UVx8xjtldizRcSwt7j/ZukwnZuWtz89nZ+e5uOYNBocYY2WnGxE4atNoYEwvIDFptjA6AVWcGmM2+EsbotTmM3nBqlArYQg4Ta0Ux5QzAYWKtKnhwqoZiyhkAY2JD6ENr993AV7gks9TD9eyBZNY58/0sE/IBAMikDF4uAMjyLraMggCcliFwWv3UfAUBwL3+G7p3/6Q9rFgA+frQd6LvVj2AumD8zGj7zvtVB4Ar94K9djDtYVGfpk/VAPgK14WHlcJ0ACaVZkBH2cUpoKkMYDIULR1AUCMZwImogKYygNdVwFU8MhjteAWJ8AZE3b3UVMBeMyC+vb3Fgf3xW7AE9tUDILb6CZKRbTj9OEtNBS7d59/thPpxQXkAkVoWksIWBpDY3wShykMVwIVrEwLYLSP42mNHQHkAh88GcfApi7p7qKhANkBo5PFJz21OeQCx4Acy+qEN/Pd4dJyKClw5Q+QEIFQ3Q+LnJg78sGuAgNhZ1Q6AaEsfCXp7FfhKN8S/reN+xM5dWwVymgL3upQFcDIxRdL+zTvSnyT9o77XkhVBFPz/IjimIIBKNOJrOOCDpz6SEa39uB9bmqcGIJvZuGXlABw0dZP0D28A/4AcoQsPWyD5awuS/BYI5hYqKnApBE9QGQDHwwEM4GRqOs1/ujhH5LDtpXRFcCICNu8CMGVt+B5L/1f5AcS/LJNA2f40/9GLEVEwtFUAGYZgYsFePywvAMHWnrb4ETO0LkhNDdoqcD4TsBrc6ZIXwFEvGeWMxpOl8UHjc+oqkO99kgCILc0TufP5xevD6Di57g8UHwChxns2woKlXfSeqKsHX49vLF5bBXKZAmiLLBuAQ44seeOflzJnSbUHEj82ISlsg1DXKlkRtKaKYJ1fPgCnszMkvYfHsk4TdDaA9wjdQ9LLYN+2TACq3GRkUYFzZi5w57fJmQ5JclWBSxdCbjkXQlVuiG+tQGxlIavE4VrxyIuXypm2x5elOIKTKWh0DoDSPtvIS6oCPAXLtcpf11QLgNN/F3BJPvqqzgBe6wA69F+HWW0XQUbrADhdBVzaLoJ8oQHoKPPitKXpK6h/kGBE/DR8qgUQLnfC7s0G2LnxBFvKn+pf1bdb2gDh8ib1A9g5FwCyNmMztBk91HwFB2CHsqkZQAh9YK60seABWAb38n9hwlGEr8wwRq8lZwBms6/kHwScCZp7aUqulvfcLLbG6ABYzWfApMPIvlc6E/Vm0Hj7C9ArrIQzJwBJAAAAAElFTkSuQmCC'
            binary_data = base64.b64decode(b64_string)
            with open(self.icon_path, 'wb') as file:
                file.write(binary_data)
            icon_file = BytesIO(binary_data)
            image = Image.open(icon_file)
            output_path = 'cc.ico'
            image.save(output_path, format='ICO')
        self.setWindowTitle('超级文本对比2024')
        self.setGeometry(100, 100, 1000, 900)
        self.cur_path = os.path.dirname(os.path.realpath(__file__))
        self.tabWidget = QTabWidget()
        self.setCentralWidget(self.tabWidget)
        self.color = QColor(255, 255, 0)
        self.color_tab1 = self.color
        self.color_tab2 = self.color
        self.color_tab3 = self.color
        self.text_edit1 = None
        self.text_edit2 = None
        self.text_edit2_1_text = None
        self.text_edit2_2_text = None
        self.text_edit3_1_text = None
        self.text_edit3_2_text = None
        self.btnStartAnalysis_tab1 = None
        self.btnStartAnalysis_tab2 = None
        self.btnStartAnalysis_tab3 = None
        self.textInput_tab1 = None
        self.textInput_tab2 = None
        self.textInput_tab3 = None
        self.clearHighlightButton_tab1 = None
        self.clearHighlightButton_tab2 = None
        self.clearHighlightButton_tab3 = None
        self.web_view1_html = None
        self.web_view2_html = None
        self.web_view3_html = None
        self.createTabs()
        self.load_text()

    def setLineSpacing(self, textEdit, spacing=1.5):
        blockFormat = QTextBlockFormat()
        blockFormat.setLineHeight(spacing * 100, QTextBlockFormat.ProportionalHeight)
        cursor = QTextCursor(textEdit.document())
        cursor.select(QTextCursor.Document)
        cursor.mergeBlockFormat(blockFormat)

    def load_text(self):
        try:
            cur_path = self.cur_path
            files = ['text_edit2_1.txt', 'text_edit2_2.txt', 'text_edit3_1.txt', 'text_edit3_2.txt', '修改后的权利要求.txt', '修改前的权利要求.txt']
            for file in files:
                file_path = os.path.join(cur_path, file)
                if not os.path.exists(file_path):
                    with open(file_path, 'w') as f:
                        f.write('')
            with open('text_edit2_1.txt', 'r') as f:
                text_edit2_1_text = f.read()
            with open('text_edit2_2.txt', 'r') as f:
                text_edit2_2_text = f.read()
            self.text_edit2_1.setPlainText(text_edit2_1_text)
            self.text_edit2_2.setPlainText(text_edit2_2_text)
            with open(os.path.join(cur_path, '修改后的权利要求.txt'), 'r', encoding='utf-8') as f:
                text_edit2_1_text = f.read()
            with open(os.path.join(cur_path, '修改前的权利要求.txt'), 'r', encoding='utf-8') as f:
                text_edit2_2_text = f.read()
            self.text_edit1.setPlainText(text_edit2_1_text)
            self.text_edit2.setPlainText(text_edit2_2_text)
            with open('text_edit3_1.txt', 'r') as f:
                text_edit3_1_text = f.read()
            with open('text_edit3_2.txt', 'r') as f:
                text_edit3_2_text = f.read()
            self.text_edit3_1.setPlainText(text_edit3_1_text)
            self.text_edit3_2.setPlainText(text_edit3_2_text)
        except FileNotFoundError:
            pass
            

    def createTabs(self):
        self.tab1 = QWidget()
        self.tab2 = QWidget()
        self.tab3 = QWidget()
        self.createTabLayout(self.tab1, 'tab1')
        self.createTabLayout(self.tab2, 'tab2')
        self.createTabLayout(self.tab3, 'tab3')
        self.tabWidget.addTab(self.tab1, '权利要求保护范围对比')
        self.tabWidget.addTab(self.tab2, '文本修改对比')
        self.tabWidget.addTab(self.tab3, '文本超范围对比')
        self.tabWidget.setCurrentIndex(1)

    def createTabLayout(self, tab, tabName):
        mainSplitter = QSplitter(Qt.Vertical)
        topWidget = QWidget()
        topLayout = QHBoxLayout(topWidget)
        groupBoxLeft = QGroupBox('修改后的文本')
        groupBoxRight = QGroupBox('修改前的文本')
        textEditLeft = QTextEdit()
        textEditRight = QTextEdit()
        textEditLeft.setObjectName(f'textEditLeft_{tabName}')
        textEditRight.setObjectName(f'textEditRight_{tabName}')
        if tabName == 'tab1':
            self.text_edit1 = textEditLeft
            self.text_edit2 = textEditRight
        else:  # inserted
            if tabName == 'tab2':
                self.text_edit2_1 = textEditLeft
                self.text_edit2_2 = textEditRight
            else:  # inserted
                if tabName == 'tab3':
                    self.text_edit3_1 = textEditLeft
                    self.text_edit3_2 = textEditRight
        groupBoxLeft.setLayout(QVBoxLayout())
        groupBoxLeft.layout().addWidget(textEditLeft)
        groupBoxRight.setLayout(QVBoxLayout())
        groupBoxRight.layout().addWidget(textEditRight)
        topLayout.addWidget(groupBoxLeft)
        topLayout.addWidget(groupBoxRight)
        middleAndBottomWidget = QWidget()
        middleAndBottomLayout = QVBoxLayout(middleAndBottomWidget)
        middleLayout = QHBoxLayout()
        colorPickerButton = QPushButton('选择颜色')
        colorPickerButton.setObjectName(f'colorPickerButton_{tabName}')
        colorPickerButton.clicked.connect(self.openColorDialog)
        textInput = QLineEdit()
        textInput.setMinimumWidth(300)
        if tabName == 'tab1':
            self.textInput_tab1 = textInput
        else:  # inserted
            if tabName == 'tab2':
                self.textInput_tab2 = textInput
            else:  # inserted
                if tabName == 'tab3':
                    self.textInput_tab3 = textInput
        highlightAllButton = QPushButton('高亮全部')
        highlightAllButton.setObjectName(f'highlightAllButton_{tabName}')
        highlightAllButton.clicked.connect(self.highlightAll)
        if tabName == 'tab1':
            self.highlightAllButton_tab1 = highlightAllButton
        else:  # inserted
            if tabName == 'tab2':
                self.highlightAllButton_tab2 = highlightAllButton
            else:  # inserted
                if tabName == 'tab3':
                    self.highlightAllButton_tab3 = highlightAllButton
        clearHighlightButton = QPushButton('清空高亮')
        clearHighlightButton.setObjectName(f'clearHighlightButton_{tabName}')
        clearHighlightButton.clicked.connect(self.clearHighlight)
        if tabName == 'tab1':
            self.clearHighlightButton_tab1 = clearHighlightButton
        else:  # inserted
            if tabName == 'tab2':
                self.clearHighlightButton_tab2 = clearHighlightButton
            else:  # inserted
                if tabName == 'tab3':
                    self.clearHighlightButton_tab3 = clearHighlightButton
        middleLayout.addWidget(colorPickerButton)
        middleLayout.addWidget(textInput)
        middleLayout.addWidget(highlightAllButton)
        middleLayout.addWidget(clearHighlightButton)
        middleLayout.addStretch(1)
        btnClearText = QPushButton('清空文本')
        btnClearText.setObjectName(f'btnClearText_{tabName}')
        btnClearText.clicked.connect(self.clearText)
        btnStartAnalysis = QPushButton('开始分析')
        btnStartAnalysis.setObjectName(f'btnStartAnalysis_{tabName}')
        if tabName == 'tab1':
            self.btnStartAnalysis_tab1 = btnStartAnalysis
        else:  # inserted
            if tabName == 'tab2':
                self.btnStartAnalysis_tab2 = btnStartAnalysis
            else:  # inserted
                if tabName == 'tab3':
                    self.btnStartAnalysis_tab3 = btnStartAnalysis
        btnStartAnalysis.clicked.connect(self.startAnalysis)
        middleLayout.addWidget(btnClearText)
        middleLayout.addWidget(btnStartAnalysis)
        bottomLayout = QVBoxLayout()
        webBrowser = QWebEngineView()
        webBrowser.setObjectName(f'webBrowser_{tabName}')
        if tabName == 'tab1':
            self.web_view1 = webBrowser
        else:  # inserted
            if tabName == 'tab2':
                self.web_view2 = webBrowser
            else:  # inserted
                if tabName == 'tab3':
                    self.web_view3 = webBrowser
        webBrowser.setMinimumHeight(320)
        bottomLayout.addWidget(webBrowser)
        middleAndBottomLayout.addLayout(middleLayout)
        middleAndBottomLayout.addLayout(bottomLayout)
        mainSplitter.addWidget(topWidget)
        mainSplitter.addWidget(middleAndBottomWidget)
        mainSplitter.setSizes([500, 500])
        mainLayout = QVBoxLayout(tab)
        mainLayout.addWidget(mainSplitter)
        font = QFont('宋体', 14)
        groupBoxLeft.setFont(font)
        groupBoxRight.setFont(font)
        textEditLeft.setFont(font)
        stylesheet = 'QTextEdit { line-height: 150%; }'
        textEditLeft.document().setDefaultStyleSheet(stylesheet)
        textEditRight.setFont(font)
        textEditRight.document().setDefaultStyleSheet(stylesheet)
        textInput.setFont(font)
        colorPickerButton.setFont(font)
        highlightAllButton.setFont(font)
        clearHighlightButton.setFont(font)
        btnClearText.setFont(font)
        btnStartAnalysis.setFont(font)

    def openColorDialog(self):
        color = QColorDialog.getColor()
        if color.isValid():
            sender = self.sender()
            sender.setStyleSheet(f'color: {color.name()}')
            if sender.objectName() == 'colorPickerButton_tab1':
                self.color_tab1 = color
                if color == QColor(0, 0, 0):
                    self.color_tab1 = QColor(255, 255, 0)
                self.color_tab1 = QColor(self.color_tab1)
            else:  # inserted
                if sender.objectName() == 'colorPickerButton_tab2':
                    self.color_tab2 = color
                    if color == QColor(0, 0, 0):
                        self.color_tab1 = QColor(255, 255, 0)
                    self.color_tab2 = QColor(self.color_tab2)
                else:  # inserted
                    if sender.objectName() == 'colorPickerButton_tab3':
                        self.color_tab3 = color
                        if color == QColor(0, 0, 0):
                            self.color_tab1 = QColor(255, 255, 0)
                        self.color_tab3 = QColor(self.color_tab3)

    def highlight_text_in_editor(self, editor, text, color):
        if not text:
            return
        editor.moveCursor(QTextCursor.Start)
        while True:  # inserted
            found = editor.find(text)
            if found:
                editor.setTextBackgroundColor(color)
            else:  # inserted
                print('No more matches')
                break

    def clear_highlight(self, editor):
        editor.selectAll()
        editor.setTextBackgroundColor(QColor(255, 255, 255))
        self.setLineSpacing(editor, 1.5)

    def webview_highlight_text(self, color, web_view, text):
        color_name = color.name()
        js_code = f"""
        function highlightText() {{
            var bodyText = document.body.innerHTML;
            var searchStr = '{text}';
            var highlightStartTag = "<span style='background-color: {color_name}'>";
            var highlightEndTag = "</span>";
            var newText = "";
            var i = -1;
            var lcSearchStr = searchStr.toLowerCase();
            var lcBodyText = bodyText.toLowerCase();
            
            while (bodyText.length > 0) {{
                i = lcBodyText.indexOf(lcSearchStr, i+1);
                if (i < 0) {{
                    newText += bodyText;
                    bodyText = "";
                }} else {{
                    // skip anything inside an HTML tag
                    if (bodyText.lastIndexOf(">", i) >= bodyText.lastIndexOf("<", i)) {{
                        // skip anything inside a <script> block
                        if (lcBodyText.lastIndexOf("/script>", i) >= lcBodyText.lastIndexOf("<script", i)) {{
                            newText += bodyText.substring(0, i) + highlightStartTag + bodyText.substr(i, searchStr.length) + highlightEndTag;
                            bodyText = bodyText.substr(i + searchStr.length);
                            lcBodyText = bodyText.toLowerCase();
                            i = -1;
                        }}
                    }}
                }}
            }}
            document.body.innerHTML = newText;
        }}
        highlightText();
        """

        web_view.page().runJavaScript(js_code)

    def highlightAll(self):
        sender = self.sender()
        print(f'Highlight all in {sender.objectName()}')
        if sender.objectName() == 'highlightAllButton_tab1':
            text = self.textInput_tab1.text()
            color = self.color_tab1
            self.highlight_text_in_editor(self.text_edit1, text, color)
            self.highlight_text_in_editor(self.text_edit2, text, color)
            self.setLineSpacing(self.text_edit1, 1.5)
            self.setLineSpacing(self.text_edit2, 1.5)

            def save_web_view1_html(html):
                self.web_view1_html = html
            self.web_view1.page().toHtml(save_web_view1_html)
            self.webview_highlight_text(color, self.web_view1, text)
        else:  # inserted
            if sender.objectName() == 'highlightAllButton_tab2':
                text = self.textInput_tab2.text()
                color = self.color_tab2
                self.highlight_text_in_editor(self.text_edit2_1, text, color)
                self.highlight_text_in_editor(self.text_edit2_2, text, color)
                self.setLineSpacing(self.text_edit2_1, 1.5)
                self.setLineSpacing(self.text_edit2_2, 1.5)

                def save_web_view2_html(html):
                    self.web_view2_html = html
                self.web_view2.page().toHtml(save_web_view2_html)
                self.webview_highlight_text(color, self.web_view2, text)
            else:  # inserted
                if sender.objectName() == 'highlightAllButton_tab3':
                    text = self.textInput_tab3.text()
                    color = self.color_tab3
                    self.highlight_text_in_editor(self.text_edit3_1, text, color)
                    self.highlight_text_in_editor(self.text_edit3_2, text, color)
                    self.setLineSpacing(self.text_edit3_1, 1.5)
                    self.setLineSpacing(self.text_edit3_2, 1.5)

                    def save_web_view3_html(html):
                        self.web_view3_html = html
                    self.web_view3.page().toHtml(save_web_view3_html)
                    self.webview_highlight_text(color, self.web_view3, text)

    def clearHighlight(self):
        sender = self.sender()
        print(f'Clear highlight in {sender.objectName()}')
        if sender.objectName() == 'clearHighlightButton_tab1':
            self.clear_highlight(self.text_edit1)
            self.clear_highlight(self.text_edit2)
            self.web_view1.setHtml(self.web_view1_html)
        else:  # inserted
            if sender.objectName() == 'clearHighlightButton_tab2':
                self.clear_highlight(self.text_edit2_1)
                self.clear_highlight(self.text_edit2_2)
                self.web_view2.setHtml(self.web_view2_html)
            else:  # inserted
                if sender.objectName() == 'clearHighlightButton_tab3':
                    self.clear_highlight(self.text_edit3_1)
                    self.clear_highlight(self.text_edit3_2)
                    self.web_view3.setHtml(self.web_view3_html)

    def clearText(self):
        sender = self.sender()
        print(f'Clear text in {sender.objectName()}')
        if sender.objectName() == 'btnClearText_tab1':
            self.text_edit1.clear()
            self.text_edit2.clear()
        else:  # inserted
            if sender.objectName() == 'btnClearText_tab2':
                self.text_edit2_1.clear()
                self.text_edit2_2.clear()
            else:  # inserted
                if sender.objectName() == 'btnClearText_tab3':
                    self.text_edit3_1.clear()
                    self.text_edit3_2.clear()

    def startAnalysis(self):
        sender = self.sender()
        print(f'Start analysis in {sender.objectName()}')
        if sender.objectName() == 'btnStartAnalysis_tab1':
            self.btnStartAnalysis_tab1.setEnabled(False)
            try:
                chongfushouquan_compare(self)
            except:
                msg_box = QMessageBox(QMessageBox.Warning, '错误', '权利要求保护范围比较失败！')
                msg_box.setStyleSheet('QLabel{font-size: 20px;}')
                msg_box.exec_()
            self.btnStartAnalysis_tab1.setEnabled(True)
        else:  # inserted
            if sender.objectName() == 'btnStartAnalysis_tab2':
                self.btnStartAnalysis_tab2.setEnabled(False)
                try:
                    wenbenxiugai_compare(self)
                except:
                    msg_box = QMessageBox(QMessageBox.Warning, '错误', '文本修改对比失败！')
                    msg_box.setStyleSheet('QLabel{font-size: 20px;}')
                    msg_box.exec_()
                self.btnStartAnalysis_tab2.setEnabled(True)
            else:  # inserted
                if sender.objectName() == 'btnStartAnalysis_tab3':
                    self.btnStartAnalysis_tab3.setEnabled(False)
                    try:
                        chaofanweiduibi_compare(self)
                    except:
                        msg_box = QMessageBox(QMessageBox.Warning, '错误', '文本超范围对比失败！')
                        msg_box.setStyleSheet('QLabel{font-size: 20px;}')
                        msg_box.exec_()
                    self.btnStartAnalysis_tab3.setEnabled(True)

def chaofanweiduibi_compare(self):
    text_edit3_1_text = self.text_edit3_1.toPlainText()
    text_edit3_2_text = self.text_edit3_2.toPlainText()
    text_edit3_1_text = text_edit3_1_text.replace('（', '(')
    text_edit3_1_text = text_edit3_1_text.replace('）', ')')
    text_edit3_2_text = text_edit3_2_text.replace('（', '(')
    text_edit3_2_text = text_edit3_2_text.replace('）', ')')
    text_edit3_1_text = text_edit3_1_text.replace(' ', '')
    text_edit3_2_text = text_edit3_2_text.replace(' ', '')
    with open('text_edit3_1.txt', 'w') as f:
        f.write(text_edit3_1_text)
    with open('text_edit3_2.txt', 'w') as f:
        f.write(text_edit3_2_text)
    list1 = re.split('[,;:，。；：\r\n]', text_edit3_1_text)
    list2 = re.split('[,;:，。；：\r\n]', text_edit3_2_text)
    list1 = [x for x in list1 if x!= '']
    list2 = [x for x in list2 if x!= '']
    list1 = [re.sub('^\\d+\\.', '', item) for item in list1]
    list2 = [re.sub('^\\d+\\.', '', item) for item in list2]
    only_in_list1 = [item for item in list1 if item not in list2]
    only_in_list2 = [item for item in list2 if item not in list1]
    df_added = pd.DataFrame(columns=['新加的特征'])
    df_deleted = pd.DataFrame(columns=['删除的特征'])
    dmp = diff_match_patch()
    for item1 in only_in_list1:
        max_similarity = 0
        max_similarity_item = ''
        for item2 in only_in_list2:
            s = SequenceMatcher(None, item1, item2)
            if s.ratio() >= max_similarity:
                max_similarity = s.ratio()
                max_similarity_item = item2
        if max_similarity >= 0.8:
            diffs = dmp.diff_main(max_similarity_item, item1)
            dmp.diff_cleanupSemantic(diffs)
            html = dmp.diff_prettyHtml(diffs)
            df_added.loc[len(df_added)] = [html]
        else:  # inserted
            df_added.loc[len(df_added)] = [item1]
    for item in only_in_list2:
        df_deleted.loc[len(df_deleted)] = [item]
    html_added = df_added.to_html(escape=False, index=False)
    html_added = html_added.replace('&para;', '')
    html_added = '<style>body { font-size: 20px; line-height: 1.5; }</style>' + html_added
    html_deleted = df_deleted.to_html(escape=False, index=False)
    html_deleted = html_deleted.replace('&para;', '')
    html_deleted = '<style>body { font-size: 20px; line-height: 1.5; }</style>' + html_deleted
    style = '<style>body { font-size: 20px; line-height: 1.5; }</style>'
    html = f'\n    {style}\n    <table>\n        <tr>\n            <td valign=\"top\">{html_added}</td>\n            <td valign=\"top\">{html_deleted}</td>\n        </tr>\n    </table>\n    '
    self.web_view3.setHtml(html)
    self.web_view3.show()

def save_text(self):
    text_edit2_1_text = self.text_edit2_1.toPlainText()
    text_edit2_2_text = self.text_edit2_2.toPlainText()
    with open('text_edit2_1.txt', 'w') as f:
        f.write(text_edit2_1_text)
    with open('text_edit2_2.txt', 'w') as f:
        f.write(text_edit2_2_text)

def wenbenxiugai_compare(self):
    """用于文本修改对比\n    """  # inserted
    text_edit2_1_text = self.text_edit2_1.toPlainText()
    text_edit2_2_text = self.text_edit2_2.toPlainText()
    text_edit2_1_text = text_edit2_1_text.replace('（', '(')
    text_edit2_1_text = text_edit2_1_text.replace('）', ')')
    text_edit2_2_text = text_edit2_2_text.replace('（', '(')
    text_edit2_2_text = text_edit2_2_text.replace('）', ')')
    text_edit2_1_text = text_edit2_1_text.replace(' ', '')
    text_edit2_2_text = text_edit2_2_text.replace(' ', '')
    self.text_edit2_1.setText(text_edit2_1_text)
    self.text_edit2_2.setText(text_edit2_2_text)
    save_text(self)
    dmp = diff_match_patch()
    diffs = dmp.diff_main(text_edit2_2_text, text_edit2_1_text)
    dmp.diff_cleanupSemantic(diffs)
    html = dmp.diff_prettyHtml(diffs)
    html = html.replace('&para;', '')
    html = '<style>body { font-size: 20px; line-height: 1.5; }</style>' + html

    def diffs_to_html(diffs):
        html = []
        for op, data in diffs:
            text = data.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br>')
            if op == 0:
                html.append(text)
            else:  # inserted
                if op == 1:
                    html.append(f'<span style=\'color: #0000ff;\'>{text}</span>')
                else:  # inserted
                    if op == (-1):
                        html.append(f'<span style=\'color: #ff0000;\'>{text}</span>')
        return ''.join(html)
    diffs = dmp.diff_main(text_edit2_1_text, text_edit2_2_text)
    dmp.diff_cleanupSemantic(diffs)
    html1 = diffs_to_html([(op, data) for op, data in diffs if op!= 1])
    html2 = diffs_to_html([(op, data) for op, data in diffs if op!= (-1)])
    html1 = '<p style=\"line-height: 150%;\">' + html1 + '</p>'
    html2 = '<p style=\"line-height: 150%;\">' + html2 + '</p>'
    self.text_edit2_1.setHtml(html1)
    self.text_edit2_2.setHtml(html2)
    self.web_view2.setHtml(html)
    self.web_view2.show()

def save_text1(self):
    cur_path = self.cur_path
    with open(os.path.join(cur_path, '修改后的权利要求.txt'), 'w', encoding='utf-8') as f:
        f.write(self.text_edit1.toPlainText())

def save_text2(self):
    cur_path = self.cur_path
    with open(os.path.join(cur_path, '修改前的权利要求.txt'), 'w', encoding='utf-8') as f:
        f.write(self.text_edit2.toPlainText())

def get_filename_without_extension(file_path):
    file_name = os.path.basename(file_path)
    file_name_without_extension = os.path.splitext(file_name)[0]
    return file_name_without_extension

def claim_get(input_file_path, output_file_name):
    """用于获取权利要求中所有的技术方案，\n    input_file_path: 权利要求文件路径\n    output_file_name: 输出文件名，输入的格式是序列化的json文件\n    Returns:\n        _type_: 返回元组（string 权利要求，string 技术方案引用的权利要求，string 技术方案）\n        技术方案引用的权利要求中如果有0，例如\'1,0\'，表示权利要求引用结束。\n    """  # inserted
    cur_path = os.path.dirname(os.path.realpath(__file__))
    src_file_path = os.path.join(cur_path, '权利要求.txt')
    dst_file_path = os.path.join(cur_path, 'ClaimExtractor\\权利要求.txt')
    if os.path.abspath(input_file_path)!= os.path.abspath(src_file_path):
        shutil.copy2(input_file_path, src_file_path)
    try:
        os.remove(dst_file_path)
    except OSError as e:
        print(f'Error: {e.strerror}')
    shutil.copy2(src_file_path, dst_file_path)
    try:
        if os.path.exists(os.path.join(cur_path, 'ClaimExtractor\\result.json')):
            os.remove(os.path.join(cur_path, 'ClaimExtractor\\result.json'))
    except OSError as e:
        print(f'Error: {e.strerror}')
    try:
        exit_code = subprocess.call([os.path.join(cur_path, 'ClaimExtractor', 'ClaimExtractor.exe')])
    except:
        print('Error: 执行ClaimExtractor.exe出错')
        return False
    if exit_code!= 0:
        print('ClaimExtractor.exe 运行失败')
        with open(os.path.join(cur_path, 'ClaimExtractor\\运行结果.txt'), 'r', encoding='utf-8') as f:
            msg = f.read()
        msg_box = QMessageBox(QMessageBox.Warning, '错误', f'权利要求提取失败，应该是权利要求不规范，请检查权利要求是否符合格式要求。\n{msg}')
        msg_box.setStyleSheet('QLabel{font-size: 20px;}')
        msg_box.exec_()
        return False
    print('ClaimExtractor.exe 运行成功')
    if os.path.exists(os.path.join(cur_path, 'ClaimExtractor\\result.json')):
        shutil.copy2(
        os.path.join(cur_path, "ClaimExtractor\\result.json"),
        os.path.join(cur_path, f"{output_file_name}.json")
    )
        # shutil.copy2(os.path.join(cur_path, '{output_file_name}{output_file_name}.json'))

def findDuplicateTechnicalSolutions(json1_path, json2_path, threshold=0.8, regex_pattern='', html_output='相似度较高的技术方案.html'):
    """_summary_\n\n    Args:\n        json1_path (_type_): 提取到的权利要求a的所有技术方案\n        json2_path (_type_): 提取到的权利要求b的所有技术方案\n        threshold (float, optional): 相似度阈值设置. Defaults to 0.8.\n        regex_pattern (str, optional): 符合正则表达式的句子不参与相似度的比较. Defaults to \"\".\n    """  # inserted

    def split_text(text):
        return re.split('[,;:，。；：\r\n]', text)
    data1 = None
    data2 = None
    with open(json1_path, 'r', encoding='utf-8') as f:
        data1 = json.load(f)
    with open(json2_path, 'r', encoding='utf-8') as f:
        data2 = json.load(f)
    list1 = [(item['Item1'], item['Item2'], split_text(item['Item3'])) for item in data1]
    list2 = [(item['Item1'], item['Item2'], split_text(item['Item3'])) for item in data2]
    quanA = get_filename_without_extension(json1_path)
    quanB = get_filename_without_extension(json2_path)
    df = pd.DataFrame(columns=['类别', quanA, quanB, '相似度', '技术方案标记'])
    jishufanganbiaoji = 0
    for i in range(len(list1)):
        for j in range(len(list2)):
            claim1 = list1[i][0]
            claim2 = list2[j][0]
            if regex_pattern!= '':
                filtered_list1 = [item for item in list1[i][2] if not re.match(regex_pattern, item)]
                filtered_list2 = [item for item in list2[j][2] if not re.match(regex_pattern, item)]
            else:  # inserted
                filtered_list1 = list1[i][2]
                filtered_list2 = list2[j][2]
            set1 = set(filtered_list1)
            set2 = set(filtered_list2)
            set1.discard('')
            set2.discard('')
            set1 = {re.sub('^\\d+\\.', '', item) for item in set1}
            set2 = {re.sub('^\\d+\\.', '', item) for item in set2}
            set1 = {item for item in set1 if not re.match(regex_pattern, item)}
            set2 = {item for item in set2 if not re.match(regex_pattern, item)}
            set1 = {item.replace('（', '(').replace('）', ')') for item in set1}
            set2 = {item.replace('（', '(').replace('）', ')') for item in set2}
            intersection = len(set1 & set2)
            union = len(set1 | set2)
            similarity = intersection / float(union)
            if similarity >= threshold:
                print(f'【权利要求A】中：权利要求{list1[i][0]}（{list1[i][1]}）和【权利要求B】中：权利要求{list2[j][0]}（{list2[j][1]}）的技术方案之间的Jaccard相似度为{similarity}。')
                jishufanganbiaoji += 1
                df.loc[len(df)] = {'类别': '技术方案', quanA: f'权利要求{list1[i][0]}（{list1[i][1]}）', quanB: f'权利要求{list2[j][0]}（{list2[j][1]}）', '相似度': similarity, '技术方案标记': jishufanganbiaoji}
                only_in_set1 = set1 - set2
                only_in_set2 = set2 - set1
                similar_pairs1 = []
                for item1 in only_in_set1:
                    max_ratio = 0
                    max_item2 = ''
                    for item2 in only_in_set2:
                        s = SequenceMatcher(None, item1, item2)
                        if s.ratio() > max_ratio:
                            max_ratio = s.ratio()
                            max_item2 = item2
                    if max_ratio >= threshold:
                        similar_pairs1.append((item1, max_item2))
                    else:  # inserted
                        similar_pairs1.append((item1, ''))
                similar_pairs2 = []
                for item1 in only_in_set2:
                    max_ratio = 0
                    max_item2 = ''
                    for item2 in only_in_set1:
                        s = SequenceMatcher(None, item1, item2)
                        if s.ratio() > max_ratio:
                            max_ratio = s.ratio()
                            max_item2 = item2
                    if max_ratio >= threshold:
                        similar_pairs2.append((item1, max_item2))
                    else:  # inserted
                        similar_pairs2.append((item1, ''))
                print('stop')
                dmp = diff_match_patch()
                html_output1 = '<div>'
                for pair in similar_pairs1:
                    diffs = dmp.diff_main(pair[1], pair[0])
                    dmp.diff_cleanupSemantic(diffs)
                    html = dmp.diff_prettyHtml(diffs)
                    html_output1 += '<p>' + html + '</p>'
                html_output1 += '</div>'
                html_output2 = '<div>'
                for pair in similar_pairs2:
                    diffs = dmp.diff_main(pair[1], pair[0])
                    dmp.diff_cleanupSemantic(diffs)
                    html = dmp.diff_prettyHtml(diffs)
                    html_output2 += '<p>' + html + '</p>'
                html_output2 += '</div>'
                df.loc[len(df)] = {'类别': '区别特征', quanA: html_output1, quanB: html_output2, '相似度': similarity, '技术方案标记': jishufanganbiaoji}
    cols = list(df)
    cols.insert(0, cols.pop(cols.index('技术方案标记')))
    df = df.loc[:, cols]
    df = df.sort_values(by=['相似度', '技术方案标记'], ascending=[False, True])
    df.drop(['技术方案标记'], axis=1, inplace=True)

    def highlight_sim_1(s):
        """\n        highlight the entire row in red if \'相似度\' is 1\n        """  # inserted
        is_sim_1 = s == 1
        return ['background-color: red' if v else '' for v in is_sim_1]

    def center_first_col(val):
        """\n        center the text in the first column\n        """  # inserted
        return 'text-align: center'
    styled_df = df.style.applymap(center_first_col, subset=pd.IndexSlice[:, ['类别']]).apply(highlight_sim_1, subset=['相似度'])
    styled_df.to_html(html_output, escape=False)
    with open(html_output, 'r', encoding='utf-8') as f:
        html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table')
    table['style'] = 'width:100%;border-collapse:collapse;'
    for td in soup.find_all('td'):
        td['style'] = 'border: 1px solid black;'
    for th in soup.find_all('th'):
        th['style'] = 'border: 1px solid black;'
    for th in soup.find_all('th'):
        if th.text == quanA or th.text == quanB:
            th['style'] = th['style'] + ';width:50%;'
    with open(html_output, 'w', encoding='utf-8') as f:
        f.write(str(soup))

def findDuplicateTechnicalSolutions(json1_path, json2_path, threshold=0.8, regex_pattern='', html_output='相似度较高的技术方案.html'):
    """_summary_\n\n    Args:\n        json1_path (_type_): 提取到的权利要求a的所有技术方案\n        json2_path (_type_): 提取到的权利要求b的所有技术方案\n        threshold (float, optional): 相似度阈值设置. Defaults to 0.8.\n        regex_pattern (str, optional): 符合正则表达式的句子不参与相似度的比较. Defaults to \"\".\n    """  # inserted

    def split_text(text):
        return re.split('[,;:，。；：\r\n]', text)
    data1 = None
    data2 = None
    with open(json1_path, 'r', encoding='utf-8') as f:
        data1 = json.load(f)
    with open(json2_path, 'r', encoding='utf-8') as f:
        data2 = json.load(f)
    list1 = [(item['Item1'], item['Item2'], split_text(item['Item3'])) for item in data1]
    list2 = [(item['Item1'], item['Item2'], split_text(item['Item3'])) for item in data2]
    quanA = get_filename_without_extension(json1_path)
    quanB = get_filename_without_extension(json2_path)
    df = pd.DataFrame(columns=['类别', quanA, quanB, '相似度', '技术方案标记'])
    jishufanganbiaoji = 0
    for i in range(len(list1)):
        for j in range(len(list2)):
            claim1 = list1[i][0]
            claim2 = list2[j][0]
            if regex_pattern!= '':
                filtered_list1 = [item for item in list1[i][2] if not re.match(regex_pattern, item)]
                filtered_list2 = [item for item in list2[j][2] if not re.match(regex_pattern, item)]
            else:  # inserted
                filtered_list1 = list1[i][2]
                filtered_list2 = list2[j][2]
            set1 = set(filtered_list1)
            set2 = set(filtered_list2)
            set1.discard('')
            set2.discard('')
            set1 = {re.sub('^\\d+\\.', '', item) for item in set1}
            set2 = {re.sub('^\\d+\\.', '', item) for item in set2}
            set1 = {item for item in set1 if not re.match(regex_pattern, item)}
            set2 = {item for item in set2 if not re.match(regex_pattern, item)}
            set1 = {item.replace('（', '(').replace('）', ')') for item in set1}
            set2 = {item.replace('（', '(').replace('）', ')') for item in set2}
            intersection = len(set1 & set2)
            union = len(set1 | set2)
            similarity = intersection / float(union)
            if similarity >= threshold:
                print(f'【权利要求A】中：权利要求{list1[i][0]}（{list1[i][1]}）和【权利要求B】中：权利要求{list2[j][0]}（{list2[j][1]}）的技术方案之间的Jaccard相似度为{similarity}。')
                jishufanganbiaoji += 1
                df.loc[len(df)] = {'类别': '技术方案', quanA: f'权利要求{list1[i][0]}（{list1[i][1]}）', quanB: f'权利要求{list2[j][0]}（{list2[j][1]}）', '相似度': similarity, '技术方案标记': jishufanganbiaoji}
                only_in_set1 = set1 - set2
                only_in_set2 = set2 - set1
                similar_pairs1 = []
                for item1 in only_in_set1:
                    max_ratio = 0
                    max_item2 = ''
                    for item2 in only_in_set2:
                        s = SequenceMatcher(None, item1, item2)
                        if s.ratio() > max_ratio:
                            max_ratio = s.ratio()
                            max_item2 = item2
                    if max_ratio >= threshold:
                        similar_pairs1.append((item1, max_item2))
                    else:  # inserted
                        similar_pairs1.append((item1, ''))
                similar_pairs2 = []
                for item1 in only_in_set2:
                    max_ratio = 0
                    max_item2 = ''
                    for item2 in only_in_set1:
                        s = SequenceMatcher(None, item1, item2)
                        if s.ratio() > max_ratio:
                            max_ratio = s.ratio()
                            max_item2 = item2
                    if max_ratio >= threshold:
                        similar_pairs2.append((item1, max_item2))
                    else:  # inserted
                        similar_pairs2.append((item1, ''))
                print('stop')
                dmp = diff_match_patch()
                html_output1 = '<div>'
                for pair in similar_pairs1:
                    diffs = dmp.diff_main(pair[1], pair[0])
                    dmp.diff_cleanupSemantic(diffs)
                    html = dmp.diff_prettyHtml(diffs)
                    html_output1 += '<p>' + html + '</p>'
                html_output1 += '</div>'
                html_output2 = '<div>'
                for pair in similar_pairs2:
                    diffs = dmp.diff_main(pair[1], pair[0])
                    dmp.diff_cleanupSemantic(diffs)
                    html = dmp.diff_prettyHtml(diffs)
                    html_output2 += '<p>' + html + '</p>'
                html_output2 += '</div>'
                df.loc[len(df)] = {'类别': '区别特征', quanA: html_output1, quanB: html_output2, '相似度': similarity, '技术方案标记': jishufanganbiaoji}
    cols = list(df)
    cols.insert(0, cols.pop(cols.index('技术方案标记')))
    df = df.loc[:, cols]
    df = df.sort_values(by=['相似度', '技术方案标记'], ascending=[False, True])
    df.drop(['技术方案标记'], axis=1, inplace=True)

    def highlight_sim_1(s):
        """\n        highlight the entire row in red if \'相似度\' is 1\n        """  # inserted
        is_sim_1 = s == 1
        return ['background-color: red' if v else '' for v in is_sim_1]

    def center_first_col(val):
        """\n        center the text in the first column\n        """  # inserted
        return 'text-align: center'
    styled_df = df.style.applymap(center_first_col, subset=pd.IndexSlice[:, ['类别']]).apply(highlight_sim_1, subset=['相似度'])
    styled_df.to_html(html_output, escape=False)
    with open(html_output, 'r', encoding='utf-8') as f:
        html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table')
    table['style'] = 'width:100%;border-collapse:collapse;'
    for td in soup.find_all('td'):
        td['style'] = 'border: 1px solid black;'
    for th in soup.find_all('th'):
        th['style'] = 'border: 1px solid black;'
    for th in soup.find_all('th'):
        if th.text == quanA or th.text == quanB:
            th['style'] = th['style'] + ';width:50%;'
    with open(html_output, 'w', encoding='utf-8') as f:
        f.write(str(soup))

def checkClaimProtectionRangeEquality(claimA_path, ClaimB_path, threshold=0.9, html_output_path='比较结果.html'):
    """_summary_\n    检查两个权利要求的所有技术方案之间是否有保护范围相同的情况\n    \"忽略特征正则库.txt\"是用来忽略不应该参与比较的特征，例如，其特征在于，根据权利要求1所述的\n    Args:\n        claimA_path (_type_): 一般为修改后的权利要求路径，编码格式推荐utf-8\n        ClaimB_path (_type_): 一般为修改前的权利要求路径，编码格式推荐utf-8\n        threshold (float, optional): jaccard相似度默认0.9. Defaults to 0.9.\n        html_output_path (str, optional): 输出的检测报告html路径，设置有默认值. Defaults to \"比较结果.html\".\n    """  # inserted
    regex_pattern_raw = '^[\\d]+\\.根据权利要求[\\d]+|^其特征在于|^其特征是|\\d\\.如权利要求\\d所述的'
    regex_pattern = regex_pattern_raw
    cur_path = os.path.dirname(os.path.realpath(__file__))
    if os.path.exists(os.path.join(cur_path, '忽略特征正则库.txt')):
        with open(os.path.join(cur_path, '忽略特征正则库.txt'), 'r', encoding='utf-8') as f:
            regex_pattern = f.read()
    else:  # inserted
        with open(os.path.join(cur_path, '忽略特征正则库.txt'), 'w', encoding='utf-8') as f:
            f.write(regex_pattern_raw)
        regex_pattern = regex_pattern_raw
    quanA = get_filename_without_extension(claimA_path)
    quanB = get_filename_without_extension(ClaimB_path)
    if quanA == quanB:
        quanB = quanB + '副本'
    get1 = claim_get(input_file_path=claimA_path, output_file_name=quanA)
    if get1 == False:
        return False
    get2 = claim_get(input_file_path=ClaimB_path, output_file_name=quanB)
    if get2 == False:
        return False
    current_file_path = os.path.abspath(__file__)
    directory = os.path.dirname(current_file_path)
    file_path1 = os.path.join(directory, f'{quanA}.json')
    file_path2 = os.path.join(directory, f'{quanB}.json')
    findDuplicateTechnicalSolutions(file_path1, file_path2, regex_pattern=regex_pattern, threshold=threshold, html_output=os.path.join(cur_path, html_output_path))

def chongfushouquan_compare(self):
    self.text_edit1.setText(self.text_edit1.toPlainText().replace(' ', ''))
    self.text_edit2.setText(self.text_edit2.toPlainText().replace(' ', ''))
    self.setLineSpacing(self.text_edit1, 1.5)
    self.setLineSpacing(self.text_edit2, 1.5)
    save_text1(self)
    save_text2(self)
    cur_path = self.cur_path
    with open(os.path.join(cur_path, '修改后的权利要求.txt'), 'w', encoding='utf-8') as f:
        f.write(self.text_edit1.toPlainText())
    with open(os.path.join(cur_path, '修改前的权利要求.txt'), 'w', encoding='utf-8') as f:
        f.write(self.text_edit2.toPlainText())
    get3 = checkClaimProtectionRangeEquality(os.path.join(cur_path, '修改后的权利要求.txt'), os.path.join(cur_path, '修改前的权利要求.txt'), threshold=0.85, html_output_path='比较结果.html')
    if get3 == False:
        print('权利要求提取出错，可能是权利要求撰写格式不正确，请检查权利要求是否符合格式要求。')
        return False
    current_dir = os.path.dirname(os.path.abspath(__file__))
    html_file_path = os.path.join(current_dir, '比较结果.html')
    with open(html_file_path, 'r', encoding='utf-8') as file:
        html_content = file.read()
    html_content = '<style>body { font-size: 20px; line-height: 1.5; }</style>' + html_content
    self.web_view1.setHtml(html_content)
    self.web_view1.show()
if __name__ == '__main__':
    app = QApplication(sys.argv)
    mainWindow = MainWindow()
    mainWindow.show()
    sys.exit(app.exec_())
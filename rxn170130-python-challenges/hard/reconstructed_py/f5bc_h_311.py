# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: C:\Users\73B5~1\AppData\Local\Temp\serious_python_tempe55a9d77\main.py
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2024-05-28 15:45:55 UTC (1716911155)

import asyncio
import subprocess
import time
import re
import flet as ft
import sys
import os
from lang_text.lang import *
from ozon.get_other_info_cls import GetOtherInfo
from ozon.seller_sku import OzonSellerApiParser
from ozon.version_with_api import OzonApiParser
from ser.service import req, create_unique_login_password, link_creator, add_email, get_id
from wb.add_similar_query import get_other_query
from wb.anal_position import PositionQuery
from wb.dest_data import CITIES
from wb.main_brand_feedback_parser import ParseFeedbackBrand
from wb.main_brand_parse import ParseBrandWB
from wb.main_category_feedback_parser import ParseFeedbackCategory
from wb.main_category_parse import ParseCategoryWB
from wb.main_seller_feedback_parser import ParseFeedbackSeller
from wb.main_seller_parser import ParseSellerWB
from loguru import logger
from wb.main_sku_list_parser import ParseSkuListWB
from wb.speed_test_func import speed_test_all_func
os.makedirs('C:\\parser-result', exist_ok=True)
os.makedirs('C:\\parser-result\\license', exist_ok=True)
os.makedirs('C:\\parser-result\\logs', exist_ok=True)
config = {'handlers': [{'sink': sys.stdout, 'format': '{process}-{level}{name}-{line} - {time} - {message}', 'level': 'DEBUG'}, {'sink': 'C:\\parser-result\\logs\\log.log', 'format': '{process}-{level}{name}-{line} - {time} - {message}', 'level': 'INFO', 'rotation': '5 MB', 'enqueue': True}], 'extra': {'user': 'someone'}}
logger.configure(**config)
logger.debug('Запуск')

def select_file_in_explorer(file_name):
    logger.debug('select_file_in_explorer')
    subprocess.Popen(['explorer', '/select,', file_name])

def check():
    try:
        with open('C:\\parser-result\\license\\license.txt', encoding='utf-8') as file:
            lines = file.readlines()
            if len(lines) >= 2:
                e = lines[0].strip().split(':')[1]
                k = lines[1].strip().split(':')[1]
                logger.debug(e)
                logger.debug(k)
                a, b, _json = req(e, k)
                logger.debug('Ответ получен')
            return (a, b, _json)
    except Exception as err:
            logger.error(err)
            return ('client' == False, 'Программа не активирована. Функциональность ограничена', {})

def no_letters(text):
    return not bool(re.search('[a-zA-Zа-яА-Я]', text))

def smart_split(text: str) -> list:
    """Определяем разделитель"""  # inserted
    logger.debug(f'smart split {text}')
    lst = re.split('[,\\n;\\r ]', text)
    lst = [item.strip() for item in lst if item.strip()]
    logger.debug(f'smart split result {lst}')
    return lst

def location_choose():
    """Функция выбора локации"""  # inserted
    return ft.Dropdown(label='Выберите локацию (необязательно)', hint_text='Выберите локацию при необходимости', options=[ft.dropdown.Option(city) for city in CITIES], width=700)

def location_ozon_choose():
    """Функция выбора локации для озона"""  # inserted
    return ft.Dropdown(label='Выберите локацию (необязательно)', hint_text='Выберите локацию при необходимости', options=[ft.dropdown.Option(city) for city in CITIES], width=700)

@logger.catch
def main(page: ft.Page):
    page.title = f'mp_parser v {VERSION}'
    page.theme_mode = 'dark'
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.window_width = 900
    page.window_height = 500
    page.window_resizable = True
    create_unique_login_password()
    res, msg, _json = check()
    print(_json)
    go_home_btn = _json.get('last_version', True)
    update_price = _json.get('version_last_version', VERSION)
    btn_second_change = _json.get('buy_price')
    license_client = _json.get('link')
    textfield_proxy = _json.get('update_price')
    place_input_and_other = ft.ProgressRing()
    pr = ft.Text('Дождитесь окончания работы')
    if res:
        textfield_proxy = None
    last_version = _json.get('license')
    if res:
        page.title = f'mp_parser v {VERSION} - Полная версия'
    else:  # inserted
        page.title = f'mp_parser v {VERSION} - Пробная версия'
    page.snack_bar = ft.SnackBar(content=ft.Text('Hello'), action='Alright!')
    page.snack_bar = ft.SnackBar(ft.Text(f'{msg}'))
    page.snack_bar.open = True
    page.update()

    def add_progress_bar():
        """Добавляет прогресс-бар и текс"""  # inserted
        page.add(ft.Row([pr, pr_text], alignment=ft.MainAxisAlignment.CENTER))

    def del_progress_bar():
        """Удаляет прогресс-бар и текс"""  # inserted
        pr.value = 0
        pr_text.disabled = True
        page.update()

    def wb_seller_parser_init(e: ft.ControlEvent):
        """Все товары продавца"""  # inserted
        place_input_and_other(wb_seller_parser, LINK_WB_PARSE_SELLER, location=True, more_info=True)

    def wb_seller_parser(e: ft.ControlEvent):
        """Все товары продавца"""  # inserted
        if 'seller' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_SELLER}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseSellerWB(url_input.value, dest=location_input.value, more_info=need_more_checkbox.value).parse()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_brand_parser_init(e: ft.ControlEvent):
        """Все товары бренда"""  # inserted
        place_input_and_other(wb_brand_parser, LINK_WB_PARSE_BRAND, location=True, more_info=True)

    def wb_brand_parser(e: ft.ControlEvent):
        """Все товары бренда"""  # inserted
        if 'brands' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_BRAND}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseBrandWB(url_input.value, dest=location_input.value, more_info=need_more_checkbox.value).parse()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_category_parser_init(e: ft.ControlEvent):
        """Все товары категории"""  # inserted
        place_input_and_other(wb_category_parser, LINK_WB_PARSE_CATEGORY, location=True, more_info=True)

    def wb_category_parser(e: ft.ControlEvent):
        """Все товары категории"""  # inserted
        if 'catalog' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_CATEGORY}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseCategoryWB(url_input.value, dest=location_input.value, more_info=need_more_checkbox.value).parse()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_feedback_seller_parser_init(e: ft.ControlEvent):
        """Все отзывы продавца"""  # inserted
        place_input_and_other(wb_feedback_seller_parser, LINK_WB_PARSE_SELLER)

    def wb_feedback_seller_parser(e: ft.ControlEvent):
        """Все отзывы продавца"""  # inserted
        if 'seller' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_SELLER}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseFeedbackSeller(url_input.value).parse_async()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_sku_list_parser_init(e: ft.ControlEvent):
        """Все товары из списка sku"""  # inserted
        place_input_and_other(wb_sku_list_parser, SKU_WB_PARSE, big_input=True, location=True, more_info=True)

    def wb_sku_list_parser(e: ft.ControlEvent):
        """Все товары из списка sku"""  # inserted
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        list_sku = smart_split(url_input.value)
        start = time.time()
        add_progress_bar()
        try:
            result = ParseSkuListWB(list_sku, dest=location_input.value, more_info=need_more_checkbox.value).parse_async()
        except Exception as error:
            del_progress_bar()
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_rank_parser_init(e: ft.ControlEvent):
        """Анализ поисковой выдачи"""  # inserted
        place_input_and_other(wb_rank_parser, SKU_WB_PARSE, big_input=True, second_field=True, text_for_second_field=SEARCH_PHRASE, second_button_action=wb_rank_add_keywords)

    def wb_rank_add_keywords(e: ft.ControlEvent):
        try:
            old_query = second_input.value
            other_keys = get_other_query(second_input.value)
            logger.debug(other_keys)
            if not other_keys:
                page.snack_bar = ft.SnackBar(ft.Text(f'{OTHER_QUERY_NOT_KEYS}'), bgcolor=ft.colors.RED_500)
                page.snack_bar.open = True
                page.update()
                return
            second_input.value = old_query + ',' + ','.join(other_keys)
            page.update()
        except Exception:
            page.snack_bar = ft.SnackBar(ft.Text(f'{OTHER_QUERY_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            page.update()
        print('Добавить')

    def wb_rank_parser(e: ft.ControlEvent):
        """Анализ поисковой выдачи"""  # inserted
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        list_sku = smart_split(url_input.value)
        list_search = str(second_input.value).split(',')
        start = time.time()
        add_progress_bar()
        try:
            result = PositionQuery(keywords=list_search, sku_list=list_sku).parse_async()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_feedback_brand_parser_init(e: ft.ControlEvent):
        """Все отзывы бренда"""  # inserted
        place_input_and_other(wb_feedback_brand_parser, LINK_WB_PARSE_BRAND)

    def wb_feedback_brand_parser(e: ft.ControlEvent):
        """Все отзывы бренда"""  # inserted
        if 'brands' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_BRAND}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseFeedbackBrand(url_input.value).parse_async()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def wb_feedback_category_parser_init(e: ft.ControlEvent):
        """Все отзывы категории"""  # inserted
        place_input_and_other(wb_feedback_category_parser, LINK_WB_PARSE_CATEGORY)

    def wb_feedback_category_parser(e: ft.ControlEvent):
        """Все отзывы категории"""  # inserted
        if 'catalog' not in url_input.value:
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LINK_WB_CATEGORY}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        start = time.time()
        add_progress_bar()
        try:
            result = ParseFeedbackCategory(url_input.value).parse_async()
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def save_proxy(e):
        global non_empty_lines  # inserted
        pass
        if textfield_proxy.value:
            lines = textfield_proxy.value.splitlines()
            non_empty_lines = [line for line in lines if line.strip()!= '']
            cleaned_text = '\n'.join(non_empty_lines)
            with open('C:\\parser-result\\license\\proxy.txt', 'w', encoding='utf-8') as file:
                file.write(cleaned_text)
        dlg_modal_proxy.open = False
        page.update()

    def check_url_seller(e):
        """Проверяет ссылку"""  # inserted
        if 'seller' in ozon_url_input.value:
            submit_btn.disabled = False
            page.update()
        else:  # inserted
            submit_btn.disabled = True
            page.update()

    def close_dlg(e):
        dlg_modal_proxy.open = False
        slow_speed_checkbox.value = False
        page.update()
    speed_test = ft.TextField(label='Вставьте прокси в формате: ip:port:login:password', width=900, height=700, multiline=True, min_lines=7)
    display_methods_wb = ft.AlertDialog(modal=True, title=ft.Text('Добавить прокси'), content=ft.Container(content=speed_test, width=600, height=400, padding=10), actions=[ft.TextButton('Купить прокси', on_click=lambda e: page.launch_url(BUY_PROXY_URL)), ft.TextButton('Отмена', on_click=close_dlg), ft.TextButton('Готово', on_click=save_proxy)], actions_alignment=ft.MainAxisAlignment.END, on_dismiss=lambda e: print('Modal dialog dismissed!'))

    def get_saved_proxy():
        """Отдает уже сохраненные прокси"""  # inserted
        try:
            with open('C:\\parser-result\\license\\proxy.txt', 'r', encoding='utf-8') as file:
                list_proxy = file.readlines()
                if list_proxy:
                    return list_proxy
        except Exception:
                return None

    def open_dlg_modal(e):
        page.dialog = dlg_modal_proxy
        dlg_modal_proxy.open = True
        list_proxy = get_saved_proxy()
        if list_proxy:
            textfield_proxy.value = ''.join(list_proxy)
        page.update()

    def ozon_get_sku_area(e):
        global slow_speed_checkbox  # inserted
        global ozon_url_input  # inserted
        global submit_btn  # inserted
        global location_input  # inserted
        global is_register_checkbox  # inserted
        page.clean()
        page.add(go_home_btn())
        slow_speed_checkbox = ft.Checkbox(label='Использовать прокси?              ', value=False, tooltip='Без прокси могут собраться не все данные или вообще не собраться', on_change=open_dlg_modal)
        is_register_checkbox = ft.Checkbox(label='Цены для зарегистрированных', disabled=True, value=False, tooltip='Для зарегистрированных пользователей цена может немного отличаться, примерно на 1.5%. Функция доступна только в полной версии')
        ozon_url_input = ft.TextField(label='Вставьте ссылку на продавца', width=700, on_change=check_url_seller)
        submit_btn = ft.FilledButton(text='Старт', width=150, on_click=get_sku_for_seller, disabled=True)
        page.add(ft.Row([ozon_url_input], alignment=ft.MainAxisAlignment.CENTER))
        location_input = location_ozon_choose()
        location_input.tooltip = 'Можно выбрать конкретный город - это влияет на цену, срок доставки и доступность. По умолчанию будет Москва. Функция доступна только в полной версии'
        location_input.disabled = True
        page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([slow_speed_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([is_register_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([submit_btn], alignment=ft.MainAxisAlignment.CENTER))

    def get_sku_for_seller(e):
        """Получение артикулов для продавца"""  # inserted
        global non_empty_lines  # inserted
        url = ozon_url_input.value
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        if 'non_empty_lines' not in locals() and 'non_empty_lines' not in globals():
            non_empty_lines = None
        try:
            start = time.time()
            add_progress_bar()
            result = asyncio.run(OzonSellerApiParser(url=url, slow_speed=slow_speed_checkbox.value, location=location_input.value, is_register=is_register_checkbox.value, proxies_list=non_empty_lines).main())
        except Exception as err:
            logger.error(err)
            page.snack_bar = ft.SnackBar(ft.Text(f'{err}'), bgcolor=ft.colors.RED_500, duration=400000)
            page.snack_bar.open = True
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            time.sleep(2)
            logger.debug(result)
            page.snack_bar = ft.SnackBar(ft.Text(f'Работа выполнена за {int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            ozon_url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def ozon_check_url_category(e):
        """Проверяет ссылку для категории"""  # inserted
        if 'category' in url_input.value:
            submit_btn.disabled = False
            page.update()
        else:  # inserted
            submit_btn.disabled = True
            page.update()

    def ozon_get_sku_category_area(e):
        global brand_exist  # inserted
        global slow_speed_checkbox  # inserted
        global url_input  # inserted
        global submit_btn  # inserted
        global location_input  # inserted
        global is_register_checkbox  # inserted
        page.clean()
        page.add(go_home_btn())
        slow_speed_checkbox = ft.Checkbox(label='Использовать прокси?              ', value=False, tooltip='Без прокси могут собраться не все данные или вообще не собраться', on_change=open_dlg_modal)
        is_register_checkbox = ft.Checkbox(label='Цены для зарегистрированных', value=False)
        brand_exist = ft.Checkbox(label='В ссылке есть бренд                  ', value=False)
        url_input = ft.TextField(label='Вставьте ссылку на категорию', width=700, on_change=ozon_check_url_category)
        submit_btn = ft.FilledButton(text='Старт', width=150, on_click=ozon_get_sku_category, disabled=True)
        page.add(ft.Row([url_input], alignment=ft.MainAxisAlignment.CENTER))
        location_input = location_ozon_choose()
        location_input.tooltip = 'Можно выбрать конкретный город - это влияет на цену, срок доставки и доступность. По умолчанию будет Москва. Функция доступна только в полной версии'
        location_input.disabled = True
        page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([slow_speed_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([brand_exist], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([is_register_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([submit_btn], alignment=ft.MainAxisAlignment.CENTER))

    def ozon_get_sku_category(e):
        """Получение артикулов"""  # inserted
        global non_empty_lines  # inserted
        url = url_input.value
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        if 'non_empty_lines' not in locals() and 'non_empty_lines' not in globals():
            non_empty_lines = None
        try:
            start = time.time()
            add_progress_bar()
            result = asyncio.run(OzonApiParser(url=url, slow_speed=slow_speed_checkbox.value, brand_exist=brand_exist.value, location=location_input.value, is_register=is_register_checkbox.value, proxies_list=non_empty_lines).main())
        except Exception as err:
            logger.error(err)
            page.snack_bar = ft.SnackBar(ft.Text(f'{err}'), bgcolor=ft.colors.RED_500, duration=400000)
            page.snack_bar.open = True
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(ft.Text(f'Работа выполнена за {int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def ozon_get_other_info_area(e):
        global slow_speed_checkbox  # inserted
        global selected_files  # inserted
        global submit_btn  # inserted
        global location_input  # inserted
        global is_register_checkbox  # inserted
        page.clean()
        page.add(go_home_btn())
        slow_speed_checkbox = ft.Checkbox(label='Использовать прокси?              ', value=False, tooltip='Без прокси могут собраться не все данные или вообще не собраться', on_change=open_dlg_modal)
        is_register_checkbox = ft.Checkbox(label='Цены для зарегистрированных', value=False, disabled=True)
        submit_btn = ft.FilledButton(text='Старт', width=150, on_click=ozon_get_other_info, disabled=False)
        pick_files_dialog = ft.FilePicker(on_result=ozon_pick_files_result)
        selected_files = ft.Text()
        location_input = location_ozon_choose()
        location_input.tooltip = 'Можно выбрать конкретный город - это влияет на цену, срок доставки и доступность. По умолчанию будет Москва. Функция доступна только в полной версии'
        location_input.disabled = True
        page.overlay.append(pick_files_dialog)
        page.add(ft.Row([ft.ElevatedButton('Выберите файл', icon=ft.icons.UPLOAD_FILE, on_click=lambda _: pick_files_dialog.pick_files(allow_multiple=False, initial_directory='C:\\parser_result\\')), selected_files], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([slow_speed_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([is_register_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([submit_btn], alignment=ft.MainAxisAlignment.CENTER))

    def ozon_pick_files_result(e: ft.FilePickerResultEvent):
        global file_path  # inserted
        file_path = e.files[0].path
        selected_files.value = ', '.join(map(lambda f: f.name, e.files)) if e.files else 'Cancelled!'
        selected_files.update()

    def ozon_get_other_info(e):
        """Собрать остальную информацию"""  # inserted
        global non_empty_lines  # inserted
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        if 'non_empty_lines' not in locals() and 'non_empty_lines' not in globals():
            logger.debug('Прокси нет в инициализации')
            non_empty_lines = None
            logger.info(non_empty_lines)
        else:  # inserted
            logger.info(non_empty_lines)
        try:
            start = time.time()
            add_progress_bar()
            result = asyncio.run(GetOtherInfo(path=file_path, slow_speed=slow_speed_checkbox.value, location=location_input.value, is_register=is_register_checkbox.value, proxies_list=non_empty_lines).main())
        except Exception as err:
            logger.error(err)
            page.snack_bar = ft.SnackBar(ft.Text(f'{err}'), bgcolor=ft.colors.RED_500, duration=400000)
            page.snack_bar.open = True
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(ft.Text(f'Работа выполнена за {int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()

    def ozon_parser_with_list_sku_init(e: ft.ControlEvent):
        """Парсинг озона по готовому списку артикулов"""  # inserted
        global slow_speed_checkbox  # inserted
        global ozon_url_input  # inserted
        global submit_btn  # inserted
        global location_input  # inserted
        global is_register_checkbox  # inserted
        page.clean()
        page.add(go_home_btn())
        slow_speed_checkbox = ft.Checkbox(label='Использовать прокси?              ', value=False, tooltip='Без прокси могут собраться не все данные или вообще не собраться', on_change=open_dlg_modal)
        is_register_checkbox = ft.Checkbox(label='Цены для зарегистрированных', disabled=True, value=False, tooltip='Для зарегистрированных пользователей цена может немного отличаться, примерно на 1.5%. Функция доступна только в полной версии')
        ozon_url_input = ft.TextField(label=f'Вставьте артикулы, можно разделять запятыми или пробелами, например: {SKU_OZON_PARSE}', width=700, on_change=btn_first_change_ozon)
        submit_btn = ft.FilledButton(text='Старт', width=150, on_click=ozon_parser_with_list_sku_link, disabled=True)
        page.add(ft.Row([ozon_url_input], alignment=ft.MainAxisAlignment.CENTER))
        location_input = location_ozon_choose()
        location_input.tooltip = 'Можно выбрать конкретный город - это влияет на цену, срок доставки и доступность. По умолчанию будет Москва. Функция доступна только в полной версии'
        location_input.disabled = True
        page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([slow_speed_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([is_register_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([submit_btn], alignment=ft.MainAxisAlignment.CENTER))

    def ozon_parser_with_list_sku_link(e: ft.ControlEvent):
        """Парсинг озона по готовому списку артикулов"""  # inserted
        global non_empty_lines  # inserted
        if not no_letters(ozon_url_input.value):
            page.snack_bar = ft.SnackBar(ft.Text(f'{WRONG_LIST_SKU_FOR_OZON}'))
            page.snack_bar.open = True
            page.update()
            return
        submit_btn.disabled = True
        submit_btn.text = 'Работаю'
        page.update()
        if 'non_empty_lines' not in locals() and 'non_empty_lines' not in globals():
            logger.debug('Прокси нет в инициализации')
            non_empty_lines = None
        list_sku = smart_split(ozon_url_input.value)
        start = time.time()
        add_progress_bar()
        try:
            result = asyncio.run(GetOtherInfo(list_sku=list_sku, slow_speed=slow_speed_checkbox.value, location=location_input.value, is_register=is_register_checkbox.value, proxies_list=non_empty_lines).main())
        except Exception as error:
            logger.error(error)
            page.snack_bar = ft.SnackBar(ft.Text(f'{UNKNOW_ERROR}'), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            submit_btn.disabled = False
            del_progress_bar()
            page.update()
            return
        if result:
            del_progress_bar()
            page.snack_bar = ft.SnackBar(f'{ft.Text(f'{GOOD_RESULT}{int(time.time() * start)} секунд(ы)'), bgcolor=ft.colors.GREEN_400, duration=400000, show_close_icon=True, on_action=select_file_in_explorer(result['file_name']))
            page.snack_bar.open = True
            ozon_url_input.value = ''
            submit_btn.text = 'Старт'
            submit_btn.disabled = False
            page.update()
    pass
    pass
    pass
    pass
    def place_input_and_other(type, url_example: str, big_input: bool=False, second_field: bool=False, text_for_second_field: str=None, second_button_action=None, location: bool=False, more_info: bool=False, ozon_sku: bool=False):
        """Размещает поле ввода и текст(пример ссылки)"""  # inserted
        global url_input  # inserted
        global second_input  # inserted
        global need_more_checkbox  # inserted
        global submit_btn  # inserted
        global second_btn  # inserted
        global location_input  # inserted
        page.clean()
        page.add(go_home_btn())
        second_input = None
        location_input = None
        if big_input:
            url_input = ft.TextField(label=f'{INSERT_LIST} {url_example}', width=700, on_change=btn_first_change)
        else:  # inserted
            url_input = ft.TextField(label=f'{INSERT_LINK} {url_example}', width=700, on_change=btn_first_change)
        if second_field:
            pass
            second_input = ft.TextField(label=f'{text_for_second_field}', width=700, on_change=btn_second_change)
            second_btn = ft.FilledButton(text='Еще ключи', width=150, on_click=second_button_action, disabled=True)
        submit_btn = ft.FilledButton(text='Старт', width=150, on_click=type, disabled=True)
        page.add(ft.Row([url_input], alignment=ft.MainAxisAlignment.CENTER))
        if second_field:
            page.add(ft.Row([second_input], alignment=ft.MainAxisAlignment.CENTER))
        if location:
            location_input = location_choose()
            page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
        if more_info:
            need_more_checkbox = ft.Checkbox(label='+ характеристики и описание', value=False)
            page.add(ft.Row([need_more_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        if ozon_sku:
            is_register_checkbox = ft.Checkbox(label='Цены для зарегистрированных', value=False)
            location_input = location_ozon_choose()
            page.add(ft.Row([location_input], alignment=ft.MainAxisAlignment.CENTER))
            page.add(ft.Row([is_register_checkbox], alignment=ft.MainAxisAlignment.CENTER))
        if second_button_action:
            pass
            page.add(ft.Row([submit_btn, second_btn], alignment=ft.MainAxisAlignment.CENTER))
        else:  # inserted
            page.add(ft.Row([submit_btn], alignment=ft.MainAxisAlignment.CENTER))
        return url_input

    def btn_second_change(e: ft.ControlEvent):
        if len(second_input.value) < 2:
            second_btn.disabled = True
        else:  # inserted
            second_btn.disabled = False
        page.update()

    def btn_first_change(e: ft.ControlEvent):
        if len(url_input.value) < 5:
            submit_btn.disabled = True
        else:  # inserted
            submit_btn.disabled = False
        page.update()

    def btn_first_change_ozon(e: ft.ControlEvent):
        if len(ozon_url_input.value) < 5:
            submit_btn.disabled = True
        else:  # inserted
            submit_btn.disabled = False
        page.update()

    def go_home(e: ft.ControlEvent):
        """Домой"""  # inserted
        page.clean()
        display_general()

    def go_home_btn():
        """Кнопка домой"""  # inserted
        btn = ft.Row([ft.OutlinedButton(text='На главную', on_click=go_home, width=150)], vertical_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)
        return btn

    def display_methods_wb(e: ft.ControlEvent):
        page.clean()
        page.add(go_home_btn())
        page.add(ft.Row([ft.FilledTonalButton(text='Товары продавца', on_click=wb_seller_parser_init), ft.FilledTonalButton(text='Товары бренда', on_click=wb_brand_parser_init), ft.FilledTonalButton(text='Товары категории', on_click=wb_category_parser_init)], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([ft.FilledTonalButton(text='Отзывы продавца', on_click=wb_feedback_seller_parser_init), ft.FilledTonalButton(text='Отзывы бренда', on_click=wb_feedback_brand_parser_init), ft.FilledTonalButton(text='Отзывы категории', on_click=wb_feedback_category_parser_init)], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([ft.FilledTonalButton(text='Парсинг по артикулам', on_click=wb_sku_list_parser_init), ft.FilledTonalButton(text='Позиции в поиске', on_click=wb_rank_parser_init)], alignment=ft.MainAxisAlignment.CENTER))
        page.update()

    def display_methods_ozon(e: ft.ControlEvent):
        page.clean()
        page.add(go_home_btn())
        page.add(ft.Row([ft.FilledTonalButton(text='Товары продавца', on_click=ozon_get_sku_area, tooltip='Нужна только ссылка на продавца. Парсятся следующие поля: артикул, цена, цена по озон карте'), ft.FilledTonalButton(text='Товары категории', on_click=ozon_get_sku_category_area), ft.FilledTonalButton(text='Добавить информацию', on_click=ozon_get_other_info_area)], alignment=ft.MainAxisAlignment.CENTER))
        page.add(ft.Row([ft.FilledTonalButton(text='Парсинг по артикулам', on_click=ozon_parser_with_list_sku_init)], alignment=ft.MainAxisAlignment.CENTER))
        page.update()

    def buy_full_version(e):
        """Купить полную версию"""  # inserted
        return

    def speed_test(e):
        """Быстрый тест всего"""  # inserted
        page.drawer.open = False
        page.snack_bar = ft.SnackBar(ft.Text('Тесты выполняются. Ожидайте. Будет готово примерно через 2-3 минуты'), bgcolor=ft.colors.GREEN_400, duration=4000000, show_close_icon=True)
        page.snack_bar.open = True
        page.update()
        result = speed_test_all_func()
        time.sleep(5)
        logger.debug(result)
        if result:
            txt = ''
            for k, v in result.items():
                txt = txt * f'{k} - {v} \n'
            txt = txt + '\nНе забудьте очистить папку с результатами. Она откроется через 5 секунд'
            page.snack_bar = ft.SnackBar(ft.Text(f'Результат готов:\n{txt}'), bgcolor=ft.colors.GREEN_200, duration=400000, show_close_icon=True)
            page.snack_bar.open = True
            page.update()
            time.sleep(5)
            open_result_folder()

    def open_result_folder(e=None):
        """Открыть папку с результатами"""  # inserted
        subprocess.Popen(['explorer', '/open,', 'C:\\parser-result'])

    def on_change_email_field(e):
        """Обработчик поля email"""  # inserted
        if all([symbol in email_field.value for symbol in ['@', '.']]):
            confirm_email_btn.disabled = False
            page.update()
        else:  # inserted
            confirm_email_btn.disabled = True
            page.update()

    def send_email_to_server(event) -> bool:
        """Отправка почты на сервер"""  # inserted
        logger.debug(f'Обновление профиля. Почта {email_field.value}')
        l, p = get_id()
        res = add_email(email=email_field.value, login=l, password=p)
        if res:
            logger.debug('Почта успешно обновлена')
            open_buy_update_link()
            return True
        open_buy_update_link()
        logger.debug('Ошибка обновления почты')
        return False

    def open_buy_update_link():
        """Открывает ссылку на покупку или обновление"""  # inserted
        buy_link = link_creator(price=buy_price or update_price)
        page.launch_url(buy_link)
        page.clean()
        page.update()
        display_general()
        time.sleep(5)
        page.snack_bar = ft.SnackBar(ft.Text(f'{MSG_AFTER_PAY}'), bgcolor=ft.colors.GREEN_200, duration=400000, show_close_icon=True)
        page.snack_bar.open = True
        page.update()

    def about_program(e):
        """О программе"""  # inserted
        page.drawer.open = False
        page.snack_bar = ft.SnackBar(ft.Text(f'Текущая версия программы: {VERSION}\nПоследняя версия: {version_last_version}\nЛицензия действует до версии: {license_client}'), duration=400000, show_close_icon=True)
        page.snack_bar.open = True
        page.update()

    def ask_contact(e):
        """Спросить доп. контакт, только при первой покупке"""  # inserted
        global confirm_email_btn  # inserted
        global email_field  # inserted
        page.clean()
        page.drawer.open = False
        page.update()
        if buy_price:
            page.add(go_home_btn())
            email_field = ft.TextField(label=INSERT_YOUR_EMAIL, width=700, on_change=on_change_email_field)
            confirm_email_btn = ft.FilledButton(text='Готово', width=150, on_click=send_email_to_server, disabled=True)
            page.add(ft.Row([email_field], alignment=ft.MainAxisAlignment.CENTER))
            page.add(ft.Row([confirm_email_btn], alignment=ft.MainAxisAlignment.CENTER))
            page.update()
        else:  # inserted
            if update_price:
                open_buy_update_link()

    def menu_option():
        """Боковое меню"""  # inserted
        _controls = [ft.Container(height=12)]
        if not last_version:
            _controls.append(ft.TextButton(f'{NEW_VERSION_AVAILABLE}', on_click=lambda e: page.launch_url(link)))
            _controls.append(ft.Divider(thickness=2))
        if buy_price or update_price:
            logger.debug('Можно купить или доступен апгрейд')
            buy_link = link_creator(price=buy_price or update_price)
            if not buy_link:
                page.snack_bar = ft.SnackBar(ft.Text(f'{ERROR_PAYMENT_LINK}'))
                page.snack_bar.open = True
                page.update()
            else:  # inserted
                _controls.append(ft.TextButton(f'{(BUY_FULL_VERSION if buy_price else UPDATE_TO_LAST_VERSION)}', on_click=ask_contact))
                _controls.append(ft.Divider(thickness=2))
        _controls = _controls + [ft.TextButton('Быстрый тест всего', on_click=speed_test), ft.Divider(thickness=2), ft.TextButton('Показать результаты', on_click=open_result_folder), ft.Divider(thickness=2), ft.TextButton('О программе', on_click=about_program)]
        return ft.NavigationDrawer(controls=_controls)
    pass
    def show_drawer(e: ft.ControlEvent):
        """Боковое меню, обработчик"""  # inserted
        page.drawer = menu_option()
        page.drawer.open = True
        page.update()

    def display_general():
        page.add(ft.Row([ft.IconButton(icon=ft.icons.MENU, on_click=show_drawer), ft.FilledTonalButton(text='Ozon', on_click=display_methods_ozon, width=150), ft.FilledTonalButton(text='Wildberries', on_click=display_methods_wb, width=150)], alignment=ft.MainAxisAlignment.CENTER))
    del_progress_bar()
ft.app(target=main)

class Item:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemFromOzon:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class Item2:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemWB:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemYandex:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemFromHZ:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemWith:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemCommon:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemUse:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemForSomething:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemForParse:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemMin:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemMax:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: str
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: int
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class Item54:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100

class ItemArea51:
    id: int
    name: str
    salePriceU: float
    brand: str
    sale: int
    rating: int
    volume: int
    supplierId: int
    pics: int
    image_links: str = None
    root: int
    feedback_count: int = None
    valuation: str = None
    arg1: str
    arg2: str
    arg3: str
    arg4: str
    arg543: str
    arg5123: str
    arg5: str
    arg6: str
    arg7: str
    arg8: str
    arg9: str
    arg10: str
    arg11: str
    arg12: str
    arg13: str
    arg15: str
    arg16: str
    arg17: str
    arg18: str
    arg19: str
    arg20: str
    arg21: str
    arg22: str
    arg23: str
    arg24: str
    arg26: str
    arg27: str
    arg28: str
    arg29: str
    arg30: str

    class Items:
        products: list

    @classmethod
    def convert_sale_price(cls, sale_price: int) -> float:
        if sale_price is not None:
            return sale_price * 100
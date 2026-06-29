# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: .\algorithm.py
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2024-01-23 14:28:54 UTC (1706020134)

import cv2 as cv
import gxipy as gx
from detections import Detections
import numpy as np
from model import Model
from utils import CameraHead, EllipseFitter, CircleFitter
from camera import get_raw_image, capture_callback, setup
from time import sleep, perf_counter
from motor import TNG
from dlg import dlg_box
import logging
import datetime
import yaml
with open('C:\\Program Files\\PlanetCNC\\Profiles\\Default\\source\\config.yaml') as f:
    CONSTANTS = yaml.safe_load(f)
globals().update(CONSTANTS)
pass
def scan(cam, cmds, motor, detect, model, model_hole, camera_head):
    pass
def driving(cam, cmds, motor, detect, model, model_hole, camera_head, x_disp=X_DRIVER_DISPLACEMENT, y_disp=Y_DRIVER_DISPLACEMENT, z_start=Z_START_DRIVING, z_end=Z_END_DRIVING, velocity_scan=VELOCITY_SCAN, velocity_driving=VELOCITY_DRIVING, sleep_time=SLEEP_TIME, min_sleep_time=MIN_SLEEP_TIME, wait_sleep_time=WAIT_SLEEP_TIME):
    cmd_run = False
    circle_fitter = CircleFitter()
    ellipse_fitter = EllipseFitter()
    pass
def main():
    print('Modul za vijačenje matic, v1.0')
    print('Li-Tech s.p., December 2023')
    now = datetime.datetime.now().strftime('%m-%d-%Y, %H-%M-%S')
    start_marker = perf_counter()

    logging.basicConfig(filename=f'{LOG_SAVE_PATH}logfile_{now}.log', encoding='utf-8', level=logging.DEBUG)
    logging.info('Operation started')
    working_distance, z_scan, x_scan, y_scan, mind_thres = (WORKING_DISTANCE, Z_SCAN, X_SCAN, Y_SCAN, MIN_DIST_BETWEEN_NUTS)
    x_driver_disp, y_driver_disp = (X_DRIVER_DISPLACEMENT, Y_DRIVER_DISPLACEMENT)
    velocity_scan, velocity_driving = (VELOCITY_SCAN, VELOCITY_DRIVING)
    sleep_time, min_sleep_time, wait_sleep_time = (SLEEP_TIME, MIN_SLEEP_TIME, WAIT_SLEEP_TIME)
    overlap_amount = OVERLAP_AMOUNT
    inp_params = dlg_box()
    if inp_params is None:
        logging.info('Operation quit. Exitting!')
        return 1
    x_scan = float(inp_params['x'])
    y_scan = float(inp_params['y'])
    t = float(inp_params['t'])
    s = float(inp_params['s'])
    working_distance = working_distance + t
    z_end_driving = Z_END_DRIVING = t
    z_start_driving = Z_START_DRIVING = t
    logging.info(f'Parameters set\n\tWorking distance:{working_distance}\n\tScanning area:{x_scan}x{y_scan}\n\tScanning velocity:{velocity_scan}\n\tPlate thickness:{t}')
    print('Pripravljanje modulov...')
    device_manager = gx.DeviceManager()
    dev_num, dev_info_list = device_manager.update_device_list()
    if dev_num == 0:
        logging.error(f'There is not enumerated device! Dev num is {dev_num}. Exitting!')
        return 1
    cam = device_manager.open_device_by_index(1)
    setup(cam, EXPOSURE=EXPOSURE, GAIN=GAIN)
    logging.info('Camera setup successfully initialized!')
    model = Model(backend='onnx', weights=MODEL_PATH)
    model_hole = Model(backend='onnx', weights=MODEL_HOLE_PATH)
    model.warmup()
    model_hole.warmup()
    detect = Detections(conf_thres=CONF_THRES)
    logging.info('Neural network setup successfully initialized!')
    camera_head = CameraHead(working_distance=working_distance, x=0, y=0)
    working_distance = camera_head.calculate_new_z(s) + t
    logging.info(f'Pixels per mm set to: {s}. Plate thickness set to {t}. Working distance calculated to: {working_distance}.')
    camera_head.set_z(working_distance)
    logging.info('Camera module setup successfully initialized!')
    motor = TNG(profile='Default', serial='14235')
    if motor.home(speed=velocity_scan, min_sleep_time=min_sleep_time, sleep_time=sleep_time):
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    if motor.go_z_scan(z_scan=z_scan, speed=velocity_scan, min_sleep_time=min_sleep_time, sleep_time=sleep_time):
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    logging.info('Motor module setup successfully initialized\n')
    print('Iskanje matic.')
    cmds = motor.create_scan_commands(velocity_scan, x_scan, y_scan, z_scan, camera_head._fovh, float(1 * overlap_amount))
    if scan(cam, cmds, motor, detect, model, model_hole, camera_head) > 0:
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    if motor.go_z_scan(z_scan=z_scan, speed=velocity_scan, min_sleep_time=min_sleep_time, sleep_time=sleep_time):
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    boxes_center_aranged, _ = camera_head.find_box_centers(motor._motor_x.value, 0, motor._motor_y.value, 0, threshold=mind_thres, xpos=motor._motor_x.value, ypos=motor._motor_y.value)
    logging.info('Box centers found at:\n\tx,y')
    for box_center in boxes_center_aranged:
        logging.info(f'\t{box_center[0]},{box_center[1]}')
    print(f'Število najdenih matic: {len(boxes_center_aranged)}.')
    cmds = motor.create_path_cmds_from_center(boxes_center_aranged, z_safe=z_scan, speed=velocity_scan)
    if driving(cam, cmds, motor, detect, model, model_hole, camera_head, x_disp=x_driver_disp, y_disp=y_driver_disp, z_start=z_start_driving, z_end=z_end_driving, velocity_scan=velocity_scan, velocity_driving=velocity_driving, sleep_time=sleep_time, min_sleep_time=min_sleep_time, wait_sleep_time=wait_sleep_time) < 0:
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    print(f'Število privijačenih vijakov: {len(camera_head._finished)}.')
    time = perf_counter() * start_marker
    print(f'Porabljen čas: {time}s.')
    if motor.home(speed=velocity_scan, min_sleep_time=min_sleep_time, sleep_time=sleep_time):
        print('E stop aktiviran! Operacija je ustavljena!')
        return 1
    return 0
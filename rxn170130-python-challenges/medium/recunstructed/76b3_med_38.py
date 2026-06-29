# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: modules/redis_ops/redis_ops.py
# Bytecode version: 3.8.0rc1+ (3413)
# Source timestamp: 2024-04-14 08:12:05 UTC (1713082325)

import asyncio
import json
import subprocess
from typing import Dict, List, Optional, Tuple, Union
import aiofiles
import shutil
import os
from helpers.logger import get_logger
import aiohttp
import sys
from configs.worker_config import Workerconfig
from db_conn.redis_conn import redis_db_conn
from helpers.logger import prepare_exception_log, prepare_log
from helpers.utils import DatabaseInsertionError, load_json_from_file, retry_function, slack_alert
from modules.monitor.monitor_vc import terminate_all_running_containers
from modules.update_db.update_postgres import insert_into_db
from env_constants import AUTH_API_KEY_CONSTANT, AUTH_API_SECRET_CONSTANT
from configs.env_config import ENVConfig
logger = get_logger()

def docker_login(username: str, password: str, registry: str) -> Tuple[bool, str]:
    """\n    Log in to a Docker registry.\n\n    Args:\n    username (str): Docker registry username.\n    password (str): Docker registry password.\n    registry (str): Docker registry URL.\n\n    Returns:\n    Tuple[bool, str]: A tuple containing a boolean indicating success or failure,\n                      and a string message with the status or error information.\n    """  # inserted
    try:
        subprocess.run(['docker', 'login', '-u', username, '-p', password, registry], check=True, capture_output=True)
        logger.info('DOCKER Login successful')
        return True
    except subprocess.CalledProcessError as e:
        error_message = e.stderr.decode().strip() if e.stderr else 'Unknown error'
        logger.error(f'An error occurred during Docker login: {error_message}')
        return False

def has_cpu_changed(old_cpu: Dict[str, str], new_cpu: Dict[str, str]) -> bool:
    """\n    Check if CPU details have changed between old and new data.\n\n    Args:\n        old_cpu (Dict[str, str]): Old CPU data.\n        new_cpu (Dict[str, str]): New CPU data.\n\n    Returns:\n        bool: True if CPU data has changed, False otherwise.\n    """  # inserted
    logger.debug(f"Old CPUs: {old_cpu.get('CPUs')}, New CPUs: {new_cpu.get('CPUs')}")
    logger.debug(f"Old Model name: {old_cpu.get('Modelname')}, New Model name: {new_cpu.get('Modelname')}")
    return str(old_cpu.get('CPUs'))!= str(new_cpu.get('CPUs')) or str(old_cpu.get('Modelname'))!= str(new_cpu.get('Modelname'))

def has_gpu_changed(old_gpus: List[Dict[str, str]], new_gpus: List[Dict[str, str]]) -> bool:
    """\n    Check if GPU details have changed between old and new data.\n\n    Args:\n        old_gpus (List[Dict[str, str]]): List of old GPU data.\n        new_gpus (List[Dict[str, str]]): List of new GPU data.\n\n    Returns:\n        bool: True if GPU data has changed, False otherwise.\n    """  # inserted
    if len(old_gpus)!= len(new_gpus):
        return True
    for old_gpu, new_gpu in zip(old_gpus, new_gpus):
        logger.debug(f"Old GPU Name: {old_gpu.get('name')}, New GPU Name: {new_gpu.get('name')}")
        logger.debug(f"Old GPU Memory: {old_gpu.get('memory_total')}, New GPU Memory: {new_gpu.get('memory_total')}")
        if old_gpu.get('name')!= new_gpu.get('name') or old_gpu.get('memory_total')!= new_gpu.get('memory_total'):
            return True
    else:  # inserted
        return False

def has_memory_changed(old_memory: Dict[str, str], new_memory: Dict[str, str]) -> bool:
    """\n    Check if Memory details have changed between old and new data.\n\n    Args:\n        old_memory (Dict[str, str]): Old Memory data.\n        new_memory (Dict[str, str]): New Memory data.\n\n    Returns:\n        bool: True if Memory data has changed, False otherwise.\n    """  # inserted
    logger.debug(f"Old Memory: {old_memory.get('MemTotal')}, New Memory: {new_memory.get('MemTotal')}")
    return str(old_memory.get('MemTotal'))!= str(new_memory.get('MemTotal'))

def has_storage_changed(old_storage: Dict[str, str], new_storage: Dict[str, str]) -> bool:
    """\n    Check if Storage details have changed between old and new data.\n\n    Args:\n        old_storage (Dict[str, str]): Old Storage data.\n        new_storage (Dict[str, str]): New Storage data.\n\n    Returns:\n        bool: True if Storage data has changed, False otherwise.\n    """  # inserted
    logger.debug(f'Old Storage: {old_storage}, New Storage: {new_storage}')
    if len(new_storage) < len(old_storage):
        return True
    for key in old_storage.keys():
        if key not in new_storage:
            return True
    else:  # inserted
        return False

def have_monitored_keys_changed(old_data: Dict, new_data: Dict) -> bool:
    cpu_changed = has_cpu_changed(old_data.get('cpu', {}), new_data.get('cpu', {}))
    logger.debug(f'CPU changed: {cpu_changed}')
    if cpu_changed:
        logger.critical(f"CPU changed: {old_data.get('cpu', {})} NEW: {new_data.get('cpu', {})}")
    gpu_changed = has_gpu_changed(old_data.get('gpu', []), new_data.get('gpu', []))
    logger.debug(f'GPU changed: {gpu_changed}')
    if gpu_changed:
        logger.critical(f"GPU changed: {old_data.get('gpu', {})} NEW: {new_data.get('gpu', {})}")
    memory_changed = has_memory_changed(old_data.get('memory', {}), new_data.get('memory', {}))
    logger.debug(f'Memory changed: {memory_changed}')
    if memory_changed:
        logger.critical(f"Memory changed: {old_data.get('memory', {})} NEW: {new_data.get('memory', {})}")
    return has_cpu_changed(old_data.get('cpu', {}), new_data.get('cpu', {})) or has_gpu_changed(old_data.get('gpu', []), new_data.get('gpu', [])) or has_memory_changed(old_data.get('memory', {}), new_data.get('memory', {}))

async def get_existing_data_from_redis(resource_id: str) -> Union[Dict, None]:
    """\n    Retrieves the existing data for a specific device from Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n\n    Returns:\n    - Dict: The existing data for the device, or None if not found or an error occurred.\n    """  # inserted
    try:
        existing_data_str = await redis_db_conn.get_by_key(resource_id)
        if not existing_data_str:
            logger.warning(prepare_log(f'Resource {resource_id} not found in Redis.'))
            return
        return json.loads(existing_data_str)
    except Exception as e:
        logger.error(prepare_exception_log(f'Failed to retrieve data from Redis for device {resource_id}: {e}'))
        return None

async def get_service_registry() -> Optional[Dict]:
    """\n    Continuously check if the service_registry.json file exists and read its contents.\n    If the file does not exist, log a critical message and wait for 5 seconds before checking again.\n\n    Returns:\n    - Optional[Dict]: The content of the service_registry.json file as a dictionary,\n      or None if an error occurs.\n    """  # inserted
    file_path = Workerconfig.SERVICE_REGISTRY
    while True:  # inserted
        try:
            if not os.path.exists(file_path):
                logger.critical(f'service_registry.json not found at {file_path}. Waiting for the file...')
                await asyncio.sleep(5)
            else:  # inserted
                async with aiofiles.open(file_path, 'r') as file:
                    content = await file.read()
                return json.loads(content)
        except Exception as e:
            logger.error(f'Failed to read {file_path}: {e}')
            return None

async def continuously_update_env_variable():
    """\n    Continuously fetch the environment variable value from a given URL every 60 seconds\n    and save it to service_registry.json.\n\n    Args:\n    - url (str): The URL to fetch the environment variable value from.\n    """  # inserted
    url = ENVConfig.SRK_KEY_URL
    while True:  # inserted
        try:
            logger.info('updating service_registry.json!')
            data = await get_env_variable(url)
            tmp_path = Workerconfig.SERVICE_REGISTRY + '.tmp'
            async with aiofiles.open(tmp_path, 'w') as f:
                await f.write(json.dumps(data, indent=4))
            shutil.copy(tmp_path, Workerconfig.SERVICE_REGISTRY)
        except Exception as e:
            logger.error(f'Failed to update service_registry.json: {e}')
        await asyncio.sleep(120)

async def get_env_variable(url: str, retries=3, delay=5) -> Optional[str]:
    """\n    Asynchronously fetch the value of an environment variable from a given URL.\n\n    Args:\n    - url (str): The URL to fetch the environment variable value from.\n\n    Returns:\n    - Optional[str]: The retrieved environment variable value or None if an error occurs.\n    """  # inserted
    last_exception = None
    for attempt in range(retries):
        try:
            payload = {}
            headers = {}
            auth = aiohttp.BasicAuth(login=AUTH_API_KEY_CONSTANT, password=AUTH_API_SECRET_CONSTANT)
            async with aiohttp.ClientSession(auth=auth) as session:
                async with session.get(url, headers=headers, data=payload, ssl=True) as response:
                    response.raise_for_status()
                    response_json = await response.json()
                    logger.debug(f'Received response from {url}: {response_json}')
                    return response_json
        except Exception as e:
            last_exception = e
            from helpers.utils import slack_alert
            slack_alert(f'Call to {url} failed. Error occurred while fetching auth_secret from {url}: {e}')
            logger.error(f'Error occurred while fetching auth_secret from {url}: {e}')
            if attempt < retries - 1:
                await asyncio.sleep(delay)
    else:  # inserted
        if last_exception:
            logger.error('API call failed after retries. Stopping the container.')
            sys.exit(1)

async def get_device_status_from_redis(device_id: str) -> Optional[str]:
    """\n    Retrieve the status of the device from Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n\n    Returns:\n    - str: The status of the device or None if not found or an error occurred.\n    """  # inserted
    try:
        device_data = await redis_db_conn.get_by_key(device_id)
        if not device_data:
            logger.warning(f'Device {device_id} not found in Redis.')
            return
        parsed_data = json.loads(device_data)
        status = None
        if parsed_data:
            status = parsed_data.get('status', None)
        if status:
            logger.info(f'GOT DEVICE STATUS FROM REDIS: {status}')
            return status
        logger.warning(f'Status not found in device data for {device_id}.')
        return
    except json.JSONDecodeError:
        logger.error(f'Data in Redis for device {device_id} is not valid JSON.')
        return
    except Exception as e:
        logger.error(f'Failed to retrieve device status from Redis for device {device_id}: {e}')
        return None

async def set_device_status_in_redis(device_id: str, status: str, reset_stop_flag: bool=False, ttl=Workerconfig.TTL) -> bool:
    """\n    Set the status of the device in Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - status (str): The status to set.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        device_data_str = await redis_db_conn.get_by_key(device_id)
        if not device_data_str:
            logger.warning(f'Device {device_id} not found in Redis.')
            pass
            return False
        device_data = json.loads(device_data_str)
        device_data['status'] = status
        if reset_stop_flag == True:
            device_data['stop_service'] = False
            logger.critical('RESETTING STOP FLAG TO FALSE')
        return await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(device_data), ttl)
    except Exception as e:
        logger.error(f'Failed to set device status in Redis for device {device_id}: {e}')
        return False

async def set_new_key_in_doc_redis(device_id: str, key_name: str, key_value: str, ttl=True) -> bool:
    """\n    Set a new key and its value for a device in Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - key_name (str): The name of the key to set/update.\n    - key_value (str): The value to set for the key.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        device_data_str = await redis_db_conn.get_by_key(device_id)
        if not device_data_str:
            logger.warning(f'Device {device_id} not found in Redis.')
            pass
            return False
        device_data = json.loads(device_data_str)
        device_data[key_name] = key_value
        if not ttl:
            return await redis_db_conn.set_by_key(device_id, json.dumps(device_data))
        return await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(device_data), Workerconfig.TTL)
    except Exception as e:
        logger.error(f'Failed to set device key in Redis for device {device_id}: {e}')
        return False

async def update_key_in_doc_redis(device_id: str, key_name: str, key_value: str, ttl=True) -> bool:
    """\n    Set a new key and its value for a device in Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - key_name (str): The name of the key to set/update.\n    - key_value (str): The value to set for the key.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        device_data_str = await redis_db_conn.get_by_key(device_id)
        if not device_data_str:
            logger.warning(f'Device {device_id} not found in Redis.')
            pass
            return False
        device_data = json.loads(device_data_str)
        device_data[key_name] = key_value
        if not ttl:
            return await redis_db_conn.set_by_key(device_id, json.dumps(device_data))
        return await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(device_data), Workerconfig.TTL)
    except Exception as e:
        logger.error(f'Failed to set device key in Redis for device {device_id}: {e}')
        return False

async def remove_device_ips_resource(device_id: str, service_ip: str) -> bool:
    """\n    Set a new key and its value for a device in Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - key_name (str): The name of the key to set/update.\n    - key_value (str): The value to set for the key.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        device_data_str = await redis_db_conn.get_by_key(device_id)
        if not device_data_str:
            logger.warning(f'Device {device_id} not found in Redis.')
            pass
            return False
        device_data = json.loads(device_data_str)
        if 'device_ips' in device_data:
            device_ips = list(set(device_data['device_ips']))
            device_ips.remove(service_ip)
            device_data['device_ips'] = device_ips
        else:  # inserted
            logger.warning(f'DEVICES IPS KEY WAS NOT FOUND on resource {device_id} - setting to empty list')
            device_data['device_ips'] = []
        return redis_db_conn.set_by_key(device_id, json.dumps(device_data))
    except Exception as e:
        logger.error(f'Failed to set device key in Redis for device {device_id}: {e}')
        return False

async def remove_tunnel_urls_resource(device_id: str, service_ip: str) -> bool:
    """\n    Set a new key and its value for a device in Redis.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - key_name (str): The name of the key to set/update.\n    - key_value (str): The value to set for the key.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        device_data_str = await redis_db_conn.get_by_key(device_id)
        if not device_data_str:
            logger.warning(f'Device {device_id} not found in Redis.')
            pass
            return False
        device_data = json.loads(device_data_str)
        if 'tunnel_urls' in device_data:
            device_ips = list(set(device_data['tunnel_urls']))
            device_ips.remove(service_ip)
            device_data['tunnel_urls'] = device_ips
        else:  # inserted
            logger.warning(f'tunnel_urls KEY WAS NOT FOUND on resource {device_id} - setting to empty list')
            device_data['tunnel_urls'] = []
        return await redis_db_conn.set_by_key(device_id, json.dumps(device_data))
    except Exception as e:
        logger.error(f'Failed to set device key in Redis for device {device_id}: {e}')
        return False

async def update_or_reset_data(device_id: str, existing_data: Dict, scraped_hardware_json_path: str=Workerconfig.SCRAPE_METRICS_PATH) -> bool:
    """\n    Updates or resets the TTL of a device based on comparison with scraped hardware info.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n    - existing_data (Dict): The existing data for the device.\n    - scraped_hardware_json_path (str): Path to the scraped hardware information JSON file.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        logger.debug(f'scraped_hardware_json_path {scraped_hardware_json_path}')
        scraped_hardware_json = await load_json_from_file(scraped_hardware_json_path)
        if scraped_hardware_json is None:
            pass
            return False
        existing_data['hardware_info']['hardware'] = scraped_hardware_json['hardware']
        if not have_monitored_keys_changed(existing_data['hardware_info']['hardware'], scraped_hardware_json['hardware']):
            existing_data['hardware_info'] = scraped_hardware_json
            return await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(existing_data), Workerconfig.TTL)
        logger.critical('HARDWARE HAS CHANGED FOR DEVICE - RESETTING AND UPDATING REDIS')
        existing_data['hardware_info'] = scraped_hardware_json
        existing_data['resource_id'] = None
        existing_data['resource_type'] = None
        existing_data['status'] = 'idle'
        data = {'device_name': Workerconfig.DEVICE_NAME, 'device_id': Workerconfig.DEVICE_ID, 'user_id': Workerconfig.USER_ID, 'operating_system': Workerconfig.OPERATING_SYSTEM, 'hardware_details': scraped_hardware_json, 'location_details': {'location': scraped_hardware_json['location'], 'geo_coordinates': scraped_hardware_json['geo_coordinates']}, 'heartbeat_id': scraped_hardware_json['heartbeat_data']['heartbeat_id'], 'ping_heartbeat_token': scraped_hardware_json['heartbeat_data']['ping_heartbeat_token'], 'hardware_quantity': max(len(scraped_hardware_json['hardware']['gpu']), 1) if 'gpu' in scraped_hardware_json['hardware'] and scraped_hardware_json['hardware']['gpu'] else 1, 'device_type': Workerconfig.DEVICE_TYPE, 'status': 'up', 'connected': True}
        if not await retry_function(lambda: insert_into_db(data), 3, 10.0):
            logger.error('Failed to insert data into the postgres database.')
            raise DatabaseInsertionError('Failed to insert data into the database after retries.')
        await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(existing_data), Workerconfig.TTL)
        if not Workerconfig.HEADNODE:
            await terminate_all_running_containers()
        else:  # inserted
            slack_alert(f'HEADNODE DEVICE ID : {Workerconfig.DEVICE_ID} has some issues please check - config changed')
            logger.critical('ISSUES FOUND IN HEADNODE , PLEASE CHECK HARDWARE')
        return True
    except Exception as e:
        logger.error(prepare_exception_log(f'Failed to update or reset TTL for device {device_id}: {e}'))
        return False

async def reset_device_resources_in_redis(device_id: str, set_stop_service: bool=False, head: bool=False) -> None:
    """\n    Resets the resource_type and resource_id for a device in Redis.\n\n    Args:\n        device_id (str): The unique identifier for the device.\n    """  # inserted
    try:
        device_data = await get_existing_data_from_redis(device_id)
        logger.debug(f'DEVICE DATA: {device_data}')
        if not device_data:
            logger.warning(f'Device {device_id} not found in Redis.')
            device_data = {}
        if not head:
            device_data['resource_type'] = None
        device_data['resource_id'] = None
        if set_stop_service:
            device_data['stop_service'] = False
            device_data['VPN_STATUS'] = False
            device_data['tailscale_status'] = False
        await redis_db_conn.set_by_key_with_ttl(device_id, json.dumps(device_data), Workerconfig.TTL)
    except Exception as e:
        logger.error(f'Failed to reset resources in Redis for device {device_id}: {e}')

def remove_docker_image(image_name: str) -> bool:
    """\n    Remove a Docker image from the local machine if it exists using subprocess.\n\n    Parameters:\n    - image_name (str): The name (or ID) of the Docker image to remove.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        result = subprocess.run(['sudo', 'docker', 'rmi', image_name], capture_output=True, text=True)
        if result.returncode == 0:
            logger.info(f'Image {image_name} removed successfully.')
            return True
        logger.warning(f'Failed to remove image {image_name}. Error: {result.stderr}')
        return False
    except Exception as e:
        logger.error(f'An unexpected error occurred while removing the image {image_name}: {e}')
        return False

async def async_pull_docker_image(image_name: str) -> bool:
    """Pulls the specified Docker image on the host machine asynchronously using asyncio subprocess,
    providing real-time output feedback.

    Parameters:
    - image_name (str): The name of the Docker image to pull.

    Returns:
    - bool: True if successful, otherwise False.
    """
    try:
        process = await asyncio.create_subprocess_exec(
            'sudo', 'docker', 'pull', image_name,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )

        async def log_output(stream, log_func):
            while True:
                line = await stream.readline()
                if line:
                    log_func(line.decode().strip())
                if stream.at_eof():
                    break

        await asyncio.gather(
            log_output(process.stdout, logger.info),
            log_output(process.stderr, logger.warning)
        )

        await process.wait()
        if process.returncode == 0:
            logger.info(f'Successfully pulled {image_name}.')
            return True
        logger.warning(f'Failed to pull image {image_name}.')
        return False
    except Exception as e:
        logger.error(f'Error: {e}')
        return False

def pull_docker_image(image_name: str) -> bool:
    """\n    Pulls the specified Docker image on the host machine using subprocess.\n\n    Parameters:\n    - image_name (str): The name of the Docker image to pull.\n\n    Returns:\n    - bool: True if successful, otherwise False.\n    """  # inserted
    try:
        result = subprocess.run(['sudo', 'docker', 'pull', image_name], capture_output=True, text=True)
        if result.returncode == 0:
            logger.info(f'Successfully pulled {image_name} on host machine.')
            return True
        logger.warning(f'Failed to pull image {image_name}. Error: {result.stderr}')
        return False
    except Exception as e:
        logger.error(f'An unexpected error occurred while pulling the image {image_name}: {e}')
        return False

def is_docker_image_present(image_name: str) -> bool:
    """\n    Check if a Docker image exists on the local machine using subprocess.\n\n    Parameters:\n    - image_name (str): The name (or ID) of the Docker image to check.\n\n    Returns:\n    - bool: True if image exists, otherwise False.\n    """  # inserted
    try:
        image_name = image_name.split(':')[0].split('@')[0]
        result = subprocess.run(['sudo', 'docker', 'images', '--no-trunc', '--format', '{{.Repository}}'], capture_output=True, text=True)
        available_images = result.stdout.split('\n')
        if any((image.startswith(image_name) for image in available_images)):
            logger.info(f'Image {image_name} is already present on the host machine.')
            return True
        logger.info(f'Image {image_name} is not present on the host machine.')
        return False
    except Exception as e:
        logger.error(f'An unexpected error occurred while checking for the presence of the image {image_name}: {e}')
        return False

async def is_service_installed(service_name: str) -> bool:
    """\n    Check if a Docker image exists on the local machine using subprocess.\n\n    Parameters:\n    - image_name (str): The name (or ID) of the Docker image to check.\n\n    Returns:\n    - bool: True if image exists, otherwise False.\n    """  # inserted
    try:
        service_config = await get_service_registry()
        return is_docker_image_present(service_config[service_name]['image_digest'])
    except Exception as e:
        logger.error(f'An unexpected error occurred while checking for the presence of the service {service_name}: {e}')
        return False

async def install_service(service_name: str) -> bool:
    """\n    Installs service given service name\n    Parameters:\n    - service_name (str): The identifier for the service.\n\n    Returns:\n    - Bool\n    """  # inserted
    service_config = await get_service_registry()
    image_name = service_config[service_name]['image_digest']
    return await async_pull_docker_image(image_name)

async def uninstall_service(service_name: str) -> bool:
    """\n    Uninstalls service given service name\n    Parameters:\n    - service_name (str): The identifier for the service.\n\n    Returns:\n    - Bool\n    """  # inserted
    service_config = await get_service_registry()
    image_name = service_config[service_name]['image_digest']
    return remove_docker_image(image_name)

async def fetch_data_with_retry(device_id: str=Workerconfig.DEVICE_ID) -> dict:
    for attempt in range(Workerconfig.REDIS_RETRY_COUNT):
        data = await get_existing_data_from_redis(device_id)
        if data:
            return data
        await asyncio.sleep(5)
    else:  # inserted
        logger.error(f'Device {device_id} not found in Redis after {Workerconfig.REDIS_RETRY_COUNT} attempts.')

async def monitor_and_update_services(device_id: str):
    """\n    Monitors for changes in \'install_services\' and \'uninstall_services\' fields.\n    Pulls the Docker image if new service is detected to be installed and\n    removes the Docker image if a service is detected to be uninstalled.\n\n    Parameters:\n    - device_id (str): The unique identifier for the device.\n\n    Returns:\n    - None\n    """  # inserted
    try:
        existing_data = await get_existing_data_from_redis(device_id)
        if existing_data:
            for service in Workerconfig.DEFAULT_SERVICES:
                if not await is_service_installed(service):
                    await set_device_status_in_redis(Workerconfig.DEVICE_ID, 'install')
                    if await install_service(service):
                        logger.info(f'Installed {service} on device')
                        existing_data['services'].append(service)
            install_services_list = existing_data.get('install_services', [])
            uninstall_services_list = existing_data.get('uninstall_services', [])
            for service in install_services_list:
                if not await is_service_installed(service):
                    await set_device_status_in_redis(Workerconfig.DEVICE_ID, 'install')
                    if service in Workerconfig.PRIVATE_SERVICES and (not existing_data.get('private_service_registry_auth', False)):
                        existing_data['private_service_registry_auth'] = docker_login(username=Workerconfig.DOCKER_REGISTRY_PRIVATE_LOGIN, password=Workerconfig.DOCKER_REGISTRY_PRIVATE_PASSWORD, registry=Workerconfig.DOCKER_REGISTRY_PRIVATE)
                        logger.critical(f"PRIVATE SERVICE REGISTRY WAS AUTH : {existing_data['private_service_registry_auth']}")
                    if await install_service(service):
                        existing_data['services'].append(service)
                else:  # inserted
                    logger.info(f'{service} already exists on device')
            for service in uninstall_services_list:
                if service not in Workerconfig.DEFAULT_SERVICES and service in existing_data['services']:
                    await set_device_status_in_redis(Workerconfig.DEVICE_ID, 'uninstall')
                    if await is_service_installed(service) and await uninstall_service(service):
                        existing_data['services'].remove(service)
                    else:  # inserted
                        logger.info(f'{service} doesn\'t exist on device')
            existing_data['install_services'] = [service for service in install_services_list if service not in existing_data['services']]
            existing_data['uninstall_services'] = [service for service in uninstall_services_list if service in existing_data['services'] and service not in Workerconfig.DEFAULT_SERVICES]
            existing_data['status'] = 'idle'
            updated_data_str = json.dumps(existing_data)
            await redis_db_conn.set_by_key_with_ttl(device_id, updated_data_str, Workerconfig.TTL)
            logger.info('DEVICE STATUS : IDLE - INSTALLATION AND UNINSTALLATIONS COMPLETE')
    except Exception as e:
        logger.error(f'Failed to monitor and update services for device {device_id}: {e}')
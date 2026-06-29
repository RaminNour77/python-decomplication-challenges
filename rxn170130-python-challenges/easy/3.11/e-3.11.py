# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: PyInstaller\hooks\rthooks\pyi_rth_multiprocessing.py
# Bytecode version: 3.6rc1 (3379)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import multiprocessing
import multiprocessing.spawn as spawn
import os
import sys
from subprocess import _args_from_interpreter_flags
multiprocessing.process.ORIGINAL_DIR = None

def _freeze_support():
    if len(sys.argv) >= 2 and sys.argv[-2] == '-c' and sys.argv[-1].startswith(('from multiprocessing.semaphore_tracker import main', 'from multiprocessing.resource_tracker import main', 'from multiprocessing.forkserver import main')) and (set(sys.argv[1:-2]) == set(_args_from_interpreter_flags())):
        exec(sys.argv[-1])
        sys.exit()
    if spawn.is_forking(sys.argv):
        kwds = {}
        for arg in sys.argv[2:]:
            name, value = arg.split('=')
            if value == 'None':
                kwds[name] = None
            else:
                kwds[name] = int(value)
        spawn.spawn_main(**kwds)
        sys.exit()
        
multiprocessing.freeze_support = spawn.freeze_support = _freeze_support

if sys.platform.startswith('win'):
    import multiprocessing.popen_spawn_win32 as forking
else:
    import multiprocessing.popen_fork as forking
    import multiprocessing.popen_spawn_posix as spawning

class FrozenSupportMixIn:

    def __init__(self, *args, **kw):
        if hasattr(sys, 'frozen'):
            os.putenv('_MEIPASS2', sys._MEIPASS)
        try:
            super().__init__(*args, **kw)
        finally:
            pass
        if hasattr(sys, 'frozen'):
            if hasattr(os, 'unsetenv'):
                os.unsetenv('_MEIPASS2')
            else:
                os.putenv('_MEIPASS2', '')
                
# class FrozenSupportMixIn:
#     def __init__(self, *args, **kw):
#         if hasattr(sys, 'frozen'):
#             os.putenv('_MEIPASS2', sys._MEIPASS)
#         try:
#             super().__init__(*args, **kw)
#         finally:
#             pass
#         if hasattr(sys, 'frozen'):
#             if hasattr(os, 'unsetenv'):
#                 os.unsetenv('_MEIPASS2')
#             else:
#                 os.putenv('_MEIPASS2', '')
class _Popen(FrozenSupportMixIn, forking.Popen):
    """_Popen"""
forking.Popen = _Popen
if not sys.platform.startswith('win'):
    class _Spawning_Popen(FrozenSupportMixIn, spawning.Popen):
        """_Spawning_Popen"""
    spawning.Popen = _Spawning_Popen


#     # Decompiled with PyLingual (https://pylingual.io)
# # Internal filename: PyInstaller\hooks\rthooks\pyi_rth_multiprocessing.py
# # Bytecode version: 3.6rc1 (3379)
# # Source timestamp: 1970-01-01 00:00:00 UTC (0)

# import multiprocessing
# import multiprocessing.spawn as spawn
# import os
# import sys
# from subprocess import _args_from_interpreter_flags

# multiprocessing.process.ORIGINAL_DIR = None

# def _freeze_support():
#     if (
#         len(sys.argv) >= 2 
#         and sys.argv[-2] == '-c' 
#         and sys.argv[-1].startswith(
#             (
#                 'from multiprocessing.semaphore_tracker import main', 
#                 'from multiprocessing.resource_tracker import main', 
#                 'from multiprocessing.forkserver import main'
#             )
#         ) 
#         and (set(sys.argv[1:-2]) == set(_args_from_interpreter_flags()))
#     ):
#         exec(sys.argv[-1])
#         sys.exit()
#     if spawn.is_forking(sys.argv):
#         kwds = {}
#         for arg in sys.argv[2:]:
#             name, value = arg.split('=')
#             if value == 'None':
#                 kwds[name] = None
#             else:
#                 kwds[name] = int(value)
#         spawn.spawn_main(**kwds)
#         sys.exit()

# multiprocessing.freeze_support = spawn.freeze_support = _freeze_support

# if sys.platform.startswith('win'):
#     import multiprocessing.popen_spawn_win32 as forking
# else:
#     import multiprocessing.popen_fork as forking
#     import multiprocessing.popen_spawn_posix as spawning

# class FrozenSupportMixIn:
#     def __init__(self, *args, **kw):
#         if hasattr(sys, 'frozen'):
#             os.putenv('_MEIPASS2', sys._MEIPASS)
#         try:
#             super().__init__(*args, **kw)
#         finally:
#             pass
#         if hasattr(sys, 'frozen'):
#             if hasattr(os, 'unsetenv'):
#                 os.unsetenv('_MEIPASS2')
#             else:
#                 os.putenv('_MEIPASS2', '')

# class _Popen(FrozenSupportMixIn, forking.Popen):
#     """_Popen"""

# forking.Popen = _Popen

# if not sys.platform.startswith('win'):
#     class _Spawning_Popen(FrozenSupportMixIn, spawning.Popen):
#         """_Spawning_Popen"""
#     spawning.Popen = _Spawning_Popen
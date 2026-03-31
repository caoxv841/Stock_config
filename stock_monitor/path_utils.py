
"""
路径工具模块 - 处理打包后的路径问题
"""
import os
import sys

def get_resource_path(relative_path: str) -> str:
    """
    获取资源文件的绝对路径，兼容开发环境和PyInstaller打包后的环境

    Args:
        relative_path: 相对路径

    Returns:
        资源文件的绝对路径
    """
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller打包后的环境
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

def get_data_path(relative_path: str) -> str:
    """
    获取数据文件的绝对路径，数据文件应该放在可执行文件所在目录

    Args:
        relative_path: 相对路径

    Returns:
        数据文件的绝对路径
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller打包后的环境
        base_path = os.path.dirname(sys.executable)
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

def ensure_dir_exists(file_path: str) -> None:
    """
    确保目录存在，如果不存在则创建

    Args:
        file_path: 文件路径
    """
    dir_path = os.path.dirname(file_path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)

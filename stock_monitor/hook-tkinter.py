# hook-tkinter.py
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# 收集所有tkinter子模块
hiddenimports = collect_submodules('tkinter')
datas = collect_data_files('tkinter')

# 确保包含ttk模块
hiddenimports += ['tkinter.ttk', 'tkinter.messagebox', 'tkinter.simpledialog']

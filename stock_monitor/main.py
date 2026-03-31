
import tkinter as tk
import sys
import os

# 添加ui目录到Python路径
if getattr(sys, 'frozen', False):
    # 打包后的环境
    ui_path = os.path.join(sys._MEIPASS, 'ui')
    if ui_path not in sys.path:
        sys.path.insert(0, ui_path)
else:
    # 开发环境
    ui_path = os.path.join(os.path.dirname(__file__), 'ui')
    if ui_path not in sys.path:
        sys.path.insert(0, ui_path)

# 导入MainWindow
try:
    from main_window import MainWindow
except ImportError:
    # 如果直接导入失败，尝试使用ui包导入
    from ui.main_window import MainWindow

def main():
    """主函数"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()


import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Dict, List, Optional
import threading
from datetime import datetime

from stock_manager import StockManager
from stock_api import StockAPI
from email_notifier import EmailNotifier
from ai_service import DeepSeekService
from monitor_service import MonitorService
from config import EMAIL_CONFIG, MONITOR_CONFIG, AI_PROMPTS
from path_utils import get_data_path

class MainWindow:
    def __init__(self, root):
        """
        初始化主窗口
        :param root: Tkinter根窗口
        """
        self.root = root
        self.root.title("股票盯盘软件")
        self.root.geometry("1200x800")

        # 初始化各模块
        self.stock_manager = StockManager("stock_data.json")
        self.stock_api = StockAPI()
        self.email_notifier = EmailNotifier(
            EMAIL_CONFIG.get('smtp_server', ''),
            EMAIL_CONFIG.get('smtp_port', 587),
            EMAIL_CONFIG.get('sender_email', ''),
            EMAIL_CONFIG.get('sender_password', ''),
            EMAIL_CONFIG.get('receiver_email', '')
        )

        # 导入config模块以获取API配置
        import config
        self.ai_service = DeepSeekService(
            config.DEEPSEEK_API_KEY if hasattr(config, 'DEEPSEEK_API_KEY') else '',
            config.DEEPSEEK_API_URL if hasattr(config, 'DEEPSEEK_API_URL') else 'https://api.deepseek.com/v1/chat/completions'
        )
        self.monitor_service = MonitorService(
            self.stock_manager,
            self.stock_api,
            self.email_notifier,
            self.ai_service
        )

        # 设置回调函数
        self.monitor_service.on_stock_data_updated = self._on_stock_data_updated
        self.monitor_service.on_alert_triggered = self._on_alert_triggered
        self.monitor_service.on_daily_report_sent = self._on_daily_report_sent

        # 创建UI
        self._create_ui()

        # 记录启动日志
        self._log("股票盯盘软件启动", 'info')
        self._log(f"监控时间: {MONITOR_CONFIG.get('monitor_start_time', '09:00')} - {MONITOR_CONFIG.get('monitor_end_time', '15:00')}", 'info')
        self._log(f"每日报告时间: {MONITOR_CONFIG.get('daily_report_time', '18:00')}", 'info')

        # 初始化股票列表
        self._refresh_stock_list()

        # 启动监控服务
        self.monitor_service.start()
        self._log("监控服务已启动", 'success')

    def _create_ui(self):
        """创建用户界面"""
        # 创建菜单栏
        self._create_menu()

        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建左侧面板（日志和股票列表）
        left_panel = ttk.Frame(main_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 创建日志面板
        log_frame = ttk.LabelFrame(left_panel, text="系统日志")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        # 创建日志文本框（增大高度）
        self.log_text = tk.Text(log_frame, height=15, wrap=tk.WORD, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # 配置日志文本标签
        self.log_text.tag_config('info', foreground='black')
        self.log_text.tag_config('success', foreground='green')
        self.log_text.tag_config('warning', foreground='orange')
        self.log_text.tag_config('error', foreground='red')

        # 股票列表框架
        stock_list_frame = ttk.LabelFrame(left_panel, text="股票列表")
        stock_list_frame.pack(fill=tk.BOTH, expand=True)

        # 股票列表
        self.stock_list = ttk.Treeview(stock_list_frame, columns=('code', 'name', 'price', 'change', 'volume'), show='headings')
        self.stock_list.heading('code', text='代码')
        self.stock_list.heading('name', text='名称')
        self.stock_list.heading('price', text='价格')
        self.stock_list.heading('change', text='涨跌')
        self.stock_list.heading('volume', text='成交量')

        self.stock_list.column('code', width=100)
        self.stock_list.column('name', width=100)
        self.stock_list.column('price', width=80)
        self.stock_list.column('change', width=80)
        self.stock_list.column('volume', width=100)

        self.stock_list.pack(fill=tk.BOTH, expand=True)

        # 股票操作按钮
        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(button_frame, text="添加股票", command=self._add_stock).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除股票", command=self._remove_stock).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="修改股票", command=self._edit_stock).pack(side=tk.LEFT, padx=5)
        self.refresh_button = ttk.Button(button_frame, text="刷新数据", command=self._refresh_stock_data)
        self.refresh_button.pack(side=tk.LEFT, padx=5)

        # 邮件发送按钮
        ttk.Separator(button_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)

        # 创建右侧面板（详细信息）
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)

        # 股票详细信息
        detail_frame = ttk.LabelFrame(right_panel, text="股票详细信息")
        detail_frame.pack(fill=tk.BOTH, expand=True)

        # 创建详细信息标签
        self._create_detail_labels(detail_frame)

        # 价格提醒框架
        price_alert_frame = ttk.LabelFrame(right_panel, text="价格提醒")
        price_alert_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # 价格提醒列表
        self.price_alert_list = ttk.Treeview(price_alert_frame, columns=('price', 'condition', 'triggered'), show='headings')
        self.price_alert_list.heading('price', text='价格')
        self.price_alert_list.heading('condition', text='条件')
        self.price_alert_list.heading('triggered', text='已触发')

        self.price_alert_list.column('price', width=100)
        self.price_alert_list.column('condition', width=100)
        self.price_alert_list.column('triggered', width=80)

        self.price_alert_list.pack(fill=tk.BOTH, expand=True)

        # 价格提醒操作按钮
        price_alert_button_frame = ttk.Frame(price_alert_frame)
        price_alert_button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(price_alert_button_frame, text="添加价格提醒", command=self._add_price_alert).pack(side=tk.LEFT, padx=5)
        ttk.Button(price_alert_button_frame, text="删除价格提醒", command=self._remove_price_alert).pack(side=tk.LEFT, padx=5)

        # 时间提醒框架
        time_alert_frame = ttk.LabelFrame(right_panel, text="时间提醒")
        time_alert_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # 时间提醒列表
        self.time_alert_list = ttk.Treeview(time_alert_frame, columns=('time', 'condition', 'triggered'), show='headings')
        self.time_alert_list.heading('time', text='时间')
        self.time_alert_list.heading('condition', text='条件')
        self.time_alert_list.heading('triggered', text='已触发')

        self.time_alert_list.column('time', width=100)
        self.time_alert_list.column('condition', width=100)
        self.time_alert_list.column('triggered', width=80)

        self.time_alert_list.pack(fill=tk.BOTH, expand=True)

        # 时间提醒操作按钮
        time_alert_button_frame = ttk.Frame(time_alert_frame)
        time_alert_button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(time_alert_button_frame, text="添加时间提醒", command=self._add_time_alert).pack(side=tk.LEFT, padx=5)
        ttk.Button(time_alert_button_frame, text="删除时间提醒", command=self._remove_time_alert).pack(side=tk.LEFT, padx=5)

        # AI分析框架
        ai_frame = ttk.LabelFrame(right_panel, text="AI分析")
        ai_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # AI分析文本框
        self.ai_text = tk.Text(ai_frame, height=10, wrap=tk.WORD)
        self.ai_text.pack(fill=tk.BOTH, expand=True)

        # AI分析按钮
        ai_button_frame = ttk.Frame(ai_frame)
        ai_button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(ai_button_frame, text="分析当前股票", command=self._analyze_current_stock).pack(side=tk.LEFT, padx=5)
        ttk.Button(ai_button_frame, text="市场综合分析", command=self._analyze_market).pack(side=tk.LEFT, padx=5)
        ttk.Button(ai_button_frame, text="获取AI推荐", command=self._get_ai_recommendations).pack(side=tk.LEFT, padx=5)

        # 绑定股票列表选择事件
        self.stock_list.bind('<<TreeviewSelect>>', self._on_stock_selected)

    def _log(self, message: str, level: str = 'info'):
        """
        记录日志
        :param message: 日志消息
        :param level: 日志级别 ('info', 'success', 'warning', 'error')
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_message, level)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="退出", command=self._on_exit)
        menubar.add_cascade(label="文件", menu=file_menu)

        # 设置菜单
        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(label="邮件设置", command=self._show_email_settings)
        settings_menu.add_command(label="监控设置", command=self._show_monitor_settings)
        settings_menu.add_command(label="AI设置", command=self._show_ai_settings)
        menubar.add_cascade(label="设置", menu=settings_menu)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

    def _create_detail_labels(self, parent):
        """创建详细信息标签"""
        # 创建标签字典
        self.detail_labels = {}

        # 创建标签
        labels = [
            ('code', '代码'),
            ('name', '名称'),
            ('open', '开盘价'),
            ('pre_close', '昨收价'),
            ('close', '收盘价'),
            ('current', '当前价'),
            ('high', '最高价'),
            ('low', '最低价'),
            ('volume', '成交量(手)'),
            ('amount', '成交额(元)')
        ]

        # 创建标签和值
        for i, (key, label) in enumerate(labels):
            frame = ttk.Frame(parent)
            frame.pack(fill=tk.X, padx=5, pady=2)

            ttk.Label(frame, text=f"{label}:", width=15).pack(side=tk.LEFT)
            value_label = ttk.Label(frame, text="-", width=20)
            value_label.pack(side=tk.LEFT)

            self.detail_labels[key] = value_label

    def _refresh_stock_list(self):
        """刷新股票列表"""
        # 清空列表
        for item in self.stock_list.get_children():
            self.stock_list.delete(item)

        # 获取所有股票代码
        stock_codes = self.stock_manager.get_stock_codes()

        # 添加股票到列表
        for code in stock_codes:
            stock_info = self.stock_manager.get_stock(code)
            if stock_info:
                # 确保股票代码是6位，保留前导零
                formatted_code = str(code).zfill(6)
                self.stock_list.insert('', 'end', values=(
                    formatted_code,
                    stock_info.get('name', ''),
                    '-',
                    '-',
                    '-'
                ))

    def _refresh_stock_data(self):
        """刷新股票数据"""
        self._log("开始刷新股票数据...", 'info')

        # 获取所有股票代码
        stock_codes = self.stock_manager.get_stock_codes()

        if not stock_codes:
            self._log("没有股票需要刷新", 'warning')
            return

        # 禁用刷新按钮，防止重复点击
        self.refresh_button.config(state=tk.DISABLED)

        # 使用线程加载数据，避免UI卡顿
        import threading
        def load_data():
            stock_data_list = []
            for code in stock_codes:
                # 确保股票代码是字符串并补齐6位
                code = str(code).zfill(6)
                stock_data = self.stock_api.get_stock_data(code)
                if stock_data:
                    stock_data_list.append(stock_data)
                    # 在主线程中更新日志
                    self.root.after(0, lambda c=code, p=stock_data.get('current', 0): 
                        self._log(f"股票 {c} 数据获取成功: 价格 {p:.2f}", 'success'))
                else:
                    # 在主线程中更新日志
                    self.root.after(0, lambda c=code: 
                        self._log(f"股票 {c} 数据获取失败", 'error'))

            # 在主线程中更新UI
            self.root.after(0, lambda: self._update_stock_list(stock_data_list))
            self.root.after(0, lambda: self._log(f"刷新完成，共获取 {len(stock_data_list)} 只股票数据", 'info'))
            # 重新启用刷新按钮
            self.root.after(0, lambda: self.refresh_button.config(state=tk.NORMAL))

        threading.Thread(target=load_data, daemon=True).start()

    def _update_stock_list(self, stock_data_list: List[Dict]):
        """
        更新股票列表
        :param stock_data_list: 股票数据列表
        """
        print(f"更新股票列表，共 {len(stock_data_list)} 只股票")
        # 获取现有列表项
        existing_items = {}
        for item in self.stock_list.get_children():
            values = self.stock_list.item(item)['values']
            if values:
                # 确保股票代码是6位，保留前导零
                code = str(values[0]).zfill(6)
                existing_items[code] = item
                print(f"现有股票代码: {code}")
        print(f"现有股票代码列表: {list(existing_items.keys())}")

        # 更新或添加股票到列表
        for stock_data in stock_data_list:
            # 确保股票代码是6位，保留前导零
            code = str(stock_data.get('code', '')).zfill(6)
            print(f"新获取的股票代码: {code}")
            name = stock_data.get('name', '')
            current = stock_data.get('current', 0)
            pre_close = stock_data.get('pre_close', 0)

            # 计算涨跌
            change = current - pre_close
            change_percent = (change / pre_close) * 100 if pre_close > 0 else 0
            change_str = f"{change:.2f} ({change_percent:.2f}%)"

            # 格式化成交量
            volume = stock_data.get('volume', 0)
            volume_str = f"{volume:,}"

            # 如果股票已存在，更新它；否则添加新股票
            if code in existing_items:
                self.stock_list.item(existing_items[code], values=(
                    code,
                    name,
                    f"{current:.2f}",
                    change_str,
                    volume_str
                ))
            else:
                self.stock_list.insert('', 'end', values=(
                    code,
                    name,
                    f"{current:.2f}",
                    change_str,
                    volume_str
                ))

    def _on_stock_data_updated(self, stock_data_list: List[Dict]):
        """
        股票数据更新回调
        :param stock_data_list: 股票数据列表
        """
        # 记录日志
        if stock_data_list:
            self._log(f"股票数据自动更新，共 {len(stock_data_list)} 只股票", 'info')
            for stock_data in stock_data_list:
                code = stock_data.get('code', '')
                price = stock_data.get('current', 0)
                self._log(f"股票 {code} 价格更新: {price:.2f}", 'info')

        # 在主线程中更新UI - 使用函数避免lambda闭包问题
        def update_ui():
            self._update_stock_list(stock_data_list)
            # 更新当前选中的股票详细信息
            selected_items = self.stock_list.selection()
            if selected_items:
                item = selected_items[0]
                code = self.stock_list.item(item)['values'][0]
                for stock_data in stock_data_list:
                    if stock_data.get('code', '') == code:
                        self._update_detail_labels(stock_data)
                        break

        self.root.after(0, update_ui)

    def _update_detail_labels(self, stock_data: Dict):
        """
        更新详细信息标签
        :param stock_data: 股票数据
        """
        try:
            print(f"更新详细信息: {stock_data}")
            # 更新基本信息
            self.detail_labels['code'].config(text=stock_data.get('code', '-'))
            self.detail_labels['name'].config(text=stock_data.get('name', '-'))
            self.detail_labels['open'].config(text=f"{stock_data.get('open', 0):.2f}")
            self.detail_labels['pre_close'].config(text=f"{stock_data.get('pre_close', 0):.2f}")
            self.detail_labels['close'].config(text=f"{stock_data.get('close', 0):.2f}")
            self.detail_labels['current'].config(text=f"{stock_data.get('current', 0):.2f}")
            self.detail_labels['high'].config(text=f"{stock_data.get('high', 0):.2f}")
            self.detail_labels['low'].config(text=f"{stock_data.get('low', 0):.2f}")
            self.detail_labels['volume'].config(text=f"{stock_data.get('volume', 0):,}")
            self.detail_labels['amount'].config(text=f"{stock_data.get('amount', 0):,.2f}")
            print("详细信息更新成功")
        except Exception as e:
            print(f"更新详细信息失败: {e}")
            import traceback
            traceback.print_exc()

    def _on_alert_triggered(self, stock_code: str, alert_type: str, alert: Dict):
        """
        提醒触发回调
        :param stock_code: 股票代码
        :param alert_type: 提醒类型
        :param alert: 提醒信息
        """
        # 记录日志
        self._log(f"股票 {stock_code} 触发{alert_type}提醒: {alert}", 'warning')

        # 显示提醒消息
        message = f"股票 {stock_code} 触发{alert_type}提醒: {alert}"
        self.root.after(0, lambda: messagebox.showinfo("提醒", message))

    def _on_daily_report_sent(self, stock_data_list: List[Dict], ai_recommendations: str):
        """
        每日报告发送回调
        :param stock_data_list: 股票数据列表
        :param ai_recommendations: AI推荐
        """
        # 显示报告发送成功消息
        self.root.after(0, lambda: messagebox.showinfo("每日报告", "每日报告已发送"))

    def _on_stock_selected(self, event):
        """股票选择事件处理"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            return

        item = selected_items[0]
        # 确保股票代码是6位，保留前导零
        code = str(self.stock_list.item(item)['values'][0]).zfill(6)

        # 使用线程加载股票数据，避免UI卡顿
        import threading
        def load_stock_data():
            print(f"开始加载股票数据: {code}")
            # 获取股票实时数据
            stock_data = self.stock_api.get_stock_data(code)
            print(f"获取到的股票数据: {stock_data}")
            if stock_data:
                # 在主线程中更新UI - 使用函数避免lambda闭包问题
                def update_ui():
                    self._update_detail_labels(stock_data)
                    self._log(f"已选择股票 {code} ({stock_data.get('name', '')})，当前价格: {stock_data.get('current', 0):.2f}", 'info')
                self.root.after(0, update_ui)
            else:
                print(f"未获取到股票数据: {code}")

            # 获取股票信息
            stock_info = self.stock_manager.get_stock(code)
            if stock_info:
                # 在主线程中更新提醒列表 - 使用函数避免lambda闭包问题
                def update_alerts():
                    self._update_price_alert_list(stock_info)
                    self._update_time_alert_list(stock_info)
                self.root.after(0, update_alerts)

        threading.Thread(target=load_stock_data, daemon=True).start()

    def _update_price_alert_list(self, stock_info: Dict):
        """
        更新价格提醒列表
        :param stock_info: 股票信息
        """
        # 清空列表
        for item in self.price_alert_list.get_children():
            self.price_alert_list.delete(item)

        # 添加价格提醒到列表
        for alert in stock_info.get('price_alerts', []):
            condition_str = "高于" if alert.get('condition', '') == 'greater' else "低于"
            triggered_str = "是" if alert.get('triggered', False) else "否"

            self.price_alert_list.insert('', 'end', values=(
                f"{alert.get('price', 0):.2f}",
                condition_str,
                triggered_str
            ))

    def _update_time_alert_list(self, stock_info: Dict):
        """
        更新时间提醒列表
        :param stock_info: 股票信息
        """
        # 清空列表
        for item in self.time_alert_list.get_children():
            self.time_alert_list.delete(item)

        # 添加时间提醒到列表
        for alert in stock_info.get('time_alerts', []):
            condition_str = "每日" if alert.get('condition', '') == 'daily' else "一次"
            triggered_str = "是" if alert.get('triggered', False) else "否"

            self.time_alert_list.insert('', 'end', values=(
                alert.get('time', ''),
                condition_str,
                triggered_str
            ))

    def _add_stock(self):
        """添加股票"""
        # 创建添加股票对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加股票")
        dialog.geometry("400x300")

        # 股票代码
        ttk.Label(dialog, text="股票代码:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        code_entry = ttk.Entry(dialog)
        code_entry.grid(row=0, column=1, padx=5, pady=5)

        # 股票名称
        ttk.Label(dialog, text="股票名称:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        name_entry = ttk.Entry(dialog)
        name_entry.grid(row=1, column=1, padx=5, pady=5)

        # 备注
        ttk.Label(dialog, text="备注:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        notes_text = tk.Text(dialog, height=5)
        notes_text.grid(row=2, column=1, padx=5, pady=5)

        # 添加按钮
        def add_stock():
            code = code_entry.get().strip()
            name = name_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()

            if not code:
                messagebox.showerror("错误", "请输入股票代码")
                self._log("添加股票失败：未输入股票代码", 'error')
                return

            # 添加股票
            if self.stock_manager.add_stock(code, name, notes=notes):
                messagebox.showinfo("成功", f"股票 {code} 添加成功")
                self._log(f"股票 {code} ({name}) 添加成功", 'success')
                dialog.destroy()
                self._refresh_stock_list()
            else:
                messagebox.showerror("错误", f"股票 {code} 添加失败")
                self._log(f"股票 {code} 添加失败", 'error')

        ttk.Button(dialog, text="添加", command=add_stock).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_stock(self):
        """删除股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要删除的股票")
            self._log("删除股票失败：未选择股票", 'warning')
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 确认删除
        if messagebox.askyesno("确认", f"确定要删除股票 {code} 吗？"):
            if self.stock_manager.remove_stock(code):
                messagebox.showinfo("成功", f"股票 {code} 删除成功")
                self._log(f"股票 {code} 删除成功", 'success')
                self._refresh_stock_list()
            else:
                messagebox.showerror("错误", f"股票 {code} 删除失败")
                self._log(f"股票 {code} 删除失败", 'error')

    def _edit_stock(self):
        """修改股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要修改的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 获取股票信息
        stock_info = self.stock_manager.get_stock(code)
        if not stock_info:
            messagebox.showerror("错误", f"未找到股票 {code} 的信息")
            return

        # 创建修改股票对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("修改股票")
        dialog.geometry("400x300")

        # 股票代码
        ttk.Label(dialog, text="股票代码:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        code_label = ttk.Label(dialog, text=code)
        code_label.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # 股票名称
        ttk.Label(dialog, text="股票名称:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        name_entry = ttk.Entry(dialog)
        name_entry.insert(0, stock_info.get('name', ''))
        name_entry.grid(row=1, column=1, padx=5, pady=5)

        # 备注
        ttk.Label(dialog, text="备注:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        notes_text = tk.Text(dialog, height=5)
        notes_text.insert("1.0", stock_info.get('notes', ''))
        notes_text.grid(row=2, column=1, padx=5, pady=5)

        # 修改按钮
        def edit_stock():
            name = name_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()

            # 修改股票
            if self.stock_manager.update_stock(code, stock_name=name, notes=notes):
                messagebox.showinfo("成功", f"股票 {code} 修改成功")
                dialog.destroy()
                self._refresh_stock_list()
            else:
                messagebox.showerror("错误", f"股票 {code} 修改失败")

        ttk.Button(dialog, text="修改", command=edit_stock).grid(row=3, column=0, columnspan=2, pady=10)

    def _add_price_alert(self):
        """添加价格提醒"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要添加价格提醒的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 创建添加价格提醒对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加价格提醒")
        dialog.geometry("300x200")

        # 价格
        ttk.Label(dialog, text="价格:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        price_entry = ttk.Entry(dialog)
        price_entry.grid(row=0, column=1, padx=5, pady=5)

        # 条件
        ttk.Label(dialog, text="条件:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        condition_var = tk.StringVar(value="greater")
        ttk.Radiobutton(dialog, text="高于", variable=condition_var, value="greater").grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        ttk.Radiobutton(dialog, text="低于", variable=condition_var, value="less").grid(row=2, column=1, padx=5, pady=5, sticky=tk.W)

        # 添加按钮
        def add_alert():
            try:
                price = float(price_entry.get())
                condition = condition_var.get()

                # 添加价格提醒
                if self.stock_manager.add_price_alert(code, price, condition):
                    self._log(f"股票 {code} 添加价格提醒成功: {price:.2f} ({'高于' if condition == 'greater' else '低于'})", 'success')
                    messagebox.showinfo("成功", f"价格提醒添加成功")
                    dialog.destroy()

                    # 更新价格提醒列表
                    stock_info = self.stock_manager.get_stock(code)
                    self._update_price_alert_list(stock_info)
                else:
                    self._log(f"股票 {code} 添加价格提醒失败", 'error')
                    messagebox.showerror("错误", f"价格提醒添加失败")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的价格")

        ttk.Button(dialog, text="添加", command=add_alert).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_price_alert(self):
        """删除价格提醒"""
        selected_items = self.price_alert_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要删除的价格提醒")
            return

        item = selected_items[0]
        index = self.price_alert_list.index(item)

        # 获取当前选中的股票代码
        selected_stock_items = self.stock_list.selection()
        if not selected_stock_items:
            messagebox.showwarning("警告", "请选择股票")
            return

        stock_item = selected_stock_items[0]
        code = self.stock_list.item(stock_item)['values'][0]

        # 删除价格提醒
        if self.stock_manager.remove_price_alert(code, index):
            self._log(f"股票 {code} 删除价格提醒成功", 'success')
            messagebox.showinfo("成功", f"价格提醒删除成功")

            # 更新价格提醒列表
            stock_info = self.stock_manager.get_stock(code)
            self._update_price_alert_list(stock_info)
        else:
            self._log(f"股票 {code} 删除价格提醒失败", 'error')
            messagebox.showerror("错误", f"价格提醒删除失败")

    def _add_time_alert(self):
        """添加时间提醒"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要添加时间提醒的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 创建添加时间提醒对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加时间提醒")
        dialog.geometry("300x200")

        # 时间
        ttk.Label(dialog, text="时间:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        time_entry = ttk.Entry(dialog)
        time_entry.insert(0, "09:30")
        time_entry.grid(row=0, column=1, padx=5, pady=5)

        # 条件
        ttk.Label(dialog, text="条件:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        condition_var = tk.StringVar(value="daily")
        ttk.Radiobutton(dialog, text="每日", variable=condition_var, value="daily").grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        ttk.Radiobutton(dialog, text="一次", variable=condition_var, value="once").grid(row=2, column=1, padx=5, pady=5, sticky=tk.W)

        # 添加按钮
        def add_alert():
            time_str = time_entry.get().strip()
            condition = condition_var.get()

            # 验证时间格式
            try:
                datetime.strptime(time_str, '%H:%M')
            except ValueError:
                messagebox.showerror("错误", "请输入有效的时间格式 (HH:MM)")
                return

            # 添加时间提醒
            if self.stock_manager.add_time_alert(code, time_str, condition):
                self._log(f"股票 {code} 添加时间提醒成功: {time_str} ({'每日' if condition == 'daily' else '一次'})", 'success')
                messagebox.showinfo("成功", f"时间提醒添加成功")
                dialog.destroy()

                # 更新时间提醒列表
                stock_info = self.stock_manager.get_stock(code)
                self._update_time_alert_list(stock_info)
            else:
                self._log(f"股票 {code} 添加时间提醒失败", 'error')
                messagebox.showerror("错误", f"时间提醒添加失败")

        ttk.Button(dialog, text="添加", command=add_alert).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_time_alert(self):
        """删除时间提醒"""
        selected_items = self.time_alert_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要删除的时间提醒")
            return

        item = selected_items[0]
        index = self.time_alert_list.index(item)

        # 获取当前选中的股票代码
        selected_stock_items = self.stock_list.selection()
        if not selected_stock_items:
            messagebox.showwarning("警告", "请选择股票")
            return

        stock_item = selected_stock_items[0]
        code = self.stock_list.item(stock_item)['values'][0]

        # 删除时间提醒
        if self.stock_manager.remove_time_alert(code, index):
            self._log(f"股票 {code} 删除时间提醒成功", 'success')
            messagebox.showinfo("成功", f"时间提醒删除成功")

            # 更新时间提醒列表
            stock_info = self.stock_manager.get_stock(code)
            self._update_time_alert_list(stock_info)
        else:
            self._log(f"股票 {code} 删除时间提醒失败", 'error')
            messagebox.showerror("错误", f"时间提醒删除失败")

    def _analyze_current_stock(self):
        """分析当前股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请选择要分析的股票")
            self._log("分析股票失败：未选择股票", 'warning')
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 获取股票分析
        self._log(f"开始分析股票 {code}...", 'info')
        analysis = self.monitor_service.get_stock_analysis(code)
        if analysis:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert(tk.END, analysis)
            self._log(f"股票 {code} 分析完成", 'success')
        else:
            self._log(f"股票 {code} 分析失败", 'error')
            messagebox.showerror("错误", "获取股票分析失败")

    def _analyze_market(self):
        """市场综合分析"""
        # 获取市场分析
        self._log("开始市场综合分析...", 'info')
        analysis = self.monitor_service.get_market_summary()
        if analysis:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert(tk.END, analysis)
            self._log("市场综合分析完成", 'success')
        else:
            self._log("市场综合分析失败", 'error')
            messagebox.showerror("错误", "获取市场分析失败")

    def _get_ai_recommendations(self):
        """获取AI推荐"""
        # 获取市场热门股票
        self._log("开始获取AI推荐...", 'info')
        hot_stocks = self.stock_api.get_market_hot_stocks(10)

        # 获取AI推荐
        recommendations = self.ai_service.get_daily_recommendations(hot_stocks=hot_stocks)
        if recommendations:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert(tk.END, recommendations)
            self._log("AI推荐获取完成", 'success')
        else:
            self._log("AI推荐获取失败", 'error')
            messagebox.showerror("错误", "获取AI推荐失败")

    def _show_email_settings(self):
        """显示邮件设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("邮件设置")
        dialog.geometry("500x400")

        # SMTP服务器
        ttk.Label(dialog, text="SMTP服务器:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        smtp_server_entry = ttk.Entry(dialog)
        smtp_server_entry.insert(0, EMAIL_CONFIG.get('smtp_server', ''))
        smtp_server_entry.grid(row=0, column=1, padx=5, pady=5)

        # SMTP端口
        ttk.Label(dialog, text="SMTP端口:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        smtp_port_entry = ttk.Entry(dialog)
        smtp_port_entry.insert(0, str(EMAIL_CONFIG.get('smtp_port', 587)))
        smtp_port_entry.grid(row=1, column=1, padx=5, pady=5)

        # 发件人邮箱
        ttk.Label(dialog, text="发件人邮箱:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        sender_email_entry = ttk.Entry(dialog)
        sender_email_entry.insert(0, EMAIL_CONFIG.get('sender_email', ''))
        sender_email_entry.grid(row=2, column=1, padx=5, pady=5)

        # 发件人密码
        ttk.Label(dialog, text="发件人密码:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        sender_password_entry = ttk.Entry(dialog, show="*")
        sender_password_entry.insert(0, EMAIL_CONFIG.get('sender_password', ''))
        sender_password_entry.grid(row=3, column=1, padx=5, pady=5)

        # 收件人邮箱
        ttk.Label(dialog, text="收件人邮箱:").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        receiver_email_entry = ttk.Entry(dialog)
        receiver_email_entry.insert(0, EMAIL_CONFIG.get('receiver_email', ''))
        receiver_email_entry.grid(row=4, column=1, padx=5, pady=5)

        # 保存按钮
        def save_settings():
            try:
                EMAIL_CONFIG['smtp_server'] = smtp_server_entry.get().strip()
                EMAIL_CONFIG['smtp_port'] = int(smtp_port_entry.get().strip())
                EMAIL_CONFIG['sender_email'] = sender_email_entry.get().strip()
                EMAIL_CONFIG['sender_password'] = sender_password_entry.get().strip()
                EMAIL_CONFIG['receiver_email'] = receiver_email_entry.get().strip()

                # 保存设置到文件
                import config
                # 获取最新的API配置
                api_key = config.DEEPSEEK_API_KEY if hasattr(config, 'DEEPSEEK_API_KEY') else ''
                api_url = config.DEEPSEEK_API_URL if hasattr(config, 'DEEPSEEK_API_URL') else 'https://api.deepseek.com/v1/chat/completions'

                # 获取config.py的完整路径
                config_path = get_data_path('config.py')

                with open(config_path, 'w', encoding='utf-8') as f:
                    f.write(f"# 配置文件\n\n")
                    f.write(f"# DeepSeek API配置\n")
                    f.write(f"DEEPSEEK_API_KEY = \"{api_key}\"\n")
                    f.write(f"DEEPSEEK_API_URL = \"{api_url}\"\n\n")
                    f.write(f"# 邮件配置\n")
                    f.write(f"EMAIL_CONFIG = {repr(EMAIL_CONFIG)}\n\n")
                    f.write(f"# 监控配置\n")
                    f.write(f"MONITOR_CONFIG = {repr(MONITOR_CONFIG)}\n\n")
                    f.write(f"# AI提示词配置\n")
                    f.write(f"AI_PROMPTS = {repr(AI_PROMPTS)}\n")

                # 更新邮件通知服务
                self.email_notifier.smtp_server = EMAIL_CONFIG['smtp_server']
                self.email_notifier.smtp_port = EMAIL_CONFIG['smtp_port']
                self.email_notifier.sender_email = EMAIL_CONFIG['sender_email']
                self.email_notifier.sender_password = EMAIL_CONFIG['sender_password']
                self.email_notifier.receiver_email = EMAIL_CONFIG['receiver_email']

                self._log("邮件设置保存成功", 'success')
                messagebox.showinfo("成功", "邮件设置保存成功")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"保存设置失败: {e}")

        ttk.Button(dialog, text="保存", command=save_settings).grid(row=5, column=0, columnspan=2, pady=10)

    def _show_monitor_settings(self):
        """显示监控设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("监控设置")
        dialog.geometry("400x300")

        # 监控开始时间
        ttk.Label(dialog, text="监控开始时间:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        start_time_entry = ttk.Entry(dialog)
        start_time_entry.insert(0, MONITOR_CONFIG.get('monitor_start_time', '09:00'))
        start_time_entry.grid(row=0, column=1, padx=5, pady=5)

        # 监控结束时间
        ttk.Label(dialog, text="监控结束时间:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        end_time_entry = ttk.Entry(dialog)
        end_time_entry.insert(0, MONITOR_CONFIG.get('monitor_end_time', '15:00'))
        end_time_entry.grid(row=1, column=1, padx=5, pady=5)

        # 每日报告时间
        ttk.Label(dialog, text="每日报告时间:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        report_time_entry = ttk.Entry(dialog)
        report_time_entry.insert(0, MONITOR_CONFIG.get('daily_report_time', '18:00'))
        report_time_entry.grid(row=2, column=1, padx=5, pady=5)

        # 最小访问间隔
        ttk.Label(dialog, text="最小访问间隔(秒):").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        min_interval_entry = ttk.Entry(dialog)
        min_interval_entry.insert(0, str(MONITOR_CONFIG.get('min_interval', 2)))
        min_interval_entry.grid(row=3, column=1, padx=5, pady=5)

        # 最大访问间隔
        ttk.Label(dialog, text="最大访问间隔(秒):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        max_interval_entry = ttk.Entry(dialog)
        max_interval_entry.insert(0, str(MONITOR_CONFIG.get('max_interval', 3)))
        max_interval_entry.grid(row=4, column=1, padx=5, pady=5)

        # 保存按钮
        def save_settings():
            try:
                MONITOR_CONFIG['monitor_start_time'] = start_time_entry.get().strip()
                MONITOR_CONFIG['monitor_end_time'] = end_time_entry.get().strip()
                MONITOR_CONFIG['daily_report_time'] = report_time_entry.get().strip()
                MONITOR_CONFIG['min_interval'] = int(min_interval_entry.get().strip())
                MONITOR_CONFIG['max_interval'] = int(max_interval_entry.get().strip())

                # 保存设置到文件
                import config
                # 获取最新的API配置
                api_key = config.DEEPSEEK_API_KEY if hasattr(config, 'DEEPSEEK_API_KEY') else ''
                api_url = config.DEEPSEEK_API_URL if hasattr(config, 'DEEPSEEK_API_URL') else 'https://api.deepseek.com/v1/chat/completions'

                # 获取config.py的完整路径
                config_path = get_data_path('config.py')

                with open(config_path, 'w', encoding='utf-8') as f:
                    f.write(f"# 配置文件\n\n")
                    f.write(f"# DeepSeek API配置\n")
                    f.write(f"DEEPSEEK_API_KEY = \"{api_key}\"\n")
                    f.write(f"DEEPSEEK_API_URL = \"{api_url}\"\n\n")
                    f.write(f"# 邮件配置\n")
                    f.write(f"EMAIL_CONFIG = {repr(EMAIL_CONFIG)}\n\n")
                    f.write(f"# 监控配置\n")
                    f.write(f"MONITOR_CONFIG = {repr(MONITOR_CONFIG)}\n\n")
                    f.write(f"# AI提示词配置\n")
                    f.write(f"AI_PROMPTS = {repr(AI_PROMPTS)}\n")

                # 更新监控服务
                self.monitor_service.update_monitor_config(
                    MONITOR_CONFIG['monitor_start_time'],
                    MONITOR_CONFIG['monitor_end_time'],
                    MONITOR_CONFIG['daily_report_time'],
                    MONITOR_CONFIG['min_interval'],
                    MONITOR_CONFIG['max_interval']
                )

                self._log("监控设置保存成功", 'success')
                messagebox.showinfo("成功", "监控设置保存成功")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"保存设置失败: {e}")

        ttk.Button(dialog, text="保存", command=save_settings).grid(row=5, column=0, columnspan=2, pady=10)

    def _show_ai_settings(self):
        """显示AI设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("AI设置")
        dialog.geometry("500x300")

        # 导入config模块以获取API配置
        import config

        # API密钥
        ttk.Label(dialog, text="DeepSeek API密钥:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        api_key_entry = ttk.Entry(dialog, show="*")
        api_key_entry.insert(0, config.DEEPSEEK_API_KEY if hasattr(config, 'DEEPSEEK_API_KEY') else '')
        api_key_entry.grid(row=0, column=1, padx=5, pady=5)

        # API地址
        ttk.Label(dialog, text="DeepSeek API地址:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        api_url_entry = ttk.Entry(dialog)
        api_url_entry.insert(0, config.DEEPSEEK_API_URL if hasattr(config, 'DEEPSEEK_API_URL') else 'https://api.deepseek.com/v1/chat/completions')
        api_url_entry.grid(row=1, column=1, padx=5, pady=5)

        # 分析提示词
        ttk.Label(dialog, text="分析提示词:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        analysis_prompt_text = tk.Text(dialog, height=5)
        analysis_prompt_text.insert("1.0", AI_PROMPTS.get('analysis', ''))
        analysis_prompt_text.grid(row=2, column=1, padx=5, pady=5)

        # 推荐提示词
        ttk.Label(dialog, text="推荐提示词:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        recommendation_prompt_text = tk.Text(dialog, height=5)
        recommendation_prompt_text.insert("1.0", AI_PROMPTS.get('recommendation', ''))
        recommendation_prompt_text.grid(row=3, column=1, padx=5, pady=5)

        # 保存按钮
        def save_settings():
            try:
                # 更新AI_PROMPTS
                AI_PROMPTS['analysis'] = analysis_prompt_text.get("1.0", tk.END).strip()
                AI_PROMPTS['recommendation'] = recommendation_prompt_text.get("1.0", tk.END).strip()

                # 获取API密钥和URL
                api_key = api_key_entry.get().strip()
                api_url = api_url_entry.get().strip()

                # 保存设置到文件
                config_path = get_data_path('config.py')
                with open(config_path, 'w', encoding='utf-8') as f:
                    f.write(f"# 配置文件\n\n")
                    f.write(f"# DeepSeek API配置\n")
                    f.write(f"DEEPSEEK_API_KEY = \"{api_key}\"\n")
                    f.write(f"DEEPSEEK_API_URL = \"{api_url}\"\n\n")
                    f.write(f"# 邮件配置\n")
                    f.write(f"EMAIL_CONFIG = {repr(EMAIL_CONFIG)}\n\n")
                    f.write(f"# 监控配置\n")
                    f.write(f"MONITOR_CONFIG = {repr(MONITOR_CONFIG)}\n\n")
                    f.write(f"# AI提示词配置\n")
                    f.write(f"AI_PROMPTS = {repr(AI_PROMPTS)}\n")

                # 更新config模块中的值
                config.DEEPSEEK_API_KEY = api_key
                config.DEEPSEEK_API_URL = api_url

                # 更新AI服务
                self.ai_service.api_key = api_key
                self.ai_service.api_url = api_url

                self._log("AI设置保存成功", 'success')
                messagebox.showinfo("成功", "AI设置保存成功")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"保存设置失败: {e}")

        ttk.Button(dialog, text="保存", command=save_settings).grid(row=4, column=0, columnspan=2, pady=10)

    def _show_about(self):
        """显示关于对话框"""
        messagebox.showinfo("关于", "股票盯盘软件 v1.0\n\n这是一个功能完善的股票盯盘软件，支持实时监控、价格/时间提醒、AI分析等功能。")

    def _send_stock_table(self):
        """发送股票数据表格"""
        # 获取所有股票代码
        stock_codes = self.stock_manager.get_stock_codes()

        if not stock_codes:
            messagebox.showwarning("警告", "没有股票数据可发送")
            return

        # 获取股票数据
        stock_data_list = []
        for code in stock_codes:
            code = str(code).zfill(6)
            stock_data = self.stock_api.get_stock_data(code)
            if stock_data:
                stock_data_list.append(stock_data)

        if not stock_data_list:
            messagebox.showwarning("警告", "未能获取股票数据")
            return

        # 发送邮件
        success = self.email_notifier.send_stock_table(stock_data_list)
        if success:
            self._log(f"股票表格发送成功，共 {len(stock_data_list)} 只股票", 'success')
            messagebox.showinfo("成功", f"股票表格发送成功，共 {len(stock_data_list)} 只股票")
        else:
            self._log("股票表格发送失败", 'error')
            messagebox.showerror("错误", "股票表格发送失败，请检查邮件配置")

    def _send_buy_signal(self):
        """发送买入信号"""
        # 获取当前选中的股票
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择一只股票")
            return

        item = selected_items[0]
        values = self.stock_list.item(item)['values']
        code = values[0]
        name = values[1]
        current_price = float(values[2].replace(',', ''))

        # 弹出对话框输入买入原因
        reason = simpledialog.askstring("买入信号", f"请输入 {name} 的买入原因:", parent=self.root)

        if reason is None:
            return

        # 发送邮件
        success = self.email_notifier.send_buy_signal(code, name, current_price, reason)
        if success:
            self._log(f"买入信号发送成功: {name} ({code})", 'success')
            messagebox.showinfo("成功", f"买入信号发送成功: {name}")
        else:
            self._log(f"买入信号发送失败: {name} ({code})", 'error')
            messagebox.showerror("错误", "买入信号发送失败，请检查邮件配置")

    def _send_sell_signal(self):
        """发送卖出信号"""
        # 获取当前选中的股票
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择一只股票")
            return

        item = selected_items[0]
        values = self.stock_list.item(item)['values']
        code = values[0]
        name = values[1]
        current_price = float(values[2].replace(',', ''))

        # 弹出对话框输入卖出原因
        reason = simpledialog.askstring("卖出信号", f"请输入 {name} 的卖出原因:", parent=self.root)

        if reason is None:
            return

        # 发送邮件
        success = self.email_notifier.send_sell_signal(code, name, current_price, reason)
        if success:
            self._log(f"卖出信号发送成功: {name} ({code})", 'success')
            messagebox.showinfo("成功", f"卖出信号发送成功: {name}")
        else:
            self._log(f"卖出信号发送失败: {name} ({code})", 'error')
            messagebox.showerror("错误", "卖出信号发送失败，请检查邮件配置")

    def _on_exit(self):
        """退出程序"""
        # 记录退出日志
        self._log("正在停止监控服务...", 'info')

        # 停止监控服务
        self.monitor_service.stop()
        self._log("监控服务已停止", 'success')
        self._log("股票盯盘软件退出", 'info')

        # 退出程序
        self.root.quit()
        self.root.destroy()

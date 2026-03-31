
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List, Optional
from datetime import datetime

from stock_manager import StockManager
from stock_api import StockAPI
from email_notifier import EmailNotifier
from ai_service import DeepSeekService
from monitor_service import MonitorService
from config import EMAIL_CONFIG, MONITOR_CONFIG, AI_PROMPTS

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
        self.ai_service = DeepSeekService(
            AI_PROMPTS.get('deepseek_api_key', ''),
            AI_PROMPTS.get('deepseek_api_url', 'https://api.deepseek.com/v1/chat/completions')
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

        # 初始化股票列表
        self._refresh_stock_list()

        # 启动监控服务
        self.monitor_service.start()

    def _create_ui(self):
        """创建用户界面"""
        # 创建菜单栏
        self._create_menu()

        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建左侧面板（股票列表）
        left_panel = ttk.Frame(main_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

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
        ttk.Button(button_frame, text="刷新数据", command=self._refresh_stock_data).pack(side=tk.LEFT, padx=5)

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
            ('close', '收盘价'),
            ('current', '当前价'),
            ('high', '最高价'),
            ('low', '最低价'),
            ('volume', '成交量'),
            ('amount', '成交额'),
            ('volume_ratio', '量比'),
            ('main_inflow', '主力净流入'),
            ('main_outflow', '主力净流出'),
            ('large_orders', '大单'),
            ('medium_orders', '中单'),
            ('small_orders', '小单')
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
                self.stock_list.insert('', 'end', values=(
                    code,
                    stock_info.get('name', ''),
                    '-',
                    '-',
                    '-'
                ))

    def _refresh_stock_data(self):
        """刷新股票数据"""
        # 获取所有股票代码
        stock_codes = self.stock_manager.get_stock_codes()

        # 获取股票数据
        stock_data_list = []
        for code in stock_codes:
            stock_data = self.stock_api.get_stock_data(code)
            if stock_data:
                stock_data_list.append(stock_data)

        # 更新股票列表
        self._update_stock_list(stock_data_list)

    def _update_stock_list(self, stock_data_list: List[Dict]):
        """
        更新股票列表
        :param stock_data_list: 股票数据列表
        """
        # 清空列表
        for item in self.stock_list.get_children():
            self.stock_list.delete(item)

        # 添加股票到列表
        for stock_data in stock_data_list:
            code = stock_data.get('code', '')
            name = stock_data.get('name', '')
            current = stock_data.get('current', 0)
            close = stock_data.get('close', 0)

            # 计算涨跌
            change = current - close
            change_percent = (change / close) * 100 if close > 0 else 0
            change_str = f"{change:.2f} ({change_percent:.2f}%)"

            # 格式化成交量
            volume = stock_data.get('volume', 0)
            volume_str = f"{volume:,}"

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
        # 在主线程中更新UI
        self.root.after(0, lambda: self._update_stock_list(stock_data_list))

        # 更新当前选中的股票详细信息
        selected_items = self.stock_list.selection()
        if selected_items:
            item = selected_items[0]
            code = self.stock_list.item(item)['values'][0]
            for stock_data in stock_data_list:
                if stock_data.get('code', '') == code:
                    self.root.after(0, lambda: self._update_detail_labels(stock_data))
                    break

    def _on_alert_triggered(self, stock_code: str, alert_type: str, alert: Dict):
        """
        提醒触发回调
        :param stock_code: 股票代码
        :param alert_type: 提醒类型
        :param alert: 提醒信息
        """
        # 在主线程中显示提醒
        message = f"股票 {stock_code} 的{alert_type}提醒已触发"
        self.root.after(0, lambda: messagebox.showinfo("提醒", message))

    def _on_daily_report_sent(self, stock_data_list: List[Dict], ai_recommendations: str):
        """
        每日报告发送回调
        :param stock_data_list: 股票数据列表
        :param ai_recommendations: AI推荐
        """
        # 在主线程中显示通知
        message = f"每日报告已发送，包含 {len(stock_data_list)} 只股票"
        self.root.after(0, lambda: messagebox.showinfo("每日报告", message))

    def _on_stock_selected(self, event):
        """股票选择事件处理"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 获取股票信息
        stock_info = self.stock_manager.get_stock(code)
        if stock_info:
            # 更新价格提醒列表
            self._update_price_alert_list(code, stock_info.get('price_alerts', []))

            # 更新时间提醒列表
            self._update_time_alert_list(code, stock_info.get('time_alerts', []))

    def _update_detail_labels(self, stock_data: Dict):
        """
        更新详细信息标签
        :param stock_data: 股票数据
        """
        # 更新基本信息
        self.detail_labels['code'].config(text=stock_data.get('code', ''))
        self.detail_labels['name'].config(text=stock_data.get('name', ''))
        self.detail_labels['open'].config(text=f"{stock_data.get('open', 0):.2f}")
        self.detail_labels['close'].config(text=f"{stock_data.get('close', 0):.2f}")
        self.detail_labels['current'].config(text=f"{stock_data.get('current', 0):.2f}")
        self.detail_labels['high'].config(text=f"{stock_data.get('high', 0):.2f}")
        self.detail_labels['low'].config(text=f"{stock_data.get('low', 0):.2f}")
        self.detail_labels['volume'].config(text=f"{stock_data.get('volume', 0):,}")
        self.detail_labels['amount'].config(text=f"{stock_data.get('amount', 0):,.2f}")
        self.detail_labels['volume_ratio'].config(text=f"{stock_data.get('volume_ratio', 0):.2f}")

        # 更新大单数据
        orders = stock_data.get('orders', {})
        self.detail_labels['main_inflow'].config(text=f"{orders.get('main_inflow', 0):,.2f}")
        self.detail_labels['main_outflow'].config(text=f"{orders.get('main_outflow', 0):,.2f}")
        self.detail_labels['large_orders'].config(text=f"{orders.get('large_orders', 0):,.2f}")
        self.detail_labels['medium_orders'].config(text=f"{orders.get('medium_orders', 0):,.2f}")
        self.detail_labels['small_orders'].config(text=f"{orders.get('small_orders', 0):,.2f}")

    def _update_price_alert_list(self, stock_code: str, price_alerts: List[Dict]):
        """
        更新价格提醒列表
        :param stock_code: 股票代码
        :param price_alerts: 价格提醒列表
        """
        # 清空列表
        for item in self.price_alert_list.get_children():
            self.price_alert_list.delete(item)

        # 添加提醒到列表
        for i, alert in enumerate(price_alerts):
            condition = "高于" if alert.get('condition', '') == 'greater' else "低于"
            triggered = "是" if alert.get('triggered', False) else "否"

            self.price_alert_list.insert('', 'end', values=(
                f"{alert.get('price', 0):.2f}",
                condition,
                triggered
            ))

    def _update_time_alert_list(self, stock_code: str, time_alerts: List[Dict]):
        """
        更新时间提醒列表
        :param stock_code: 股票代码
        :param time_alerts: 时间提醒列表
        """
        # 清空列表
        for item in self.time_alert_list.get_children():
            self.time_alert_list.delete(item)

        # 添加提醒到列表
        for i, alert in enumerate(time_alerts):
            condition = "每日" if alert.get('condition', '') == 'daily' else "一次"
            triggered = "是" if alert.get('triggered', False) else "否"

            self.time_alert_list.insert('', 'end', values=(
                alert.get('time', ''),
                condition,
                triggered
            ))

    def _add_stock(self):
        """添加股票"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加股票")
        dialog.geometry("400x200")

        # 股票代码
        ttk.Label(dialog, text="股票代码:").grid(row=0, column=0, padx=5, pady=5)
        code_entry = ttk.Entry(dialog)
        code_entry.grid(row=0, column=1, padx=5, pady=5)

        # 股票名称
        ttk.Label(dialog, text="股票名称:").grid(row=1, column=0, padx=5, pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.grid(row=1, column=1, padx=5, pady=5)

        # 备注
        ttk.Label(dialog, text="备注:").grid(row=2, column=0, padx=5, pady=5)
        notes_text = tk.Text(dialog, height=5)
        notes_text.grid(row=2, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            code = code_entry.get().strip()
            name = name_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()

            if not code:
                messagebox.showerror("错误", "请输入股票代码")
                return

            # 添加股票
            if self.stock_manager.add_stock(code, name, notes=notes):
                messagebox.showinfo("成功", f"股票 {code} 添加成功")
                self._refresh_stock_list()
                dialog.destroy()
            else:
                messagebox.showerror("错误", f"股票 {code} 添加失败")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_stock(self):
        """删除股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 确认删除
        if messagebox.askyesno("确认", f"确定要删除股票 {code} 吗？"):
            if self.stock_manager.remove_stock(code):
                messagebox.showinfo("成功", f"股票 {code} 删除成功")
                self._refresh_stock_list()
            else:
                messagebox.showerror("错误", f"股票 {code} 删除失败")

    def _edit_stock(self):
        """编辑股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要编辑的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 获取股票信息
        stock_info = self.stock_manager.get_stock(code)
        if not stock_info:
            messagebox.showerror("错误", f"无法获取股票 {code} 的信息")
            return

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title(f"编辑股票 {code}")
        dialog.geometry("400x200")

        # 股票名称
        ttk.Label(dialog, text="股票名称:").grid(row=0, column=0, padx=5, pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.insert(0, stock_info.get('name', ''))
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        # 备注
        ttk.Label(dialog, text="备注:").grid(row=1, column=0, padx=5, pady=5)
        notes_text = tk.Text(dialog, height=5)
        notes_text.insert("1.0", stock_info.get('notes', ''))
        notes_text.grid(row=1, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            name = name_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()

            # 更新股票
            if self.stock_manager.update_stock(code, stock_name=name, notes=notes):
                messagebox.showinfo("成功", f"股票 {code} 更新成功")
                self._refresh_stock_list()
                dialog.destroy()
            else:
                messagebox.showerror("错误", f"股票 {code} 更新失败")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=2, column=0, columnspan=2, pady=10)

    def _add_price_alert(self):
        """添加价格提醒"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要添加提醒的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title(f"添加价格提醒 - {code}")
        dialog.geometry("300x150")

        # 价格
        ttk.Label(dialog, text="价格:").grid(row=0, column=0, padx=5, pady=5)
        price_entry = ttk.Entry(dialog)
        price_entry.grid(row=0, column=1, padx=5, pady=5)

        # 条件
        ttk.Label(dialog, text="条件:").grid(row=1, column=0, padx=5, pady=5)
        condition_var = tk.StringVar(value="greater")
        ttk.Radiobutton(dialog, text="高于", variable=condition_var, value="greater").grid(row=1, column=1, sticky=tk.W)
        ttk.Radiobutton(dialog, text="低于", variable=condition_var, value="less").grid(row=2, column=1, sticky=tk.W)

        # 确定按钮
        def on_ok():
            try:
                price = float(price_entry.get())
                condition = condition_var.get()

                # 添加价格提醒
                if self.stock_manager.add_price_alert(code, price, condition):
                    messagebox.showinfo("成功", f"价格提醒添加成功")
                    stock_info = self.stock_manager.get_stock(code)
                    self._update_price_alert_list(code, stock_info.get('price_alerts', []))
                    dialog.destroy()
                else:
                    messagebox.showerror("错误", f"价格提醒添加失败")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的价格")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_price_alert(self):
        """删除价格提醒"""
        selected_items = self.price_alert_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的提醒")
            return

        # 获取股票代码
        stock_items = self.stock_list.selection()
        if not stock_items:
            messagebox.showwarning("警告", "请先选择股票")
            return

        stock_item = stock_items[0]
        code = self.stock_list.item(stock_item)['values'][0]

        # 获取提醒索引
        alert_item = selected_items[0]
        alert_index = self.price_alert_list.index(alert_item)

        # 确认删除
        if messagebox.askyesno("确认", "确定要删除该价格提醒吗？"):
            if self.stock_manager.remove_price_alert(code, alert_index):
                messagebox.showinfo("成功", "价格提醒删除成功")
                stock_info = self.stock_manager.get_stock(code)
                self._update_price_alert_list(code, stock_info.get('price_alerts', []))
            else:
                messagebox.showerror("错误", "价格提醒删除失败")

    def _add_time_alert(self):
        """添加时间提醒"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要添加提醒的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title(f"添加时间提醒 - {code}")
        dialog.geometry("300x150")

        # 时间
        ttk.Label(dialog, text="时间 (HH:MM):").grid(row=0, column=0, padx=5, pady=5)
        time_entry = ttk.Entry(dialog)
        time_entry.grid(row=0, column=1, padx=5, pady=5)

        # 条件
        ttk.Label(dialog, text="条件:").grid(row=1, column=0, padx=5, pady=5)
        condition_var = tk.StringVar(value="daily")
        ttk.Radiobutton(dialog, text="每日", variable=condition_var, value="daily").grid(row=1, column=1, sticky=tk.W)
        ttk.Radiobutton(dialog, text="一次", variable=condition_var, value="once").grid(row=2, column=1, sticky=tk.W)

        # 确定按钮
        def on_ok():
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
                messagebox.showinfo("成功", f"时间提醒添加成功")
                stock_info = self.stock_manager.get_stock(code)
                self._update_time_alert_list(code, stock_info.get('time_alerts', []))
                dialog.destroy()
            else:
                messagebox.showerror("错误", f"时间提醒添加失败")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=3, column=0, columnspan=2, pady=10)

    def _remove_time_alert(self):
        """删除时间提醒"""
        selected_items = self.time_alert_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的提醒")
            return

        # 获取股票代码
        stock_items = self.stock_list.selection()
        if not stock_items:
            messagebox.showwarning("警告", "请先选择股票")
            return

        stock_item = stock_items[0]
        code = self.stock_list.item(stock_item)['values'][0]

        # 获取提醒索引
        alert_item = selected_items[0]
        alert_index = self.time_alert_list.index(alert_item)

        # 确认删除
        if messagebox.askyesno("确认", "确定要删除该时间提醒吗？"):
            if self.stock_manager.remove_time_alert(code, alert_index):
                messagebox.showinfo("成功", "时间提醒删除成功")
                stock_info = self.stock_manager.get_stock(code)
                self._update_time_alert_list(code, stock_info.get('time_alerts', []))
            else:
                messagebox.showerror("错误", "时间提醒删除失败")

    def _analyze_current_stock(self):
        """分析当前股票"""
        selected_items = self.stock_list.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要分析的股票")
            return

        item = selected_items[0]
        code = self.stock_list.item(item)['values'][0]

        # 获取分析结果
        analysis = self.monitor_service.get_stock_analysis(code)

        # 显示分析结果
        if analysis:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert("1.0", analysis)
        else:
            messagebox.showerror("错误", "获取股票分析失败")

    def _analyze_market(self):
        """分析市场"""
        # 获取分析结果
        analysis = self.monitor_service.get_market_summary()

        # 显示分析结果
        if analysis:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert("1.0", analysis)
        else:
            messagebox.showerror("错误", "获取市场分析失败")

    def _get_ai_recommendations(self):
        """获取AI推荐"""
        # 获取热门股票
        hot_stocks = self.stock_api.get_market_hot_stocks(10)

        # 获取AI推荐
        recommendations = self.ai_service.get_daily_recommendations(hot_stocks=hot_stocks)

        # 显示推荐结果
        if recommendations:
            self.ai_text.delete("1.0", tk.END)
            self.ai_text.insert("1.0", recommendations)
        else:
            messagebox.showerror("错误", "获取AI推荐失败")

    def _show_email_settings(self):
        """显示邮件设置对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("邮件设置")
        dialog.geometry("500x300")

        # SMTP服务器
        ttk.Label(dialog, text="SMTP服务器:").grid(row=0, column=0, padx=5, pady=5)
        smtp_server_entry = ttk.Entry(dialog)
        smtp_server_entry.insert(0, EMAIL_CONFIG.get('smtp_server', ''))
        smtp_server_entry.grid(row=0, column=1, padx=5, pady=5)

        # SMTP端口
        ttk.Label(dialog, text="SMTP端口:").grid(row=1, column=0, padx=5, pady=5)
        smtp_port_entry = ttk.Entry(dialog)
        smtp_port_entry.insert(0, str(EMAIL_CONFIG.get('smtp_port', 587)))
        smtp_port_entry.grid(row=1, column=1, padx=5, pady=5)

        # 发件人邮箱
        ttk.Label(dialog, text="发件人邮箱:").grid(row=2, column=0, padx=5, pady=5)
        sender_email_entry = ttk.Entry(dialog)
        sender_email_entry.insert(0, EMAIL_CONFIG.get('sender_email', ''))
        sender_email_entry.grid(row=2, column=1, padx=5, pady=5)

        # 发件人密码
        ttk.Label(dialog, text="发件人密码:").grid(row=3, column=0, padx=5, pady=5)
        sender_password_entry = ttk.Entry(dialog, show="*")
        sender_password_entry.insert(0, EMAIL_CONFIG.get('sender_password', ''))
        sender_password_entry.grid(row=3, column=1, padx=5, pady=5)

        # 收件人邮箱
        ttk.Label(dialog, text="收件人邮箱:").grid(row=4, column=0, padx=5, pady=5)
        receiver_email_entry = ttk.Entry(dialog)
        receiver_email_entry.insert(0, EMAIL_CONFIG.get('receiver_email', ''))
        receiver_email_entry.grid(row=4, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            try:
                # 更新配置
                EMAIL_CONFIG['smtp_server'] = smtp_server_entry.get().strip()
                EMAIL_CONFIG['smtp_port'] = int(smtp_port_entry.get().strip())
                EMAIL_CONFIG['sender_email'] = sender_email_entry.get().strip()
                EMAIL_CONFIG['sender_password'] = sender_password_entry.get().strip()
                EMAIL_CONFIG['receiver_email'] = receiver_email_entry.get().strip()

                # 更新邮件通知器
                self.email_notifier = EmailNotifier(
                    EMAIL_CONFIG.get('smtp_server', ''),
                    EMAIL_CONFIG.get('smtp_port', 587),
                    EMAIL_CONFIG.get('sender_email', ''),
                    EMAIL_CONFIG.get('sender_password', ''),
                    EMAIL_CONFIG.get('receiver_email', '')
                )

                messagebox.showinfo("成功", "邮件设置已更新")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"更新邮件设置失败: {str(e)}")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=5, column=0, columnspan=2, pady=10)

    def _show_monitor_settings(self):
        """显示监控设置对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("监控设置")
        dialog.geometry("400x200")

        # 监控开始时间
        ttk.Label(dialog, text="监控开始时间:").grid(row=0, column=0, padx=5, pady=5)
        start_time_entry = ttk.Entry(dialog)
        start_time_entry.insert(0, MONITOR_CONFIG.get('monitor_start_time', '09:00'))
        start_time_entry.grid(row=0, column=1, padx=5, pady=5)

        # 监控结束时间
        ttk.Label(dialog, text="监控结束时间:").grid(row=1, column=0, padx=5, pady=5)
        end_time_entry = ttk.Entry(dialog)
        end_time_entry.insert(0, MONITOR_CONFIG.get('monitor_end_time', '15:00'))
        end_time_entry.grid(row=1, column=1, padx=5, pady=5)

        # 每日报告时间
        ttk.Label(dialog, text="每日报告时间:").grid(row=2, column=0, padx=5, pady=5)
        report_time_entry = ttk.Entry(dialog)
        report_time_entry.insert(0, MONITOR_CONFIG.get('daily_report_time', '18:00'))
        report_time_entry.grid(row=2, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            try:
                # 验证时间格式
                start_time = start_time_entry.get().strip()
                end_time = end_time_entry.get().strip()
                report_time = report_time_entry.get().strip()

                datetime.strptime(start_time, '%H:%M')
                datetime.strptime(end_time, '%H:%M')
                datetime.strptime(report_time, '%H:%M')

                # 更新配置
                MONITOR_CONFIG['monitor_start_time'] = start_time
                MONITOR_CONFIG['monitor_end_time'] = end_time
                MONITOR_CONFIG['daily_report_time'] = report_time

                # 更新监控服务
                self.monitor_service.monitor_start_time = start_time
                self.monitor_service.monitor_end_time = end_time
                self.monitor_service.daily_report_time = report_time

                messagebox.showinfo("成功", "监控设置已更新")
                dialog.destroy()
            except ValueError:
                messagebox.showerror("错误", "请输入有效的时间格式 (HH:MM)")

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=3, column=0, columnspan=2, pady=10)

    def _show_ai_settings(self):
        """显示AI设置对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("AI设置")
        dialog.geometry("400x150")

        # API密钥
        ttk.Label(dialog, text="DeepSeek API密钥:").grid(row=0, column=0, padx=5, pady=5)
        api_key_entry = ttk.Entry(dialog, show="*")
        api_key_entry.insert(0, AI_PROMPTS.get('deepseek_api_key', ''))
        api_key_entry.grid(row=0, column=1, padx=5, pady=5)

        # API URL
        ttk.Label(dialog, text="DeepSeek API URL:").grid(row=1, column=0, padx=5, pady=5)
        api_url_entry = ttk.Entry(dialog)
        api_url_entry.insert(0, AI_PROMPTS.get('deepseek_api_url', 'https://api.deepseek.com/v1/chat/completions'))
        api_url_entry.grid(row=1, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            # 更新配置
            AI_PROMPTS['deepseek_api_key'] = api_key_entry.get().strip()
            AI_PROMPTS['deepseek_api_url'] = api_url_entry.get().strip()

            # 更新AI服务
            self.ai_service = DeepSeekService(
                AI_PROMPTS.get('deepseek_api_key', ''),
                AI_PROMPTS.get('deepseek_api_url', 'https://api.deepseek.com/v1/chat/completions')
            )

            messagebox.showinfo("成功", "AI设置已更新")
            dialog.destroy()

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=2, column=0, columnspan=2, pady=10)

    def _show_about(self):
        """显示关于对话框"""
        about_text = """
        股票盯盘软件

        版本: 1.0.0

        功能:
        - 实时监控股票价格
        - 价格和时间提醒
        - 每日股票报告
        - AI分析和推荐
        - 邮件通知

        作者: CodeGeeX
        """
        messagebox.showinfo("关于", about_text)

    def _on_exit(self):
        """退出程序"""
        # 停止监控服务
        self.monitor_service.stop()

        # 退出程序
        self.root.quit()
        self.root.destroy()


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

        # 显示分析中
        self.ai_text.delete("1.0", tk.END)
        self.ai_text.insert(tk.END, "正在分析中，请稍候...")

        # 在新线程中执行分析
        def analyze():
            analysis = self.monitor_service.get_stock_analysis(code)
            if analysis:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, analysis))
            else:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, "分析失败，请稍后再试"))

        threading.Thread(target=analyze, daemon=True).start()

    def _analyze_market(self):
        """分析市场"""
        # 显示分析中
        self.ai_text.delete("1.0", tk.END)
        self.ai_text.insert(tk.END, "正在分析市场，请稍候...")

        # 在新线程中执行分析
        def analyze():
            analysis = self.monitor_service.get_market_summary()
            if analysis:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, analysis))
            else:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, "市场分析失败，请稍后再试"))

        threading.Thread(target=analyze, daemon=True).start()

    def _get_ai_recommendations(self):
        """获取AI推荐"""
        # 显示获取中
        self.ai_text.delete("1.0", tk.END)
        self.ai_text.insert(tk.END, "正在获取AI推荐，请稍候...")

        # 在新线程中执行获取
        def get_recommendations():
            # 获取市场热门股票
            hot_stocks = self.stock_api.get_market_hot_stocks(10)

            # 获取AI推荐
            recommendations = self.ai_service.get_daily_recommendations(hot_stocks=hot_stocks)

            if recommendations:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, recommendations))
            else:
                self.root.after(0, lambda: self.ai_text.delete("1.0", tk.END))
                self.root.after(0, lambda: self.ai_text.insert(tk.END, "获取AI推荐失败，请稍后再试"))

        threading.Thread(target=get_recommendations, daemon=True).start()

    def _show_email_settings(self):
        """显示邮件设置"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("邮件设置")
        dialog.geometry("400x300")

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
            # 更新配置
            EMAIL_CONFIG['smtp_server'] = smtp_server_entry.get().strip()
            EMAIL_CONFIG['smtp_port'] = int(smtp_port_entry.get().strip())
            EMAIL_CONFIG['sender_email'] = sender_email_entry.get().strip()
            EMAIL_CONFIG['sender_password'] = sender_password_entry.get().strip()
            EMAIL_CONFIG['receiver_email'] = receiver_email_entry.get().strip()

            # 重新初始化邮件通知器
            self.email_notifier = EmailNotifier(
                EMAIL_CONFIG.get('smtp_server', ''),
                EMAIL_CONFIG.get('smtp_port', 587),
                EMAIL_CONFIG.get('sender_email', ''),
                EMAIL_CONFIG.get('sender_password', ''),
                EMAIL_CONFIG.get('receiver_email', '')
            )

            messagebox.showinfo("成功", "邮件设置已更新")
            dialog.destroy()

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=5, column=0, columnspan=2, pady=10)

    def _show_monitor_settings(self):
        """显示监控设置"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("监控设置")
        dialog.geometry="400x250"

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

        # 最小访问间隔
        ttk.Label(dialog, text="最小访问间隔(秒):").grid(row=3, column=0, padx=5, pady=5)
        min_interval_entry = ttk.Entry(dialog)
        min_interval_entry.insert(0, str(MONITOR_CONFIG.get('min_interval', 2)))
        min_interval_entry.grid(row=3, column=1, padx=5, pady=5)

        # 最大访问间隔
        ttk.Label(dialog, text="最大访问间隔(秒):").grid(row=4, column=0, padx=5, pady=5)
        max_interval_entry = ttk.Entry(dialog)
        max_interval_entry.insert(0, str(MONITOR_CONFIG.get('max_interval', 3)))
        max_interval_entry.grid(row=4, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            # 更新配置
            MONITOR_CONFIG['monitor_start_time'] = start_time_entry.get().strip()
            MONITOR_CONFIG['monitor_end_time'] = end_time_entry.get().strip()
            MONITOR_CONFIG['daily_report_time'] = report_time_entry.get().strip()
            MONITOR_CONFIG['min_interval'] = int(min_interval_entry.get().strip())
            MONITOR_CONFIG['max_interval'] = int(max_interval_entry.get().strip())

            # 更新监控服务配置
            self.monitor_service.monitor_start_time = MONITOR_CONFIG['monitor_start_time']
            self.monitor_service.monitor_end_time = MONITOR_CONFIG['monitor_end_time']
            self.monitor_service.daily_report_time = MONITOR_CONFIG['daily_report_time']
            self.stock_api.min_interval = MONITOR_CONFIG['min_interval']
            self.stock_api.max_interval = MONITOR_CONFIG['max_interval']

            messagebox.showinfo("成功", "监控设置已更新")
            dialog.destroy()

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=5, column=0, columnspan=2, pady=10)

    def _show_ai_settings(self):
        """显示AI设置"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("AI设置")
        dialog.geometry="400x200"

        # API密钥
        ttk.Label(dialog, text="DeepSeek API密钥:").grid(row=0, column=0, padx=5, pady=5)
        api_key_entry = ttk.Entry(dialog, show="*")
        api_key_entry.insert(0, AI_PROMPTS.get('deepseek_api_key', ''))
        api_key_entry.grid(row=0, column=1, padx=5, pady=5)

        # API URL
        ttk.Label(dialog, text="API URL:").grid(row=1, column=0, padx=5, pady=5)
        api_url_entry = ttk.Entry(dialog)
        api_url_entry.insert(0, AI_PROMPTS.get('deepseek_api_url', 'https://api.deepseek.com/v1/chat/completions'))
        api_url_entry.grid(row=1, column=1, padx=5, pady=5)

        # 确定按钮
        def on_ok():
            # 更新配置
            AI_PROMPTS['deepseek_api_key'] = api_key_entry.get().strip()
            AI_PROMPTS['deepseek_api_url'] = api_url_entry.get().strip()

            # 重新初始化AI服务
            self.ai_service = DeepSeekService(
                AI_PROMPTS.get('deepseek_api_key', ''),
                AI_PROMPTS.get('deepseek_api_url', 'https://api.deepseek.com/v1/chat/completions')
            )

            # 更新监控服务中的AI服务
            self.monitor_service.ai_service = self.ai_service

            messagebox.showinfo("成功", "AI设置已更新")
            dialog.destroy()

        ttk.Button(dialog, text="确定", command=on_ok).grid(row=2, column=0, columnspan=2, pady=10)

    def _show_about(self):
        """显示关于对话框"""
        about_text = """
        股票盯盘软件 v1.0

        功能：
        - 实时监控股票价格
        - 价格和时间提醒
        - 邮件通知
        - AI分析和推荐
        - 每日综合报告

        作者：CodeGeeX
        """
        messagebox.showinfo("关于", about_text)

    def _on_exit(self):
        """退出程序"""
        # 停止监控服务
        self.monitor_service.stop()

        # 退出程序
        self.root.quit()
        self.root.destroy()

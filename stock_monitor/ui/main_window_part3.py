
w=0, column=1, padx=5, pady=5)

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
        dialog.geometry="400x150"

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


# 这是一个临时文件，包含修复后的 _refresh_stock_data 方法
# 请将此方法复制到 main_window.py 文件中，替换原有的 _refresh_stock_data 方法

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
                    # 在主线程中更新日志 - 使用函数避免lambda闭包问题
                    def log_success():
                        self._log(f"股票 {code} 数据获取成功: 价格 {stock_data.get('current', 0):.2f}", 'success')
                    self.root.after(0, log_success)
                else:
                    # 在主线程中更新日志 - 使用函数避免lambda闭包问题
                    def log_error():
                        self._log(f"股票 {code} 数据获取失败", 'error')
                    self.root.after(0, log_error)

            # 在主线程中更新UI - 使用函数避免lambda闭包问题
            def update_ui():
                self._update_stock_list(stock_data_list)
                self._log(f"刷新完成，共获取 {len(stock_data_list)} 只股票数据", 'info')
                # 重新启用刷新按钮
                self.refresh_button.config(state=tk.NORMAL)
            self.root.after(0, update_ui)

        threading.Thread(target=load_data, daemon=True).start()

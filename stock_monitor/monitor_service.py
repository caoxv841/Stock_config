
import threading
import time
import schedule
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
import random

from stock_manager import StockManager
from stock_api import StockAPI
from email_notifier import EmailNotifier
from ai_service import DeepSeekService
from config import EMAIL_CONFIG, MONITOR_CONFIG, AI_PROMPTS

class MonitorService:
    def __init__(self, stock_manager: StockManager, stock_api: StockAPI, 
                 email_notifier: EmailNotifier, ai_service: DeepSeekService):
        """
        初始化监控服务
        :param stock_manager: 股票管理器
        :param stock_api: 股票API
        :param email_notifier: 邮件通知器
        :param ai_service: AI服务
        """
        self.stock_manager = stock_manager
        self.stock_api = stock_api
        self.email_notifier = email_notifier
        self.ai_service = ai_service

        self.is_running = False
        self.monitor_thread = None
        self.last_daily_report_date = None

        # 回调函数
        self.on_stock_data_updated = None  # 股票数据更新回调
        self.on_alert_triggered = None  # 提醒触发回调
        self.on_daily_report_sent = None  # 每日报告发送回调

        # 设置监控时间
        self.monitor_start_time = MONITOR_CONFIG.get('monitor_start_time', '09:00')
        self.monitor_end_time = MONITOR_CONFIG.get('monitor_end_time', '15:00')
        self.daily_report_time = MONITOR_CONFIG.get('daily_report_time', '18:00')

        # 设置访问间隔
        self.min_interval = MONITOR_CONFIG.get('min_interval', 2)
        self.max_interval = MONITOR_CONFIG.get('max_interval', 3)

        # 设置每日报告
        self.daily_report_job = schedule.every().day.at(self.daily_report_time).do(self.send_daily_report)

        # 设置每日提醒重置
        schedule.every().day.at('00:00').do(self.stock_manager.reset_daily_alerts)

    def start(self):
        """启动监控服务"""
        if self.is_running:
            print("监控服务已在运行中")
            return

        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("监控服务已启动")

    def stop(self):
        """停止监控服务"""
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        print("监控服务已停止")

    def update_monitor_config(self, monitor_start_time: str, monitor_end_time: str, 
                             daily_report_time: str, min_interval: int, max_interval: int):
        """
        更新监控配置
        :param monitor_start_time: 监控开始时间
        :param monitor_end_time: 监控结束时间
        :param daily_report_time: 每日报告时间
        :param min_interval: 最小访问间隔
        :param max_interval: 最大访问间隔
        """
        # 更新监控时间
        self.monitor_start_time = monitor_start_time
        self.monitor_end_time = monitor_end_time
        self.daily_report_time = daily_report_time

        # 更新访问间隔
        self.min_interval = min_interval
        self.max_interval = max_interval

        # 更新每日报告时间
        if hasattr(self, 'daily_report_job'):
            schedule.cancel_job(self.daily_report_job)
        self.daily_report_job = schedule.every().day.at(self.daily_report_time).do(self.send_daily_report)

        print(f"监控配置已更新: {monitor_start_time} - {monitor_end_time}, 每日报告时间: {daily_report_time}")

    def _monitor_loop(self):
        """监控循环"""
        while self.is_running:
            try:
                # 检查是否在监控时间内
                now = datetime.now()
                current_time = now.strftime('%H:%M')

                if self.monitor_start_time <= current_time <= self.monitor_end_time:
                    # 获取所有股票代码
                    stock_codes = self.stock_manager.get_stock_codes()

                    if stock_codes:
                        # 获取股票数据
                        stock_data_list = []
                        for code in stock_codes:
                            # 确保股票代码是字符串并补齐6位
                            code = str(code).zfill(6)
                            # 获取股票基础数据
                            stock_data = self.stock_api.get_stock_data(code)
                            if stock_data:
                                stock_data_list.append(stock_data)

                                # 检查提醒
                                self._check_alerts(code, stock_data)

                        # 调用回调函数
                        if self.on_stock_data_updated and stock_data_list:
                            self.on_stock_data_updated(stock_data_list)

                # 执行定时任务（包括每日报告）
                schedule.run_pending()

                # 等待一段时间（使用配置的间隔）
                sleep_time = random.uniform(self.min_interval, self.max_interval)
                time.sleep(sleep_time)

            except Exception as e:
                print(f"监控循环出错: {e}")
                time.sleep(5)

    def _check_alerts(self, stock_code: str, stock_data: Dict):
        """
        检查股票提醒
        :param stock_code: 股票代码
        :param stock_data: 股票数据
        """
        stock_info = self.stock_manager.get_stock(stock_code)
        if not stock_info:
            return

        stock_name = stock_info.get('name', stock_code)
        current_price = stock_data.get('current', 0)
        current_time = datetime.now().strftime('%H:%M')
        current_date = datetime.now().strftime('%Y-%m-%d')

        # 检查价格提醒
        for i, alert in enumerate(stock_info.get('price_alerts', [])):
            if alert.get('triggered', False):
                continue

            alert_price = alert.get('price', 0)
            alert_condition = alert.get('condition', 'greater')

            triggered = False
            if alert_condition == 'greater' and current_price >= alert_price:
                triggered = True
            elif alert_condition == 'less' and current_price <= alert_price:
                triggered = True

            if triggered:
                # 发送邮件提醒
                self.email_notifier.send_stock_alert(
                    stock_code, stock_name, current_price, 'price', alert_price
                )

                # 标记提醒已触发
                self.stock_manager.mark_alert_triggered(stock_code, 'price', i)

                # 调用回调函数
                if self.on_alert_triggered:
                    self.on_alert_triggered(stock_code, 'price', alert)

        # 检查时间提醒
        for i, alert in enumerate(stock_info.get('time_alerts', [])):
            if alert.get('triggered', False):
                continue

            alert_time = alert.get('time', '')
            alert_condition = alert.get('condition', 'daily')

            triggered = False
            if alert_time == current_time:
                if alert_condition == 'daily':
                    triggered = True
                elif alert_condition == 'once' and alert.get('triggered_date', '') != current_date:
                    triggered = True

            if triggered:
                # 发送邮件提醒
                self.email_notifier.send_stock_alert(
                    stock_code, stock_name, current_price, 'time', alert_time
                )

                # 标记提醒已触发
                self.stock_manager.mark_alert_triggered(stock_code, 'time', i)
                if alert_condition == 'once':
                    # 更新触发日期
                    stock_info['time_alerts'][i]['triggered_date'] = current_date
                    self.stock_manager._save_data()

                # 调用回调函数
                if self.on_alert_triggered:
                    self.on_alert_triggered(stock_code, 'time', alert)

    def send_daily_report(self):
        """发送每日报告"""
        try:
            print(f"开始生成每日报告: {datetime.now()}")
            print(f"当前时间: {datetime.now().strftime('%H:%M')}")
            print(f"每日报告时间: {self.daily_report_time}")

            # 获取所有股票代码
            stock_codes = self.stock_manager.get_stock_codes()

            if not stock_codes:
                print("没有股票数据，跳过每日报告")
                return

            # 获取股票数据
            stock_data_list = []
            for code in stock_codes:
                stock_data = self.stock_api.get_stock_data(code)
                if stock_data:
                    # 获取股票额外数据
                    stock_data['volume_ratio'] = self.stock_api.get_stock_volume_ratio(code)
                    stock_data['orders'] = self.stock_api.get_stock_orders(code)
                    stock_data['news'] = self.stock_api.get_stock_news(code)

                    stock_data_list.append(stock_data)

            if not stock_data_list:
                print("未能获取股票数据，跳过每日报告")
                return

            # 获取市场热门股票
            hot_stocks = self.stock_api.get_market_hot_stocks(10)

            # 获取AI推荐
            print("正在获取AI推荐...")
            ai_recommendations = self.ai_service.get_daily_recommendations(hot_stocks=hot_stocks)
            print(f"AI推荐结果: {ai_recommendations}")

            # 收集所有新闻
            all_news = []
            for stock_data in stock_data_list:
                if 'news' in stock_data and stock_data['news']:
                    all_news.extend(stock_data['news'])

            # 发送邮件报告
            print("正在发送邮件报告...")
            success = self.email_notifier.send_daily_report(
                stock_data_list, 
                ai_recommendations if ai_recommendations else [],  # 如果AI推荐获取失败，传递空列表
                all_news[:10]  # 只取前10条新闻
            )
            print(f"邮件发送结果: {success}")

            if success:
                print(f"每日报告发送成功: {datetime.now()}")
                self.last_daily_report_date = datetime.now().strftime('%Y-%m-%d')

                # 调用回调函数
                if self.on_daily_report_sent:
                    self.on_daily_report_sent(stock_data_list, ai_recommendations)
            else:
                print(f"每日报告发送失败: {datetime.now()}")

        except Exception as e:
            print(f"发送每日报告出错: {e}")

    def get_stock_analysis(self, stock_code: str) -> Optional[str]:
        """
        获取股票分析
        :param stock_code: 股票代码
        :return: 分析结果
        """
        # 获取股票数据
        stock_data = self.stock_api.get_stock_data(stock_code)
        if not stock_data:
            return None

        # 获取额外数据
        additional_info = {
            'volume_ratio': self.stock_api.get_stock_volume_ratio(stock_code),
            'orders': self.stock_api.get_stock_orders(stock_code),
            'news': self.stock_api.get_stock_news(stock_code)
        }

        # 调用AI分析
        return self.ai_service.analyze_stock(stock_data, additional_info)

    def get_market_summary(self) -> Optional[str]:
        """
        获取市场综合分析
        :return: 市场分析结果
        """
        # 获取所有股票数据
        stock_codes = self.stock_manager.get_stock_codes()
        if not stock_codes:
            return None

        stock_data_list = []
        for code in stock_codes:
            stock_data = self.stock_api.get_stock_data(code)
            if stock_data:
                stock_data_list.append(stock_data)

        if not stock_data_list:
            return None

        # 调用AI分析
        return self.ai_service.analyze_market(stock_data_list)
        return self.ai_service.get_market_summary(stock_data_list)


import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Dict, List
import os
from datetime import datetime
import pandas as pd

class EmailNotifier:
    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str, sender_password: str, receiver_email: str):
        """
        初始化邮件通知器
        :param smtp_server: SMTP服务器地址
        :param smtp_port: SMTP端口
        :param sender_email: 发件人邮箱
        :param sender_password: 发件人邮箱密码或授权码
        :param receiver_email: 收件人邮箱
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.receiver_email = receiver_email

    def send_email(self, subject: str, content: str, html_content: bool = False, attachments: List[str] = None):
        """
        发送邮件
        :param subject: 邮件主题
        :param content: 邮件内容
        :param html_content: 是否为HTML格式
        :param attachments: 附件路径列表
        :return: 是否发送成功
        """
        try:
            # 创建邮件对象
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.receiver_email
            msg['Subject'] = subject

            # 添加邮件正文
            msg.attach(MIMEText(content, 'html' if html_content else 'plain', 'utf-8'))

            # 添加附件
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            part = MIMEApplication(f.read())
                            part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(file_path))
                            msg.attach(part)

            # 连接SMTP服务器并发送邮件
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=10) as server:
                server.set_debuglevel(1)  # 开启调试模式
                print(f"正在连接SMTP服务器: {self.smtp_server}:{self.smtp_port}")
                print(f"尝试登录: {self.sender_email}")
                server.login(self.sender_email, self.sender_password)
                print("登录成功，正在发送邮件...")
                server.send_message(msg)
                print("邮件发送成功！")

            return True
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False

    def send_stock_alert(self, stock_code: str, stock_name: str, current_price: float, alert_type: str, alert_value: float):
        """
        发送股票价格/时间提醒
        :param stock_code: 股票代码
        :param stock_name: 股票名称
        :param current_price: 当前价格
        :param alert_type: 提醒类型 ('price' 或 'time')
        :param alert_value: 提醒值 (价格或时间)
        :return: 是否发送成功
        """
        subject = f"股票提醒: {stock_name} ({stock_code})"

        if alert_type == 'price':
            content = f"""
            <html>
            <body>
                <h2>价格提醒</h2>
                <p>股票 <b>{stock_name} ({stock_code})</b> 当前价格已达到 {current_price} 元</p>
                <p>提醒价格: {alert_value} 元</p>
                <p>时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </body>
            </html>
            """
        elif alert_type == 'time':
            content = f"""
            <html>
            <body>
                <h2>定时提醒</h2>
                <p>股票 <b>{stock_name} ({stock_code})</b> 在 {alert_value} 的价格为 {current_price} 元</p>
                <p>时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </body>
            </html>
            """
        else:
            return False

        return self.send_email(subject, content, html_content=True)

    def send_daily_report(self, stock_data_list: List[Dict], ai_recommendations: List[Dict], hot_news: List[Dict]):
        """
        发送每日股票综合报告
        :param stock_data_list: 股票数据列表
        :param ai_recommendations: AI推荐列表，每个元素包含股票名称、代码、开盘价、收盘价、最高价、成交量和推荐原因
        :param hot_news: 热门新闻列表
        :return: 是否发送成功
        """
        subject = f'每日股票报告 - {datetime.now().strftime("%Y-%m-%d")}'

        # 创建股票数据表格
        stock_table = self._create_stock_table(stock_data_list)

        # 创建新闻列表
        news_html = self._create_news_list(hot_news)

        # 创建AI推荐表格
        ai_table = self._create_ai_recommendation_table(ai_recommendations)

        # 组合邮件内容
        content = f"""
        <html>
        <head>
            <style>
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    font-family: Arial, sans-serif;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: center;
                }}
                th {{
                    background-color: #f2f2f2;
                    font-weight: bold;
                }}
                tr:nth-child(even) {{
                    background-color: #f9f9f9;
                }}
                .positive {{
                    color: red;
                }}
                .negative {{
                    color: green;
                }}
                .reason {{
                    text-align: left;
                }}
            </style>
        </head>
        <body>
            <h2>每日股票报告 - {datetime.now().strftime("%Y-%m-%d")}</h2>

            <h3>一、股票数据汇总</h3>
            {stock_table}

            <h3>二、AI推荐股票</h3>
            {ai_table}

            <h3>三、市场热点新闻</h3>
            {news_html}

            <p style="font-size: 12px; color: gray;">报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </body>
        </html>
        """

        return self.send_email(subject, content, html_content=True)

    def _create_stock_table(self, stock_data_list: List[Dict]) -> str:
        """
        创建股票数据表格HTML
        :param stock_data_list: 股票数据列表
        :return: 表格HTML字符串
        """
        if not stock_data_list:
            return "<p>暂无股票数据</p>"

        table_html = """
        <table>
            <thead>
                <tr>
                    <th>代码</th>
                    <th>名称</th>
                    <th>开盘价</th>
                    <th>收盘价</th>
                    <th>当前价</th>
                    <th>最高价</th>
                    <th>最低价</th>
                    <th>成交量</th>
                    <th>成交额</th>
                    <th>量比</th>
                </tr>
            </thead>
            <tbody>
        """

        for stock in stock_data_list:
            # 计算涨跌
            change = stock.get('current', 0) - stock.get('close', 0)
            change_percent = (change / stock.get('close', 1)) * 100 if stock.get('close', 0) > 0 else 0

            # 设置涨跌颜色
            color_class = 'positive' if change >= 0 else 'negative'
            change_str = f'<span class="{color_class}">{change:.2f} ({change_percent:.2f}%)</span>'

            table_html += f"""
            <tr>
                <td>{stock.get('code', '')}</td>
                <td>{stock.get('name', '')}</td>
                <td>{stock.get('open', 0):.2f}</td>
                <td>{stock.get('close', 0):.2f}</td>
                <td>{stock.get('current', 0):.2f} {change_str}</td>
                <td>{stock.get('high', 0):.2f}</td>
                <td>{stock.get('low', 0):.2f}</td>
                <td>{stock.get('volume', 0):,}</td>
                <td>{stock.get('amount', 0):,.2f}</td>
                <td>{stock.get('volume_ratio', 0):.2f}</td>
            </tr>
            """

        table_html += """
            </tbody>
        </table>
        """

        return table_html

    def _create_news_list(self, news_list: List[Dict]) -> str:
        """
        创建新闻列表HTML
        :param news_list: 新闻列表
        :return: 新闻列表HTML字符串
        """
        if not news_list:
            return "<p>暂无新闻</p>"

        news_html = "<ul>"
        for news in news_list:
            news_html += f"""
            <li>
                <a href="{news.get('url', '')}" target="_blank">{news.get('title', '')}</a>
                <span style="font-size: 12px; color: gray;">({news.get('time', '')})</span>
            </li>
            """
        news_html += "</ul>"
        return news_html

    def send_stock_table(self, stock_data_list: List[Dict]):
        """
        发送股票数据表格（用于调试）
        :param stock_data_list: 股票数据列表
        :return: 是否发送成功
        """
        subject = f"股票数据表格 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        # 创建股票数据表格
        stock_table = self._create_stock_table(stock_data_list)

        # 组合邮件内容
        content = f"""
        <html>
        <head>
            <style>
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    font-family: Arial, sans-serif;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: center;
                }}
                th {{
                    background-color: #f2f2f2;
                    font-weight: bold;
                }}
                tr:nth-child(even) {{
                    background-color: #f9f9f9;
                }}
                .positive {{
                    color: red;
                }}
                .negative {{
                    color: green;
                }}
            </style>
        </head>
        <body>
            <h2>股票数据表格</h2>
            {stock_table}
            <p style="font-size: 12px; color: gray;">报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </body>
        </html>
        """

        return self.send_email(subject, content, html_content=True)

    def send_buy_signal(self, stock_code: str, stock_name: str, current_price: float, reason: str = ""):
        """
        发送买入信号
        :param stock_code: 股票代码
        :param stock_name: 股票名称
        :param current_price: 当前价格
        :param reason: 买入原因
        :return: 是否发送成功
        """
        subject = f"【买入信号】{stock_name} ({stock_code})"

        content = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                }}
                .signal-box {{
                    background-color: #fff3cd;
                    border: 2px solid #ffc107;
                    border-radius: 5px;
                    padding: 20px;
                    margin: 20px 0;
                }}
                .price {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #dc3545;
                }}
            </style>
        </head>
        <body>
            <h1 style="color: #dc3545;">买入信号</h1>
            <div class="signal-box">
                <h2>{stock_name} ({stock_code})</h2>
                <p>当前价格: <span class="price">{current_price:.2f} 元</span></p>
                {f'<p>买入原因: {reason}</p>' if reason else ''}
            </div>
            <p style="font-size: 12px; color: gray;">信号生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </body>
        </html>
        """

        return self.send_email(subject, content, html_content=True)

    def send_sell_signal(self, stock_code: str, stock_name: str, current_price: float, reason: str = ""):
        """
        发送卖出信号
        :param stock_code: 股票代码
        :param stock_name: 股票名称
        :param current_price: 当前价格
        :param reason: 卖出原因
        :return: 是否发送成功
        """
        subject = f"【卖出信号】{stock_name} ({stock_code})"

        content = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                }}
                .signal-box {{
                    background-color: #d4edda;
                    border: 2px solid #28a745;
                    border-radius: 5px;
                    padding: 20px;
                    margin: 20px 0;
                }}
                .price {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #28a745;
                }}
            </style>
        </head>
        <body>
            <h1 style="color: #28a745;">卖出信号</h1>
            <div class="signal-box">
                <h2>{stock_name} ({stock_code})</h2>
                <p>当前价格: <span class="price">{current_price:.2f} 元</span></p>
                {f'<p>卖出原因: {reason}</p>' if reason else ''}
            </div>
            <p style="font-size: 12px; color: gray;">信号生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </body>
        </html>
        """

        return self.send_email(subject, content, html_content=True)

    def _create_ai_recommendation_table(self, recommendations: List[Dict]) -> str:
        """
        创建AI推荐股票表格HTML
        :param recommendations: 推荐股票列表
        :return: 表格HTML字符串
        """
        if not recommendations:
            return "<p>暂无AI推荐</p>"

        table_html = """
        <table>
            <thead>
                <tr>
                    <th>股票名称</th>
                    <th>股票代码</th>
                    <th>今日开盘价</th>
                    <th>今日收盘价</th>
                    <th>今日最高价</th>
                    <th>成交量</th>
                    <th>推荐原因</th>
                </tr>
            </thead>
            <tbody>
        """

        for stock in recommendations:
            table_html += f"""
            <tr>
                <td>{stock.get('name', '')}</td>
                <td>{stock.get('code', '')}</td>
                <td>{stock.get('open', 0):.2f}</td>
                <td>{stock.get('close', 0):.2f}</td>
                <td>{stock.get('high', 0):.2f}</td>
                <td>{stock.get('volume', 0):,}</td>
                <td class="reason">{stock.get('reason', '')}</td>
            </tr>
            """

        table_html += """
            </tbody>
        </table>
        """

        return table_html


import json
import os
from typing import Dict, List, Optional
from datetime import datetime
from path_utils import get_data_path, ensure_dir_exists

class StockManager:
    def __init__(self, data_file: str = "stock_data.json"):
        """
        初始化股票管理器
        :param data_file: 数据文件路径
        """
        # 使用绝对路径处理数据文件
        self.data_file = get_data_path(data_file)
        # 确保目录存在
        ensure_dir_exists(self.data_file)
        self.stocks = self._load_data()

    def _load_data(self) -> Dict:
        """
        从文件加载数据
        :return: 股票数据字典
        """
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 确保所有股票代码都是字符串
                    return {str(code): info for code, info in data.items()}
            return {}
        except Exception as e:
            print(f"加载数据失败: {e}")
            return {}

    def _save_data(self):
        """
        保存数据到文件
        """
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                # 确保股票代码作为字符串保存
                data = {str(code): info for code, info in self.stocks.items()}
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")

    def add_stock(self, stock_code: str, stock_name: str = "", price_alerts: List[Dict] = None, 
                  time_alerts: List[Dict] = None, notes: str = "") -> bool:
        """
        添加股票
        :param stock_code: 股票代码
        :param stock_name: 股票名称
        :param price_alerts: 价格提醒列表 [{'price': 10.0, 'condition': 'greater'}, ...]
        :param time_alerts: 时间提醒列表 [{'time': '09:30', 'condition': 'daily'}, ...]
        :param notes: 备注
        :return: 是否添加成功
        """
        # 确保股票代码是字符串
        stock_code = str(stock_code).zfill(6)  # 补齐6位，保留前导零

        if stock_code in self.stocks:
            print(f"股票 {stock_code} 已存在")
            return False

        self.stocks[stock_code] = {
            'name': stock_name,
            'price_alerts': price_alerts if price_alerts else [],
            'time_alerts': time_alerts if time_alerts else [],
            'notes': notes,
            'added_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        self._save_data()
        return True

    def remove_stock(self, stock_code: str) -> bool:
        """
        删除股票
        :param stock_code: 股票代码
        :return: 是否删除成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        del self.stocks[stock_code]
        self._save_data()
        return True

    def update_stock(self, stock_code: str, stock_name: str = None, price_alerts: List[Dict] = None, 
                     time_alerts: List[Dict] = None, notes: str = None) -> bool:
        """
        更新股票信息
        :param stock_code: 股票代码
        :param stock_name: 股票名称
        :param price_alerts: 价格提醒列表
        :param time_alerts: 时间提醒列表
        :param notes: 备注
        :return: 是否更新成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        if stock_name is not None:
            self.stocks[stock_code]['name'] = stock_name

        if price_alerts is not None:
            self.stocks[stock_code]['price_alerts'] = price_alerts

        if time_alerts is not None:
            self.stocks[stock_code]['time_alerts'] = time_alerts

        if notes is not None:
            self.stocks[stock_code]['notes'] = notes

        self.stocks[stock_code]['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        self._save_data()
        return True

    def add_price_alert(self, stock_code: str, price: float, condition: str = "greater") -> bool:
        """
        添加价格提醒
        :param stock_code: 股票代码
        :param price: 价格
        :param condition: 条件 ('greater' 或 'less')
        :return: 是否添加成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        self.stocks[stock_code]['price_alerts'].append({
            'price': price,
            'condition': condition,
            'created_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'triggered': False
        })

        self.stocks[stock_code]['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self._save_data()
        return True

    def remove_price_alert(self, stock_code: str, alert_index: int) -> bool:
        """
        删除价格提醒
        :param stock_code: 股票代码
        :param alert_index: 提醒索引
        :return: 是否删除成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        if alert_index < 0 or alert_index >= len(self.stocks[stock_code]['price_alerts']):
            print(f"提醒索引 {alert_index} 无效")
            return False

        self.stocks[stock_code]['price_alerts'].pop(alert_index)
        self.stocks[stock_code]['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self._save_data()
        return True

    def add_time_alert(self, stock_code: str, time: str, condition: str = "daily") -> bool:
        """
        添加时间提醒
        :param stock_code: 股票代码
        :param time: 时间 (格式: 'HH:MM')
        :param condition: 条件 ('daily', 'once')
        :return: 是否添加成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        self.stocks[stock_code]['time_alerts'].append({
            'time': time,
            'condition': condition,
            'created_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'triggered': False
        })

        self.stocks[stock_code]['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self._save_data()
        return True

    def remove_time_alert(self, stock_code: str, alert_index: int) -> bool:
        """
        删除时间提醒
        :param stock_code: 股票代码
        :param alert_index: 提醒索引
        :return: 是否删除成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            print(f"股票 {stock_code} 不存在")
            return False

        if alert_index < 0 or alert_index >= len(self.stocks[stock_code]['time_alerts']):
            print(f"提醒索引 {alert_index} 无效")
            return False

        self.stocks[stock_code]['time_alerts'].pop(alert_index)
        self.stocks[stock_code]['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self._save_data()
        return True

    def get_stock(self, stock_code: str) -> Optional[Dict]:
        """
        获取股票信息
        :param stock_code: 股票代码
        :return: 股票信息
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)
        return self.stocks.get(stock_code, None)

    def get_all_stocks(self) -> Dict:
        """
        获取所有股票
        :return: 所有股票信息
        """
        return self.stocks

    def get_stock_codes(self) -> List[str]:
        """
        获取所有股票代码
        :return: 股票代码列表
        """
        return [str(code) for code in self.stocks.keys()]

    def mark_alert_triggered(self, stock_code: str, alert_type: str, alert_index: int) -> bool:
        """
        标记提醒已触发
        :param stock_code: 股票提醒
        :param alert_type: 提醒类型 ('price' 或 'time')
        :param alert_index: 提醒索引
        :return: 是否标记成功
        """
        # 确保股票代码是字符串并补齐6位
        stock_code = str(stock_code).zfill(6)

        if stock_code not in self.stocks:
            return False

        if alert_type == 'price':
            if alert_index < 0 or alert_index >= len(self.stocks[stock_code]['price_alerts']):
                return False
            self.stocks[stock_code]['price_alerts'][alert_index]['triggered'] = True
        elif alert_type == 'time':
            if alert_index < 0 or alert_index >= len(self.stocks[stock_code]['time_alerts']):
                return False
            self.stocks[stock_code]['time_alerts'][alert_index]['triggered'] = True
        else:
            return False

        self._save_data()
        return True

    def reset_daily_alerts(self):
        """
        重置每日提醒
        """
        for stock_code in self.stocks:
            # 重置时间提醒
            for alert in self.stocks[stock_code]['time_alerts']:
                if alert['condition'] == 'daily':
                    alert['triggered'] = False

            # 重置价格提醒
            for alert in self.stocks[stock_code]['price_alerts']:
                alert['triggered'] = False

        self._save_data()

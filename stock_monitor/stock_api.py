
import requests
import random
import time
from datetime import datetime
import json
from typing import Dict, List, Optional

class StockAPI:
    def __init__(self):
        self.session = requests.Session()
        self.last_request_time = 0
        self.min_interval = 2  # 最小间隔2秒
        self.max_interval = 3  # 最大间隔3秒
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def _wait_for_interval(self):
        """等待随机间隔时间，避免被风控"""
        current_time = time.time()
        elapsed = current_time - self.last_request_time
        if elapsed < self.min_interval:
            sleep_time = random.uniform(self.min_interval - elapsed, self.max_interval - elapsed)
            time.sleep(sleep_time)
        else:
            time.sleep(random.uniform(self.min_interval, self.max_interval))
        self.last_request_time = time.time()

    def get_stock_data(self, stock_code: str) -> Dict:
        """
        获取单只股票的实时数据
        :param stock_code: 股票代码，如 '000001' 或 '600000'
        :return: 包含股票数据的字典
        """
        self._wait_for_interval()

        # 格式化股票代码，添加市场前缀
        formatted_code = self._format_stock_code(stock_code)
        print(f"原始代码: {stock_code}, 格式化后: {formatted_code}")

        # 使用腾讯财经API
        url = f"http://qt.gtimg.cn/q={formatted_code}"
        print(f"请求URL: {url}")

        try:
            response = self.session.get(url, timeout=10)
            print(f"响应状态码: {response.status_code}")
            response.encoding = 'gbk'
            data_text = response.text.strip()
            print(f"响应数据: {data_text[:200]}")

            if not data_text or '~' not in data_text:
                print(f"数据格式错误: {data_text[:100]}")
                return None

            # 解析数据，腾讯返回格式: v_sh600000="1,中国石化,4.53,4.54,4.55,4.56,4.52,4.53,4.54,4.55,..."
            # 提取数据部分
            if '="' in data_text:
                data_str = data_text.split('="')[1].split('";')[0]
                data_list = data_str.split('~')

                if len(data_list) < 30:
                    print(f"数据长度不足: {len(data_list)}")
                    return None

                stock_data = {
                    'code': formatted_code.replace('sh', '').replace('sz', ''),  # 移除市场前缀，保留6位代码
                    'name': data_list[1],
                    'open': float(data_list[5]) if len(data_list) > 5 and data_list[5] else 0,
                    'pre_close': float(data_list[4]) if len(data_list) > 4 and data_list[4] else 0,  # 昨收价
                    'close': float(data_list[3]) if len(data_list) > 3 and data_list[3] else 0,  # 当前价
                    'current': float(data_list[3]) if len(data_list) > 3 and data_list[3] else 0,  # 当前价
                    'high': float(data_list[33]) if len(data_list) > 33 and data_list[33] else 0,
                    'low': float(data_list[34]) if len(data_list) > 34 and data_list[34] else 0,
                    'volume': int(float(data_list[36])) if len(data_list) > 36 and data_list[36] else 0,  # 成交量(手)
                    'amount': float(data_list[37]) if len(data_list) > 37 and data_list[37] else 0,  # 成交额(元)
                    'date': data_list[30] if len(data_list) > 30 else datetime.now().strftime('%Y-%m-%d'),
                    'time': data_list[31] if len(data_list) > 31 else datetime.now().strftime('%H:%M:%S'),
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }

                return stock_data
            else:
                print(f"数据格式错误: 未找到数据部分")
                return None

        except Exception as e:
            print(f"获取股票数据失败: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _format_stock_code(self, stock_code) -> str:
        """
        格式化股票代码，添加市场前缀
        :param stock_code: 股票代码（可以是字符串或整数）
        :return: 格式化后的股票代码
        """
        # 转换为字符串
        code = str(stock_code)

        # 移除可能存在的后缀
        code = code.replace('.SZ', '').replace('.SH', '').replace('.sz', '').replace('.sh', '')

        # 补齐6位，保留前导零
        code = code.zfill(6)

        # 根据代码添加市场前缀
        if code.startswith('6'):
            return f"sh{code}"
        elif code.startswith('0') or code.startswith('3'):
            return f"sz{code}"
        else:
            # 默认为深圳
            return f"sz{code}"

    def get_multiple_stocks(self, stock_codes: List[str]) -> List[Dict]:
        """
        批量获取多只股票的数据
        :param stock_codes: 股票代码列表
        :return: 股票数据列表
        """
        results = []
        for code in stock_codes:
            data = self.get_stock_data(code)
            if data:
                results.append(data)
        return results

    def get_stock_news(self, stock_code: str, count: int = 5) -> List[Dict]:
        """
        获取股票相关新闻
        :param stock_code: 股票代码
        :param count: 获取新闻数量
        :return: 新闻列表
        """
        self._wait_for_interval()

        # 使用东方财富新闻API
        url = f"http://searchapi.eastmoney.com/api/suggest/get"
        params = {
            'input': stock_code,
            'type': '14',
            'token': 'D43BF722C8E33BDC9069D9EE66803D7C'
        }

        try:
            response = self.session.get(url, params=params)
            result = response.json()

            if result and 'data' in result:
                news_list = []
                for item in result['data'][:count]:
                    news_list.append({
                        'title': item.get('name', ''),
                        'url': item.get('url', ''),
                        'time': item.get('time', '')
                    })
                return news_list
            return []

        except Exception as e:
            print(f"获取股票新闻失败: {e}")
            return []

    def get_stock_orders(self, stock_code: str) -> Dict:
        """
        获取股票大单交易数据
        :param stock_code: 股票代码
        :return: 大单交易数据
        """
        self._wait_for_interval()

        # 使用东方财富个股资金流向API
        url = "http://push2.eastmoney.com/api/qt/stock/fflow/daykline/get"
        params = {
            'secid': self._convert_code_format(stock_code),
            'fields1': 'f1,f2,f3,f7',
            'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64,f65',
            'klt': '101',
            'lmt': '1'
        }

        try:
            response = self.session.get(url, params=params)
            result = response.json()

            print(f"大单数据响应: {result}")

            if result and 'data' in result and result['data']:
                data_list = result['data']
                # 检查数据是否是列表，如果是则取第一条
                if isinstance(data_list, list) and len(data_list) > 0:
                    data = data_list[0]

                    orders = {
                        'main_inflow': float(data.get('f62', 0)) / 10000,  # 主力净流入（转换为万元）
                        'main_outflow': float(data.get('f63', 0)) / 10000,  # 主力净流出（转换为万元）
                        'large_orders': float(data.get('f64', 0)) / 10000,  # 大单（转换为万元）
                    }
                    print(f"解析后的大单数据: {orders}")
                    return orders
            else:
                print("大单数据为空")
                return {}

        except Exception as e:
            print(f"获取股票大单数据失败: {e}")
            return {}

    def get_stock_volume_ratio(self, stock_code: str) -> float:
        """
        获取股票量比
        :param stock_code: 股票代码
        :return: 量比值
        """
        self._wait_for_interval()

        # 格式化股票代码
        formatted_code = self._format_stock_code(stock_code)

        # 使用腾讯财经API获取量比
        url = f"http://qt.gtimg.cn/q={formatted_code}"
        try:
            response = self.session.get(url)
            response.encoding = 'gbk'
            data_text = response.text.strip()

            if not data_text or '";' not in data_text:
                print(f"量比数据格式错误: {data_text[:100]}")
                return 0

            data_str = data_text.split('="')[1].split('";')[0]
            data_list = data_str.split('~')

            if len(data_list) > 39:
                volume_ratio = float(data_list[39]) if data_list[39] else 0
                print(f"获取量比成功: {volume_ratio}")
                return volume_ratio
            print(f"量比数据长度不足: {len(data_list)}")
            return 0

        except Exception as e:
            print(f"获取股票量比失败: {e}")
            return 0

    def _convert_code_format(self, stock_code: str) -> str:
        """
        转换股票代码格式为东方财富API需要的格式
        :param stock_code: 原始股票代码
        :return: 转换后的股票代码
        """
        if stock_code.endswith('.SH'):
            return '1.' + stock_code.replace('.SH', '')
        elif stock_code.endswith('.SZ'):
            return '0.' + stock_code.replace('.SZ', '')
        return stock_code

    def get_market_hot_stocks(self, count: int = 10) -> List[Dict]:
        """
        获取市场热门股票
        :param count: 获取数量
        :return: 热门股票列表
        """
        self._wait_for_interval()

        # 使用东方财富热门股票API
        url = "http://push2.eastmoney.com/api/qt/clist/get"
        params = {
            'pn': '1',
            'pz': count,
            'po': '1',
            'np': '1',
            'fltt': '2',
            'invt': '2',
            'fid': 'f62',
            'fs': 'm:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23',
            'fields': 'f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f22,f33,f11,f62,f128,f136,f115,f152'
        }

        try:
            response = self.session.get(url, params=params)
            result = response.json()

            if result and 'data' in result and 'diff' in result['data']:
                hot_stocks = []
                for item in result['data']['diff']:
                    hot_stocks.append({
                        'code': item.get('f12', ''),
                        'name': item.get('f14', ''),
                        'price': item.get('f2', 0),
                        'change_percent': item.get('f3', 0),
                        'volume': item.get('f5', 0),
                        'amount': item.get('f6', 0),
                    })
                return hot_stocks
            return []

        except Exception as e:
            print(f"获取市场热门股票失败: {e}")
            return []

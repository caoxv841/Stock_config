
import requests
import json
from typing import Dict, List, Optional

class DeepSeekService:
    def __init__(self, api_key: str, api_url: str = "https://api.deepseek.com/v1/chat/completions"):
        """
        初始化DeepSeek AI服务
        :param api_key: DeepSeek API密钥
        :param api_url: DeepSeek API地址
        """
        self._api_key = api_key
        self._api_url = api_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

    @property
    def api_key(self):
        """获取API密钥"""
        return self._api_key

    @api_key.setter
    def api_key(self, value):
        """设置API密钥并更新headers"""
        self._api_key = value
        self.headers["Authorization"] = f"Bearer {value}"

    @property
    def api_url(self):
        """获取API地址"""
        return self._api_url

    @api_url.setter
    def api_url(self, value):
        """设置API地址"""
        self._api_url = value

    def _call_api(self, messages: List[Dict], model: str = "deepseek-chat", temperature: float = 0.7, max_tokens: int = 2000) -> Optional[str]:
        """
        调用DeepSeek API
        :param messages: 消息列表
        :param model: 模型名称
        :param temperature: 温度参数
        :param max_tokens: 最大token数
        :return: API响应文本
        """
        try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }

            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"DeepSeek API调用失败: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            print(f"调用DeepSeek API时发生错误: {e}")
            return None

    def analyze_stock(self, stock_data: Dict, additional_info: Dict = None) -> Optional[str]:
        """
        分析股票
        :param stock_data: 股票数据
        :param additional_info: 额外信息(如新闻、大单等)
        :return: 分析结果
        """
        # 构建股票数据描述
        data_desc = f"""
        股票代码: {stock_data.get('code', '')}
        股票名称: {stock_data.get('name', '')}
        开盘价: {stock_data.get('open', 0)}
        收盘价: {stock_data.get('close', 0)}
        当前价: {stock_data.get('current', 0)}
        最高价: {stock_data.get('high', 0)}
        最低价: {stock_data.get('low', 0)}
        成交量: {stock_data.get('volume', 0)}
        成交额: {stock_data.get('amount', 0)}
        """

        # 添加额外信息
        if additional_info:
            if 'volume_ratio' in additional_info:
                data_desc += f"\n量比: {additional_info['volume_ratio']}"

            if 'orders' in additional_info:
                orders = additional_info['orders']
                data_desc += f"\n大单数据: 主力净流入({orders.get('main_inflow', 0)}), 主力净流出({orders.get('main_outflow', 0)}), 大单({orders.get('large_orders', 0)})"

            if 'news' in additional_info and additional_info['news']:
                data_desc += "\n相关新闻:\n"
                for news in additional_info['news'][:3]:  # 只取前3条新闻
                    data_desc += f"- {news.get('title', '')}\n"

        # 构建消息
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的股票分析师，请基于提供的股票数据给出简明扼要的分析和建议。回答不超过200字，避免使用过多的专业术语，重点关注关键指标和潜在风险。"
            },
            {
                "role": "user",
                "content": f"请分析以下股票:\n{data_desc}"
            }
        ]

        return self._call_api(messages)

    def get_daily_recommendations(self, market_data: Dict = None, hot_stocks: List[Dict] = None) -> Optional[List[Dict]]:
        """
        获取每日股票推荐
        :param market_data: 市场数据
        :param hot_stocks: 热门股票列表
        :return: 推荐结果列表，每个元素包含股票名称、代码、开盘价、收盘价、最高价、成交量和推荐原因
        """
        # 构建市场数据描述
        market_desc = ""
        if market_data:
            market_desc += f"市场指数: {market_data.get('index', '')}\n"
            market_desc += f"市场涨跌: {market_data.get('change', '')}\n"

        # 添加热门股票信息
        if hot_stocks:
            market_desc += "\n热门股票:\n"
            for stock in hot_stocks[:5]:  # 只取前5只
                market_desc += f"- {stock.get('name', '')}({stock.get('code', '')}): {stock.get('price', 0)}, 涨跌: {stock.get('change_percent', 0)}%\n"

        # 构建消息
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的股票分析师，请基于当前市场情况推荐3-5只值得关注的股票。请以JSON数组格式返回，每个元素包含以下字段：name(股票名称)、code(股票代码)、open(今日开盘价)、close(今日收盘价)、high(今日最高价)、volume(成交量)和reason(推荐原因)。推荐应基于技术面和基本面分析，避免推荐高风险股票。"
            },
            {
                "role": "user",
                "content": f"请基于以下市场情况推荐股票:\n{market_desc}"
            }
        ]

        response = self._call_api(messages)
        if not response:
            return None

        try:
            # 尝试解析JSON响应
            import re
            # 查找JSON数组
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                recommendations = json.loads(json_match.group())
                return recommendations
            else:
                print(f"无法从AI响应中提取JSON数据: {response}")
                return None
        except json.JSONDecodeError as e:
            print(f"解析AI推荐结果JSON失败: {e}")
            print(f"原始响应: {response}")
            return None

    def get_market_summary(self, stock_data_list: List[Dict]) -> Optional[str]:
        """
        获取市场综合分析
        :param stock_data_list: 股票数据列表
        :return: 市场分析结果
        """
        # 构建股票数据描述
        data_desc = ""
        for stock in stock_data_list[:10]:  # 只分析前10只股票
            data_desc += f"""
            {stock.get('name', '')}({stock.get('code', '')}):
            - 当前价: {stock.get('current', 0)}
            - 涨跌幅: {((stock.get('current', 0) - stock.get('close', 0)) / stock.get('close', 1) * 100):.2f}%
            - 成交量: {stock.get('volume', 0)}
            """

        # 构建消息
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的市场分析师，请基于提供的股票数据给出简明扼要的市场综合分析，包括市场整体走势、热点板块和投资建议。回答不超过300字，避免使用过多的专业术语，重点关注关键指标和潜在风险。"
            },
            {
                "role": "user",
                "content": f"请分析以下市场数据:\n{data_desc}"
            }
        ]

        return self._call_api(messages)


# 股票盯盘软件

一个功能完善的股票盯盘软件，支持实时监控、价格提醒、AI分析和邮件通知等功能。

## 项目结构

```
stock_monitor/
├── main.py                 # 程序入口
├── config.py              # 配置文件
├── stock_manager.py       # 股票数据管理模块
├── stock_api.py           # 股票API接口模块
├── email_notifier.py      # 邮件通知模块
├── ai_service.py         # AI分析服务模块
├── monitor_service.py     # 监控服务模块
├── path_utils.py         # 路径工具模块
├── stock_data.json       # 股票数据存储文件
├── requirements.txt      # 项目依赖
├── README.md            # 项目说明文档
└── ui/                  # 用户界面模块
    ├── __init__.py
    ├── main_window.py    # 主窗口实现
    └── ...              # 其他UI相关文件
```

## 代码组成说明

### 核心模块

#### 1. main.py
- **功能**：程序入口点
- **职责**：
  - 初始化Tkinter根窗口
  - 创建并启动MainWindow实例
  - 处理程序启动和关闭逻辑

#### 2. config.py
- **功能**：全局配置管理
- **配置项**：
  - `EMAIL_CONFIG`：邮件服务器配置（SMTP服务器、端口、发件人信息等）
  - `MONITOR_CONFIG`：监控配置（监控时间段、报告时间、访问间隔等）
  - `AI_PROMPTS`：AI提示词配置
  - `DEEPSEEK_API_KEY`：DeepSeek API密钥
  - `DEEPSEEK_API_URL`：DeepSeek API地址

#### 3. stock_manager.py
- **功能**：股票数据持久化管理
- **主要类**：`StockManager`
- **核心方法**：
  - `add_stock()`：添加股票
  - `remove_stock()`：删除股票
  - `update_stock()`：更新股票信息
  - `get_stock()`：获取股票信息
  - `add_price_alert()`：添加价格提醒
  - `add_time_alert()`：添加时间提醒
  - `mark_alert_triggered()`：标记提醒已触发
  - `reset_daily_alerts()`：重置每日提醒
  - `_save_data()`：保存数据到文件

#### 4. stock_api.py
- **功能**：股票数据获取接口
- **主要类**：`StockAPI`
- **核心方法**：
  - `get_stock_data()`：获取股票基础数据
  - `get_stock_volume_ratio()`：获取量比数据
  - `get_stock_orders()`：获取大单数据
  - `get_stock_news()`：获取股票新闻
  - `get_market_hot_stocks()`：获取市场热门股票

#### 5. email_notifier.py
- **功能**：邮件通知服务
- **主要类**：`EmailNotifier`
- **核心方法**：
  - `send_stock_alert()`：发送股票提醒邮件
  - `send_daily_report()`：发送每日报告邮件
  - `_create_email_content()`：创建邮件内容
  - `_send_email()`：发送邮件

#### 6. ai_service.py
- **功能**：AI分析服务
- **主要类**：`DeepSeekService`
- **核心方法**：
  - `analyze_stock()`：分析单只股票
  - `analyze_market()`：分析市场整体
  - `get_daily_recommendations()`：获取每日推荐
  - `_call_api()`：调用DeepSeek API

#### 7. monitor_service.py
- **功能**：股票监控服务
- **主要类**：`MonitorService`
- **核心方法**：
  - `start()`：启动监控服务
  - `stop()`：停止监控服务
  - `update_monitor_config()`：更新监控配置
  - `_monitor_loop()`：监控循环
  - `_check_alerts()`：检查提醒条件
  - `send_daily_report()`：发送每日报告
  - `get_stock_analysis()`：获取股票分析
  - `get_market_summary()`：获取市场分析

#### 8. path_utils.py
- **功能**：路径工具函数
- **核心函数**：
  - `get_data_path()`：获取数据文件路径

### UI模块

#### ui/main_window.py
- **功能**：主窗口UI实现
- **主要类**：`MainWindow`
- **核心方法**：
  - `_create_ui()`：创建用户界面
  - `_create_menu()`：创建菜单栏
  - `_create_detail_labels()`：创建详细信息标签
  - `_log()`：记录日志
  - `_add_stock()`：添加股票
  - `_remove_stock()`：删除股票
  - `_edit_stock()`：修改股票
  - `_add_price_alert()`：添加价格提醒
  - `_remove_price_alert()`：删除价格提醒
  - `_add_time_alert()`：添加时间提醒
  - `_remove_time_alert()`：删除时间提醒
  - `_analyze_current_stock()`：分析当前股票
  - `_analyze_market()`：市场综合分析
  - `_get_ai_recommendations()`：获取AI推荐
  - `_show_email_settings()`：显示邮件设置
  - `_show_monitor_settings()`：显示监控设置
  - `_show_ai_settings()`：显示AI设置
  - `_on_stock_selected()`：股票选择事件处理
  - `_on_stock_data_updated()`：股票数据更新回调
  - `_on_alert_triggered()`：提醒触发回调
  - `_on_daily_report_sent()`：每日报告发送回调

## 功能特点

1. **股票管理**
   - 添加/删除/修改股票
   - 实时获取股票数据
   - 查看股票详细信息

2. **监控功能**
   - 实时监控股票价格
   - 价格提醒（高于/低于指定价格）
   - 时间提醒（每日/一次性）
   - 自定义监控时间段

3. **邮件通知**
   - 价格/时间提醒邮件通知
   - 每日综合报告邮件
   - 自定义邮件设置

4. **AI分析**
   - 股票分析
   - 市场综合分析
   - 每日股票推荐

5. **数据展示**
   - 股票列表展示
   - 股票详细信息
   - 量比、大单等数据
   - 市场热点新闻

## 安装说明

1. 克隆或下载本项目到本地

2. 创建虚拟环境（推荐）
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置设置
编辑 `config.py` 文件，填写以下信息：
- DeepSeek API密钥
- 邮件服务器设置
- 监控时间设置

## 使用说明

1. 启动程序
```bash
python main.py
```

2. 添加股票
- 点击"添加股票"按钮
- 输入股票代码（如：000001.SZ 或 600000.SH）
- 输入股票名称和备注（可选）

3. 设置提醒
- 选择股票
- 点击"添加价格提醒"或"添加时间提醒"
- 设置提醒条件和值

4. AI分析
- 选择股票
- 点击"分析当前股票"获取单只股票分析
- 点击"市场综合分析"获取整体市场分析
- 点击"获取AI推荐"获取每日推荐

5. 自定义设置
- 通过"设置"菜单可以配置邮件、监控和AI参数

## 配置说明

### 邮件设置
- SMTP服务器：如 smtp.qq.com
- SMTP端口：如 587
- 发件人邮箱：您的邮箱地址
- 发件人密码：邮箱密码或授权码
- 收件人邮箱：接收通知的邮箱地址

### 监控设置
- 监控开始时间：如 09:00
- 监控结束时间：如 15:00
- 每日报告时间：如 18:00

### AI设置
- DeepSeek API密钥：您的API密钥
- DeepSeek API URL：API地址（默认为 https://api.deepseek.com/v1/chat/completions）

## 注意事项

1. 股票数据来源于公开API，可能存在延迟或不准确的情况
2. 为避免被API风控，程序已设置随机访问间隔（2-3秒）
3. 请确保网络连接正常，否则无法获取股票数据
4. 邮件功能需要配置正确的SMTP服务器信息
5. AI分析功能需要有效的DeepSeek API密钥

## 许可证

本项目仅供学习和个人使用，不得用于商业用途。

## 联系方式

如有问题或建议，请联系作者。

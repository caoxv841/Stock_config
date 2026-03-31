# 配置文件

# DeepSeek API配置
DEEPSEEK_API_KEY = "sk-3d7b9f50946849a99a692ec128920027"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# 邮件配置
EMAIL_CONFIG = {'smtp_server': 'smtp.qq.com', 'smtp_port': 465, 'sender_email': '3317392714@qq.com', 'sender_password': 'zjsrxnbxjeumchdc', 'receiver_email': '2647937118@qq.com'}

# 监控配置
MONITOR_CONFIG = {'min_interval': 2, 'max_interval': 3, 'daily_report_time': '22:13', 'monitor_start_time': '00:00', 'monitor_end_time': '23:00'}

# AI提示词配置
AI_PROMPTS = {'analysis': '你是一位专业的股票分析师，请基于以下股票数据提供简明扼要的分析和建议，回答不超过200字：', 'recommendation': '请基于当前市场情况推荐3-5只值得关注的股票，以表格形式返回，包含股票代码、名称、推荐理由和目标价位，每只股票不超过50字。'}

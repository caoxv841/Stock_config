
# 股票盯盘软件 - 打包说明

## 打包步骤

### 1. 安装依赖

首先确保已安装所有依赖:

```bash
pip install -r requirements.txt
```

### 2. 安装PyInstaller

```bash
pip install pyinstaller
```

### 3. 打包应用程序

使用以下命令打包应用程序:

```bash
pyinstaller stock_monitor.spec
```

或者直接使用main.py打包:

```bash
pyinstaller --onefile --windowed --name stock_monitor main.py
```

### 4. 打包后的文件

打包完成后,在`dist`目录下会生成`stock_monitor.exe`文件。

## 运行说明

1. 将`stock_monitor.exe`复制到任意目录
2. 第一次运行时,程序会在exe文件所在目录下创建以下文件:
   - `stock_data.json`: 股票数据文件
   - `config.py`: 配置文件

## 路径处理说明

程序使用了`path_utils.py`模块来处理路径问题,确保在开发环境和打包后的环境中都能正确访问文件:

- **资源文件**: 使用`get_resource_path()`函数获取路径
- **数据文件**: 使用`get_data_path()`函数获取路径,数据文件会保存在exe文件所在目录

## 常见问题

### 1. 打包后无法找到配置文件

确保使用`get_data_path()`函数来获取配置文件的路径,而不是使用相对路径。

### 2. 打包后无法保存数据

确保数据文件使用`get_data_path()`函数获取路径,并且使用`ensure_dir_exists()`确保目录存在。

### 3. 打包后程序无法启动

检查以下几点:
- 确保所有依赖都已安装
- 检查是否有隐藏导入的模块
- 使用`--debug`参数查看详细错误信息

## 开发环境路径

在开发环境中,所有路径都是相对于项目根目录的:

- `stock_data.json`: 项目根目录
- `config.py`: 项目根目录

## 打包环境路径

在打包环境中:

- `stock_data.json`: exe文件所在目录
- `config.py`: exe文件所在目录

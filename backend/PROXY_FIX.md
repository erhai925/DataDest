# 网络代理问题修复

## 问题描述

pip 安装时遇到代理错误：
```
ProxyError('Cannot connect to proxy.', timeout('_ssl.c:1112: The handshake operation timed out'))
```

## 解决方案

### 方案1: 临时跳过代理（推荐）

```bash
cd /Users/yue/CursorTest/DataDest/backend
source venv/bin/activate

# 临时取消代理设置
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY

# 使用国内镜像源安装
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

### 方案2: 使用修复后的启动脚本

启动脚本已更新，会自动跳过代理并使用国内镜像源：

```bash
cd /Users/yue/CursorTest/DataDest
./start_backend.sh
```

### 方案3: 配置 pip 不使用代理

创建或编辑 `~/.pip/pip.conf`（Linux/macOS）或 `%APPDATA%\pip\pip.ini`（Windows）：

```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
```

### 方案4: 永久取消代理环境变量

编辑 `~/.bashrc` 或 `~/.zshrc`：

```bash
unset http_proxy
unset https_proxy
unset HTTP_PROXY
unset HTTPS_PROXY
```

然后重新加载：
```bash
source ~/.bashrc  # 或 source ~/.zshrc
```

## 国内镜像源

- 清华大学: https://pypi.tuna.tsinghua.edu.cn/simple
- 阿里云: https://mirrors.aliyun.com/pypi/simple/
- 中科大: https://pypi.mirrors.ustc.edu.cn/simple
- 豆瓣: https://pypi.douban.com/simple

## 快速修复命令

```bash
cd /Users/yue/CursorTest/DataDest/backend
source venv/bin/activate
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

## 已更新的文件

- `start_backend.sh` - 自动跳过代理并使用国内镜像源
- `backend/install_dependencies.sh` - 更新了安装逻辑
- `backend/quick_fix_bcrypt.sh` - 更新了 bcrypt 安装逻辑



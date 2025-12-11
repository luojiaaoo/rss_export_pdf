# RSS 导出 PDF 工具

一个用于将RSS订阅源的网页内容爬取并导出为PDF文件的工具。

目前适配了[we-mp-rss](https://github.com/rachelos/we-mp-rss)的RSS源格式

## 功能特性

- 解析RSS订阅源
- 自动下载RSS中的链接网页内容
- 将网页内容转换为PDF格式
- 支持自定义配置和样式设置
- 自动组织存储导出的文件结构

## 安装

### 环境要求
- Python >= 3.12
- 支持操作系统：Windows, macOS, Linux

## 使用方法

### 修改 config.toml
```toml
[gqtzy]
# 从we-mp-rss网页里复制出rss链接地址
rss_url = 'http://192.168.152.128:8001/feed/MP_WXS_3075193430.rss'
```

### Docker部署

```python
# 构建Docker镜像
docker build -t rss-export-pdf:0.1.0 .

# 运行容器
docker run \
--shm-size="2g" \
-e parallal=3 \
-v ./browser_user_data:/app/browser_user_data \
-v ./output:/app/output \
-v ./config.toml:/app/config.toml \
-v ./customize.py:/app/customize.py \
--name rss-export-pdf \
rss-export-pdf:0.1.0
```

### 自定义配置
编辑 `customize.py` 文件进行配置：填写保存文件后的自定义操作

## 配置说明

### pyproject.toml中的依赖项
- **drissionpage (4.1.1.2)**: 增强的网页操作库
- **httpx (>=0.28.1)**: 现代化的HTTP客户端
- **loguru (>=0.7.3)**: 友好的日志记录工具
- **pathvalidate (>=3.3.1)**: 路径验证和清理
- **python-dateutil (>=2.9.0.post0)**: 日期时间处理
- **rss-parser (>=2.1.1)**: RSS解析器

## 项目结构

```
.
├── Dockerfile              # Docker容器配置文件
├── README.md              # 项目说明文档
├── customize.py           # 自定义配置脚本
├── main.py               # 主程序入口
├── pyproject.toml        # 项目依赖和配置
├── uv.lock              # uv锁定文件
└── browser_user_data/    # 浏览器用户数据目录
```

## 运行要求

- Chrome/Chromium浏览器（用于网页渲染）
- 足够的磁盘空间存储PDF文件
- 网络连接（用于爬取网页内容）

## 注意事项

1. **遵守网站政策**: 在爬取前请检查目标网站的robots.txt和使用条款
2. **合理设置爬取频率**: 添加适当的延迟，避免对目标服务器造成过大压力
3. **尊重内容版权**: 导出的内容可能受版权保护，请遵守相关法律法规
4. **管理数据存储**: 导出的PDF文件存储在本地，注意磁盘空间管理

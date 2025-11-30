# Amazon Best Sellers 抓取工具

## 功能特性

- ✅ 抓取 Amazon Best Sellers 页面产品信息
- ✅ 提取产品 ASIN（Amazon Standard Identification Number）
- ✅ 提取产品排名
- ✅ 提取产品标题、价格、评分、评论数
- ✅ 自动滚动加载更多产品
- ✅ 导出数据到 Excel 文件

## 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium
```

## 使用方法

### 基本使用

```bash
python amazon_best_sellers_scraper.py
```

脚本会自动：
1. 访问 Amazon Best Sellers 页面
2. 滚动页面加载更多产品
3. 提取产品信息（排名、ASIN、标题、价格等）
4. 导出到 Excel 文件（文件名格式：`amazon_best_sellers_YYYYMMDD_HHMMSS.xlsx`）

### 自定义配置

可以在脚本中修改以下参数：

```python
# 修改抓取的URL（可以抓取特定类别）
category_url = "https://www.amazon.com/Best-Sellers/zgbs"

# 修改滚动次数（加载更多产品）
max_scroll = 5  # 增加此值可以加载更多产品
```

## 输出格式

Excel 文件包含以下列：

| 排名 | ASIN | 产品标题 | 价格 | 评分 | 评论数 | 产品链接 |
|------|------|----------|------|------|--------|----------|
| 1 | B01L8JJY08 | Product Name | $19.99 | 4.5 | 151,995 | https://... |

## 技术说明

### 已验证的选择器

本脚本基于实际页面验证，使用以下选择器：

- **产品容器**: `div[data-asin]` - 每个产品都有一个 `data-asin` 属性
- **排名**: `span.zg-badge-text` - 显示格式为 "#1", "#2" 等
- **ASIN**: 从 `data-asin` 属性直接获取
- **标题**: `span.a-text-normal` - 产品标题
- **价格**: `span.p13n-sc-price` - 产品价格
- **评分和评论数**: `a[href*='/product-reviews/']` - 从评分链接文本中提取

### 数据提取逻辑

1. **排名提取**: 从 `span.zg-badge-text` 中提取 "#1" 格式的数字
2. **ASIN提取**: 优先从 `data-asin` 属性获取，如果没有则从URL中提取
3. **评分提取**: 从评分链接文本中提取 "4.5 out of 5 stars" 格式的数字
4. **评论数提取**: 从评分链接文本中提取 "151,995" 格式的数字

## 注意事项

1. **反爬虫机制**: Amazon 可能有反爬虫机制，如果遇到问题：
   - 增加 `time.sleep()` 延迟时间
   - 减少 `max_scroll` 值
   - 使用 `headless=False` 查看浏览器行为

2. **页面结构变化**: Amazon 页面结构可能随时变化，如果选择器失效需要更新代码

3. **法律合规**: 请确保遵守 Amazon 的服务条款和 robots.txt 规定

## 故障排除

### 问题：无法找到产品元素
- 检查页面是否完全加载（增加等待时间）
- 验证选择器是否正确（Amazon 可能更新了页面结构）

### 问题：ASIN 提取失败
- 检查产品链接格式
- 更新 `extract_asin()` 函数中的正则表达式

### 问题：导出 Excel 失败
- 确保已安装 `openpyxl`: `pip install openpyxl`
- 检查文件写入权限

## 示例输出

```
============================================================
Amazon Best Sellers 抓取工具
============================================================
正在访问: https://www.amazon.com/Best-Sellers/zgbs
正在滚动页面加载更多产品...
找到 18 个产品

数据已成功导出到: amazon_best_sellers_20250117_143022.xlsx
共导出 18 条产品记录

✅ 完成！文件已保存: amazon_best_sellers_20250117_143022.xlsx

前5条数据预览:
------------------------------------------------------------
1. 排名: 1, ASIN: B01L8JJY08, 标题: Hanes EcoSmart Hoodie...
2. 排名: 2, ASIN: B072QRN7HR, 标题: Hanes Men's Ecosmart...
...
```

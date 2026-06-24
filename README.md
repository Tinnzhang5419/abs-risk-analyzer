
# ABS产品风险分析工具

用 Claude AI 自动分析 ABS（资产支持证券）产品说明书，提取5个核心风险维度。

## 功能

输入 ABS 产品说明书（PDF 或 Word），自动输出：

1. 底层资产质量
2. 信用增级方式
3. 提前偿还风险
4. 现金流稳定性
5. 发行主体资质

## 使用方法

**安装依赖**
```bash
pip install -r requirements.txt
brew install poppler
配置 API Key

export ANTHROPIC_API_KEY="your-api-key"
运行

python3 analyzer.py 产品说明书.pdf
python3 analyzer.py 产品说明书.docx
支持格式
格式	处理方式
可识别 PDF	直接提取文字
扫描版 PDF	Claude 视觉识别
Word (.docx)	直接提取文字
注意事项
本工具为辅助分析工具，AI 提取结果仍需人工核实关键数据（金额、比例、评级等）。

技术栈
Anthropic Claude API
PyPDF2 / pdf2image / python-docx
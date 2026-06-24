import anthropic
import anthropic
import sys
import base64
import io
import PyPDF2
from pdf2image import convert_from_path
from docx import Document

client = anthropic.Anthropic(api_key="your-api-key")

def read_docx(file_path):
    doc = Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

def read_pdf_text(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text.strip()

def read_pdf_vision(file_path):
    # 读关键章节页面
    images = convert_from_path(file_path, first_page=1, last_page=20, dpi=150)
    return images


def image_to_base64(image):
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG")
    return base64.standard_b64encode(buffer.getvalue()).decode("utf-8")


PROMPT = """你是一位资深ABS产品风险分析师。请从以下产品说明书中提取关键风险信息，按5个维度输出：

1. 底层资产质量（资产类型、规模、历史表现）
2. 信用增级方式（担保/超额抵押/优先劣后结构）
3. 提前偿还风险（有无提前偿付条款）
4. 现金流稳定性（回款周期、历史表现）
5. 发行主体资质（发行方背景、评级）

如某项未提及，注明"文本未披露"。最后附风险汇总表格。"""

def analyze_text(text):
    message = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2048,
        messages=[{"role": "user", "content": f"{PROMPT}\n\n---\n{text}\n---"}]
    )
    return message.content[0].text

def analyze_images(images):
    content = [{"type": "text", "text": PROMPT}]
    for image in images:
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/jpeg",
                "data": image_to_base64(image)
            }
        })
    message = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2048,
        messages=[{"role": "user", "content": content}]
    )
    return message.content[0].text

if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("用法: python3 analyzer.py 文件名.pdf")
        print("支持的文件格式: pdf, docx")
        sys.exit(1)

    file_path = sys.argv[1]
    print(f"\n=== ABS产品风险分析工具 ===")
    print(f"文件：{file_path}\n")

    if file_path.endswith(".docx"):
        print("检测到Word文档，读取文字中...")
        text = read_docx(file_path)
        print(f"读取完成，共{len(text)}个字符\n分析中...\n")
        result = analyze_text(text)

    elif file_path.endswith(".pdf"):
        print("检测到PDF文件，尝试提取文字中...")
        text = read_pdf_text(file_path)
        if text:
            print(f"可识别PDF，共{len(text)}个字符\n分析中...\n")
            result = analyze_text(text)
        else:
            print("扫描版PDF，切换视觉模式读取图片...\n分析中...\n")
            images = read_pdf_vision(file_path)
            result = analyze_images(images)
    else:
        print("不支持的文件格式，请使用 .pdf 或 .docx")
        sys.exit(1)
    
    print(result)
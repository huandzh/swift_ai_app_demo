from flask import Flask, render_template, request, jsonify
import json
import re

app = Flask(__name__)

# 模拟AI处理函数 - 实际项目中应该替换为真实的AI API调用
def process_content_with_ai(content):
    """
    处理用户输入的内容，生成PPT设计方案
    返回包含标题、布局、配图建议和Mermaid图表的字典
    """
    # 这里使用简单的规则模拟AI处理，实际应该调用AI API
    
    # 提取主要内容
    lines = content.split('\n')
    title = lines[0].strip() if lines else "演示文稿"
    
    # 生成PPT设计方案
    design = {
        "title": title,
        "layout": "标题+内容布局",
        "sections": [],
        "image_suggestions": [
            "相关主题的高质量图片",
            "数据可视化图表",
            "概念示意图"
        ],
        "color_scheme": "蓝色主题",
        "mermaid_diagram": generate_mermaid_diagram(content)
    }
    
    # 提取关键部分
    for i, line in enumerate(lines[1:], 1):
        if line.strip() and len(line.strip()) > 10:  # 忽略空行和过短的行
            design["sections"].append({
                "title": f"部分 {i}",
                "content": line.strip(),
                "layout": "文字+图片" if i % 2 == 0 else "文字+图表"
            })
    
    return design

def generate_mermaid_diagram(content):
    """
    根据内容生成Mermaid流程图
    """
    lines = content.split('\n')
    
    mermaid_code = """graph TD
    A[开始] --> B[封面页]
    B --> C[目录页]
    """
    
    for i, line in enumerate(lines[:5], 1):  # 最多显示5个主要内容页
        if line.strip():
            clean_line = re.sub(r'[^\w\s]', '', line.strip())
            if len(clean_line) > 20:
                clean_line = clean_line[:20] + "..."
            mermaid_code += f"    C --> D{i}[{clean_line}]\n"
    
    mermaid_code += "    D1 --> E[结束页]\n"
    mermaid_code += "    style A fill:#f9f,stroke:#333,stroke-width:2px\n"
    mermaid_code += "    style E fill:#ccf,stroke:#333,stroke-width:2px"
    
    return mermaid_code

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate-ppt', methods=['POST'])
def generate_ppt():
    try:
        data = request.get_json()
        content = data.get('content', '')
        
        if not content.strip():
            return jsonify({'error': '请输入内容'}), 400
        
        # 处理内容并生成PPT设计
        design = process_content_with_ai(content)
        
        return jsonify(design)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
from flask import Flask, render_template, request, jsonify
import json
import re
import requests
import toml

# 加载配置
try:
    config = toml.load("config.toml")
    ARK_API_KEY = config["api"]["ark_api_key"]
    ARK_API_URL = config["api"]["ark_api_url"]
    ARK_MODEL = config["api"]["ark_model"]
except (FileNotFoundError, KeyError):
    print("警告: 配置文件config.toml未找到或配置不完整，请确保正确配置API密钥")
    ARK_API_KEY = ""
    ARK_API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    ARK_MODEL = "doubao-seed-1-6-251015"

app = Flask(__name__)

# 真实的AI处理函数 - 调用火山方舟API
def process_content_with_ai(content):
    """
    处理用户输入的内容，生成PPT设计方案
    返回包含标题、布局、配图建议和Mermaid图表的字典
    """
    
    if not ARK_API_KEY:
        return get_fallback_design(content)
    
    try:
        # 构建API请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {ARK_API_KEY}"
        }
        
        prompt = f"""请根据以下内容生成PPT设计方案：
{content}

请返回JSON格式的响应，包含：
- title: PPT标题
- layout: 整体布局建议
- sections: 内容部分列表，每个部分包含title和content
- image_suggestions: 配图建议列表
- color_scheme: 配色方案建议
- mermaid_diagram: Mermaid流程图代码
"""
        
        payload = {
            "model": ARK_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7
        }
        
        response = requests.post(ARK_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        # 提取AI返回的内容
        if "choices" in result and len(result["choices"]) > 0:
            ai_response = result["choices"][0]["message"]["content"]
            
            # 尝试解析JSON响应
            try:
                design = json.loads(ai_response)
                if "mermaid_diagram" not in design:
                    design["mermaid_diagram"] = generate_mermaid_diagram(content)
                return design
            except json.JSONDecodeError:
                # 如果AI返回的不是JSON，使用备用方案
                return get_fallback_design(content)
        
        return get_fallback_design(content)
        
    except requests.exceptions.RequestException as e:
        print(f"API调用失败: {e}")
        return get_fallback_design(content)
    except Exception as e:
        print(f"处理AI响应时出错: {e}")
        return get_fallback_design(content)

def get_fallback_design(content):
    """备用设计方案，当API调用失败时使用"""
    lines = content.split('\n')
    title = lines[0].strip() if lines else "演示文稿"
    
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
    
    for i, line in enumerate(lines[1:], 1):
        if line.strip() and len(line.strip()) > 10:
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
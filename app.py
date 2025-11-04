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
def process_content_with_ai(content, thinking_mode=True):
    """
    处理用户输入的内容，生成PPT设计方案
    返回包含标题、布局、配图建议和Mermaid图表的字典
    """
    
    if not ARK_API_KEY:
        return {"error": "API密钥未配置，请检查config.toml文件"}
    
    try:
        # 构建API请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {ARK_API_KEY}"
        }
        
        prompt = f"""请根据以下内容设计单页PPT：
{content}

请返回JSON格式的响应，包含：
- title: PPT页面标题(注意是页面标题，内容介绍的整体方面或整体观点，不要用xx报告这种文件标题)
- layout: 单页整体布局建议
- sections: 内容部分列表，每个部分包含title（优化后的标题）和content（优化后的内容，请使表达更专业清晰）
- image_suggestions: 配图建议列表
- color_scheme: 配色方案建议
- page_demo: HTML渲染设计示意图（请放在响应JSON的最前面）

重要要求：
1. 只设计一页PPT，不是多页
2. page_demo示意图要放在JSON响应的最前面
3. 对文字内容进行专业优化，使表达更清晰专业
4. 布局要适合单页展示
"""
        
        payload = {
            "model": ARK_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "thinking": {
                "type": "enabled" if thinking_mode else "disabled"
            }
        }

        response = requests.post(ARK_API_URL, headers=headers, json=payload, timeout=1800)
        response.raise_for_status()
        
        result = response.json()
        
        # 提取AI返回的内容
        if "choices" in result and len(result["choices"]) > 0:
            ai_response = result["choices"][0]["message"]["content"]

            print(ai_response)
            
            # 尝试解析JSON响应
            try:
                design = json.loads(ai_response)
                if "page_demo" not in design:
                    design["page_demo"] = "<p>暂无建议布局</p>"
                return design
            except json.JSONDecodeError:
                # 如果AI返回的不是JSON，直接返回AI的原始响应内容
                return {"ai_response": ai_response}
        
        return {"error": "AI API调用失败，无有效响应"}
        
    except requests.exceptions.RequestException as e:
        print(f"API调用失败: {e}")
        return {"error": f"API调用失败: {str(e)}"}
    except Exception as e:
        print(f"处理AI响应时出错: {e}")
        return {"error": f"处理AI响应时出错: {str(e)}"}


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate-ppt', methods=['POST'])
def generate_ppt():
    try:
        data = request.get_json()
        content = data.get('content', '')
        thinking_mode = data.get('thinking_mode', True)
        
        if not content.strip():
            return jsonify({'error': '请输入内容'}), 400
        
        # 处理内容并生成PPT设计
        design = process_content_with_ai(content, thinking_mode)
        
        return jsonify(design)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
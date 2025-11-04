# 提示词记录

## 1. 开发框架咨询

### 第一轮

```
我想开发一个简单的AI交互应用。用户将通过一个输入框输入希望制作成ppt的内容。ai将整理内容，返回设计ppt页面的标题、布局、包括配图建议等，并通过某种示意图形式显示设计效果。示意图希望采用标记语言，以便后续使用ai修订。

* 我的技术偏好是python(用uv管理依赖）

* 我希望前后端统一，应用轻便，容易维护

* 当代设计交互，如用tailwind css等等

请列出计划使用的框架和技术。
```

### 第二轮

```
我想开发一个简单的AI交互应用。用户将通过一个输入框输入希望制作成ppt的内容。ai将整理内容，返回设计ppt页面的标题、布局、包括配图建议等，并通过某种示意图形式显示设计效果。示意图希望采用标记语言，以便后续使用ai修订。

* 我的技术偏好是python(用uv管理依赖）

* 我希望前后端统一，应用轻便，容易维护（如用flask)

* 当代设计交互，如用tailwind css等等

* 示意图用markdown+mermaid来体现

请列出计划使用的框架和技术，经过我的同意后开始构建项目脚手架。
```

## 2. 功能调整

```
请用以下示例修订ai接入代码，并使用config.toml管理api_key

curl https://ark.cn-beijing.volces.com/api/v3/chat/completions \

-H "Content-Type: application/json" \

-H "Authorization: Bearer $ARK_API_KEY" \

-d '{

"model": "doubao-seed-1-6-251015",

"messages": [

{

"role": "user",

"content": "你好"

}

]

}'
```

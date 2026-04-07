```markdown
 🌲 情绪树洞 · 暖伴  # emotion-forest

> 一个懂你情绪的 AI 陪伴小助手 —— 识别你的表情，倾听你的心事，给你温暖的回应。

基于 PyTorch 训练的情绪识别模型（MobileNetV3），结合 **Flask** 后端与 **Coze** 智能机器人，实现图片情绪识别、文本对话、情绪记录与统计等功能。项目提供 Web 界面，可本地运行或部署到云服务器。

---

 ✨ 功能亮点

 🧠 图片情绪识别  
  支持 7 种情绪：生气、厌恶、恐惧、开心、中性、伤心、惊讶。  
  模型基于 FER-2013 数据集微调 MobileNetV3-small，在验证集上准确率约 55%（可替换更优数据集进一步提升）。

 💬 智能文本对话 
  接入 Coze（扣子）平台 API，用户可以通过文字与定制的 AI 机器人“暖伴”聊天，获得情感支持。

 🤗 情绪后自动安慰  
  每次识别出情绪后，AI 会自动生成一段温暖的安慰语或鼓励话语，让陪伴更及时。

 📊 近7天情绪统计  
  自动记录每次识别结果（日期、情绪、图片路径），点击统计按钮可查看最近一周的情绪分布，并触发 AI 给出针对性的分析和建议。

 🎨 清新 Web 界面
  淡粉色主题，气泡聊天风格，适配 PC 和移动端浏览器。无需安装任何客户端。

 💾 数据持久化 
  使用 SQLite 轻量数据库保存历史情绪记录，支持长期追踪。

---

 🛠️ 技术栈

| 类别 | 技术 |
|------|------|
| 深度学习 | PyTorch, torchvision, MobileNetV3 |
| 后端框架 | Flask, Flask-CORS |
| 数据库 | SQLite (内置 sqlite3) |
| 前端 | HTML5, CSS3, 原生 JavaScript |
| 第三方 API | Coze (扣子) V2 Chat API |
| 部署 | Gunicorn, Nginx, Systemd |

---

 🚀 快速开始

 1. 克隆项目

```bash
git clone https://github.com/DONTESCAPE/emotion-forest.git
cd emotion-forest
```

2. 安装依赖

建议使用虚拟环境（conda 或 venv）。

```bash
pip install -r requirements.txt
```

⚠️ 注意：PyTorch 安装包较大，首次安装请耐心等待。CPU 版本即可满足推理需求。

3. 准备模型文件

将你训练好的模型 best_emotion_model2.pth 放置在项目根目录。
（若无模型，可参考后文“模型训练”自行训练，或使用开源预训练权重）

4. 配置 Coze API（可选但建议）

项目默认使用你提供的 API Token 和 Bot ID。出于安全考虑，建议改为环境变量：

```bash
export COZE_TOKEN="your_coze_token"
export COZE_BOT_ID="your_bot_id"
```

若未设置环境变量，代码会使用硬编码的默认值（仅用于本地测试，公开仓库请勿提交真实 Token）。

5. 运行应用

```bash
python app.py
```

浏览器访问 http://127.0.0.1:5000 即可开始使用。

---

📁 项目结构

```
emotion-forest/
├── app.py                      # Flask 主程序
├── best_emotion_model2.pth     # 训练好的模型权重
├── requirements.txt            # Python 依赖
├── .gitignore                  # Git 忽略文件
├── README.md                   # 项目说明
├── templates/
│   └── index.html              # 前端页面（内嵌 CSS/JS）
├── uploads/                    # 用户上传的图片（自动生成）
└── instance/                   # SQLite 数据库文件（自动生成）
    └── emotions.db
```

---

🖥️ 使用说明

图片情绪识别

1. 点击“选择图片”按钮，上传一张人脸表情清晰的图片（支持 jpg/png）。
2. 点击“情绪识别”，系统会显示识别结果，同时 AI 会发送一条安慰语。
3. 每次识别结果都会自动保存到数据库，用于后续统计。

文本对话

· 在底部输入框输入文字，点击“发送”或按回车。
· AI 机器人“暖伴”会基于 Coze 平台配置的提示词进行回复。

情绪统计

· 点击“情绪统计（近7天）”按钮。
· 系统会查询最近一周的情绪记录，展示各情绪出现次数，并调用 AI 根据分布生成一段鼓励或建议。

---

📊 模型训练（简要）

使用的数据集为 FER-2013（或可替换为 FERPlus、RAF-DB 等）。训练步骤：

1. 下载数据集（如 Kaggle 上的 fer2013.csv）。
2. 使用 PyTorch 和 torchvision 定义 MobileNetV3-small，修改分类头为 7 类。
3. 训练并保存最佳模型为 best_emotion_model2.pth。

如需进一步提升准确率，建议：

· 使用更高质量的数据集（如 RAF-DB、AffectNet）。
· 加入数据增强（随机裁剪、水平翻转、颜色抖动）。
· 采用预训练权重进行微调。

---

❓ 常见问题

Q: 识别准确率不高怎么办？

A: 受限于 FER-2013 数据集质量，当前模型对模糊、侧脸或光照不佳的图片效果有限。建议：

· 使用更清晰、正面的人脸图片。
· 尝试替换为 RAF-DB 或 FERPlus 数据集重新训练。

Q:Coze API接入与鉴权

A:本项目调用的Coze V2 API要求特定的headers,请求体结构以及正确的返回解析，如需更换其他API，请阅读对应的官方文档。

Q: Coze API 调用失败或返回错误？

A: 请检查：

· Token 是否有效且未过期。
· Bot ID 是否正确，且 Bot 已发布。
· 服务器能否正常访问 api.coze.cn（无防火墙限制）。

Q: 数据库记录如何查看？

A: 使用 SQLite 客户端（如 DB Browser for SQLite）打开 instance/emotions.db，或执行 SQL 查询。

---

📄 开源协议

本项目采用 MIT License，欢迎自由使用、修改和分享。

---

🙏 致谢

· 数据集：FER-2013（Kaggle）
· 深度学习框架：PyTorch
· 对话能力：Coze（扣子）平台
· 界面灵感：来自许多温暖的心理陪伴应用

---

📬 联系与反馈

如果你有任何建议或问题，欢迎提交 Issue 或通过以下方式联系作者：

· GitHub：@DONTESCAPE
· 邮箱：3176493470@qq.com

---

愿每个人都能被温柔倾听。
—— 暖伴 · 情绪树洞
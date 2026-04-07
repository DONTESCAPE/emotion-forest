import os
import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import json
import sqlite3
from datetime import datetime
import uuid

# ---------- 配置 ----------
COZE_API_URL = "https://api.coze.cn/open_api/v2/chat"
COZE_TOKEN = "your_token"
COZE_BOT_ID = "your_bot_id"
MODEL_PATH = "best_emotion_model2.pth"
NUM_CLASSES = 7
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
CORS(app)  # 允许跨域，方便调试


# ---------- 数据库初始化 ----------
def init_db():
    conn = sqlite3.connect("instance/emotions.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS emotion_log
                 (
                     id
                     INTEGER
                     PRIMARY
                     KEY
                     AUTOINCREMENT,
                     date
                     TEXT
                     NOT
                     NULL,
                     emotion
                     TEXT
                     NOT
                     NULL,
                     image_path
                     TEXT,
                     created_at
                     TIMESTAMP
                     DEFAULT
                     CURRENT_TIMESTAMP
                 )''')
    conn.commit()
    conn.close()


init_db()


def save_emotion_record(date, emotion, image_path):
    conn = sqlite3.connect("instance/emotions.db")
    c = conn.cursor()
    c.execute("INSERT INTO emotion_log (date, emotion, image_path) VALUES (?,?,?)",
              (date, emotion, image_path))
    conn.commit()
    conn.close()


def get_last_7days_stats():
    conn = sqlite3.connect("instance/emotions.db")
    c = conn.cursor()
    seven_days_ago = (
                datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - __import__('datetime').timedelta(
            days=7)).strftime("%Y-%m-%d")
    c.execute('''SELECT emotion, COUNT(*)
                 FROM emotion_log
                 WHERE date >= ?
                 GROUP BY emotion''', (seven_days_ago,))
    rows = c.fetchall()
    conn.close()
    return {emotion: count for emotion, count in rows}


# ---------- 模型加载 ----------
def build_mobilenet_model(num_classes=7):
    model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    return model


device = torch.device("cpu")
model = build_mobilenet_model(NUM_CLASSES)
state_dict = torch.load(MODEL_PATH, map_location=device, weights_only=True)
model.load_state_dict(state_dict, strict=False)
model.eval()

transform = transforms.Compose([
    transforms.Resize((96, 96)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
labels = ['生气', '厌恶', '恐惧', '开心', '中性', '伤心', '惊讶']


def predict_emotion(image_path):
    img = Image.open(image_path).convert("RGB")
    img_tensor = transform(img).unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(img_tensor)
        pred_idx = torch.argmax(output, dim=1).item()
    return labels[pred_idx]


# ---------- Coze API 调用 ----------
def call_coze_api(query):
    headers = {
        "Authorization": f"Bearer {COZE_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "*/*",
        "Host": "api.coze.cn",
        "Connection": "keep-alive"
    }
    data = {
        "conversation_id": "web_user_" + str(uuid.uuid4()),
        "bot_id": COZE_BOT_ID,
        "user": "web_user",
        "query": query,
        "stream": False
    }
    try:
        resp = requests.post(COZE_API_URL, json=data, headers=headers, timeout=30)
        if resp.status_code != 200:
            return f"❌ API 错误 {resp.status_code}: {resp.text}"
        result = resp.json()
        messages = result.get("messages", [])
        for msg in messages:
            if msg.get("type") == "answer":
                return msg.get("content", "未获取到内容")
        return messages[-1].get("content", "解析异常") if messages else "无回复"
    except Exception as e:
        return f"❌ 网络错误: {str(e)}"


# ---------- Flask 路由 ----------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        return jsonify({'error': '没有上传图片'}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': '空文件名'}), 400

    # 保存图片
    ext = file.filename.rsplit('.', 1)[-1].lower()
    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # 情绪识别
    try:
        emotion = predict_emotion(filepath)
        # 记录到数据库
        today = datetime.now().strftime("%Y-%m-%d")
        save_emotion_record(today, emotion, filepath)
        comfort_prompt=f"识别出用户当前情绪为{emotion},请用合适的语气回应，表达陪伴和支持。"
        comfort_reply=call_coze_api(comfort_prompt)
        return jsonify({
            'success': True,
            'emotion': emotion,
            'message': f'😊 识别结果：{emotion}',
            'comfort': comfort_reply,
            'image_path': filepath
        })
    except Exception as e:
        return jsonify({'error': f'识别失败: {str(e)}'}), 500



@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': '缺少文本'}), 400
    user_text = data['text']
    reply = call_coze_api(user_text)
    return jsonify({'reply': reply})


@app.route('/stats', methods=['GET'])
def stats():
    stats_dict = get_last_7days_stats()
    if not stats_dict:
        ai_response = "最近7天没有情绪记录，请先上传图片吧~"
    else:
        # 构造统计数据文本
        stat_text = "，".join([f"{emo}{cnt}次" for emo, cnt in stats_dict.items()])
        prompt = f"用户最近7天的情绪统计为：{stat_text}。请根据这个情绪分布，用温暖鼓励的语气说一段回应，并给出适当建议。"
        ai_response = call_coze_api(prompt)
    return jsonify({
        'stats': stats_dict,
        'ai_response': ai_response
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
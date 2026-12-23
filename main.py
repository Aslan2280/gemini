from flask import Flask, render_template_string, request, jsonify
import google.generativeai as genai
import base64
import os

app = Flask(__name__)

# Вставьте ваш API ключ Gemini здесь
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"

# Инициализация Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash')

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gemini Chat</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background-color: #f5f5f5;
            color: #333;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }

        .header {
            background-color: #fff;
            padding: 20px;
            text-align: center;
            border-bottom: 1px solid #e0e0e0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }

        .header h1 {
            font-size: 24px;
            font-weight: 500;
            color: #2c3e50;
        }

        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            max-width: 900px;
            margin: 0 auto;
            width: 100%;
        }

        .message {
            margin-bottom: 20px;
            display: flex;
            align-items: flex-start;
            gap: 12px;
        }

        .message.user {
            justify-content: flex-end;
        }

        .message-icon {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }

        .message.user .message-icon {
            background-color: #3498db;
            color: white;
        }

        .message.ai .message-icon {
            background-color: #2ecc71;
            color: white;
        }

        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 12px;
            line-height: 1.6;
            word-wrap: break-word;
        }

        .message.user .message-content {
            background-color: #3498db;
            color: white;
        }

        .message.ai .message-content {
            background-color: #fff;
            border: 1px solid #e0e0e0;
        }

        .message-image {
            max-width: 300px;
            max-height: 300px;
            border-radius: 8px;
            margin-top: 8px;
        }

        .input-container {
            background-color: #fff;
            padding: 20px;
            border-top: 1px solid #e0e0e0;
            box-shadow: 0 -2px 4px rgba(0,0,0,0.05);
        }

        .input-wrapper {
            max-width: 900px;
            margin: 0 auto;
            display: flex;
            gap: 12px;
            align-items: flex-end;
        }

        .input-area {
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 8px;
            resize: none;
            font-family: inherit;
            font-size: 14px;
            min-height: 50px;
            max-height: 150px;
            outline: none;
            transition: border-color 0.2s;
        }

        textarea:focus {
            border-color: #3498db;
        }

        .image-preview {
            display: none;
            position: relative;
            width: fit-content;
        }

        .image-preview img {
            max-width: 150px;
            max-height: 100px;
            border-radius: 8px;
            border: 1px solid #ddd;
        }

        .remove-image {
            position: absolute;
            top: -8px;
            right: -8px;
            background: #e74c3c;
            color: white;
            border: none;
            border-radius: 50%;
            width: 24px;
            height: 24px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
        }

        .button-group {
            display: flex;
            gap: 8px;
        }

        button {
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: background-color 0.2s;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .btn-send {
            background-color: #3498db;
            color: white;
        }

        .btn-send:hover {
            background-color: #2980b9;
        }

        .btn-send:disabled {
            background-color: #95a5a6;
            cursor: not-allowed;
        }

        .btn-upload {
            background-color: #ecf0f1;
            color: #2c3e50;
        }

        .btn-upload:hover {
            background-color: #d5dbdb;
        }

        input[type="file"] {
            display: none;
        }

        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 2px solid #f3f3f3;
            border-top: 2px solid #3498db;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .icon-svg {
            width: 20px;
            height: 20px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Gemini Chat</h1>
    </div>

    <div class="chat-container" id="chatContainer"></div>

    <div class="input-container">
        <div class="input-wrapper">
            <div class="input-area">
                <textarea 
                    id="messageInput" 
                    placeholder="Введите сообщение..."
                    rows="1"
                ></textarea>
                <div class="image-preview" id="imagePreview">
                    <img id="previewImg" src="" alt="Preview">
                    <button class="remove-image" onclick="removeImage()">×</button>
                </div>
            </div>
            <div class="button-group">
                <button class="btn-upload" onclick="document.getElementById('fileInput').click()">
                    <svg class="icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                        <polyline points="17 8 12 3 7 8"/>
                        <line x1="12" y1="3" x2="12" y2="15"/>
                    </svg>
                    Фото
                </button>
                <input type="file" id="fileInput" accept="image/*" onchange="handleFileSelect(event)">
                <button class="btn-send" id="sendButton" onclick="sendMessage()">
                    <svg class="icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="22" y1="2" x2="11" y2="13"/>
                        <polygon points="22 2 15 22 11 13 2 9 22 2"/>
                    </svg>
                    Отправить
                </button>
            </div>
        </div>
    </div>

    <script>
        let selectedImage = null;
        const chatContainer = document.getElementById('chatContainer');
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const imagePreview = document.getElementById('imagePreview');
        const previewImg = document.getElementById('previewImg');

        // Автоматическое изменение высоты textarea
        messageInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 150) + 'px';
        });

        // Отправка по Enter (без Shift)
        messageInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

        function handleFileSelect(event) {
            const file = event.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    selectedImage = e.target.result;
                    previewImg.src = selectedImage;
                    imagePreview.style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        }

        function removeImage() {
            selectedImage = null;
            imagePreview.style.display = 'none';
            previewImg.src = '';
            document.getElementById('fileInput').value = '';
        }

        function addMessage(text, isUser, imageUrl = null) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user' : 'ai'}`;
            
            const iconSvg = isUser 
                ? '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/></svg>'
                : '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>';
            
            let contentHtml = `<div class="message-icon">${iconSvg}</div>`;
            contentHtml += '<div class="message-content">' + text;
            
            if (imageUrl) {
                contentHtml += `<br><img src="${imageUrl}" class="message-image" alt="Uploaded image">`;
            }
            
            contentHtml += '</div>';
            messageDiv.innerHTML = contentHtml;
            
            chatContainer.appendChild(messageDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        function showLoading() {
            const loadingDiv = document.createElement('div');
            loadingDiv.className = 'message ai';
            loadingDiv.id = 'loadingMessage';
            loadingDiv.innerHTML = `
                <div class="message-icon">
                    <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
                </div>
                <div class="message-content">
                    <div class="loading"></div>
                </div>
            `;
            chatContainer.appendChild(loadingDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        function hideLoading() {
            const loadingMessage = document.getElementById('loadingMessage');
            if (loadingMessage) {
                loadingMessage.remove();
            }
        }

        async function sendMessage() {
            const text = messageInput.value.trim();
            
            if (!text && !selectedImage) return;
            
            // Добавляем сообщение пользователя
            addMessage(text || '(изображение)', true, selectedImage);
            
            // Очищаем ввод
            messageInput.value = '';
            messageInput.style.height = 'auto';
            const imageData = selectedImage;
            removeImage();
            
            // Показываем загрузку
            sendButton.disabled = true;
            showLoading();
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: text,
                        image: imageData
                    })
                });
                
                const data = await response.json();
                hideLoading();
                
                if (data.error) {
                    addMessage('Ошибка: ' + data.error, false);
                } else {
                    addMessage(data.response, false);
                }
            } catch (error) {
                hideLoading();
                addMessage('Ошибка соединения: ' + error.message, false);
            } finally {
                sendButton.disabled = false;
            }
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        image_data = data.get('image')
        
        # Подготовка контента для Gemini
        contents = []
        
        if image_data:
            # Извлекаем base64 данные из data URL
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            # Декодируем base64
            image_bytes = base64.b64decode(image_data)
            
            # Создаем объект изображения для Gemini
            from PIL import Image
            import io
            image = Image.open(io.BytesIO(image_bytes))
            contents.append(image)
        
        if message:
            contents.append(message)
        
        # Отправляем запрос к Gemini
        response = model.generate_content(contents)
        
        return jsonify({'response': response.text})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)

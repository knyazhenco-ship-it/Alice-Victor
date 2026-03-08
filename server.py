from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "")

@app.route("/", methods=["GET", "POST"])
def alice():
    if request.method == "GET":
        return "OK", 200

    data = request.get_json(silent=True) or {}

    version = data.get("version", "1.0")
    session = data.get("session", {})
    user_text = data.get("request", {}).get("original_utterance", "").strip()

    print("SKILL_ID:", session.get("skill_id"), flush=True)
    print("SESSION_ID:", session.get("session_id"), flush=True)
    print("MESSAGE_ID:", session.get("message_id"), flush=True)
    print("NEW:", session.get("new"), flush=True)
    print("TEXT:", repr(user_text), flush=True)

    if not user_text:
        return jsonify({
            "version": version,
            "session": session,
            "response": {
                "text": "Навык запущен. Напишите сообщение.",
                "end_session": False
            }
        })

    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENAI_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": "Отвечай очень коротко, понятно и по-русски. Максимум 1-2 предложения."
                    },
                    {
                        "role": "user",
                        "content": user_text
                    }
                ],
                "max_tokens": 80
            },
            timeout=15
        )

        print("OPENAI STATUS:", r.status_code, flush=True)

        if r.status_code != 200:
            print("OPENAI BODY:", r.text, flush=True)
            return jsonify({
                "version": version,
                "session": session,
                "response": {
                    "text": f"Ошибка OpenAI: {r.status_code}",
                    "end_session": False
                }
            })

        answer = r.json()["choices"][0]["message"]["content"]

        return jsonify({
            "version": version,
            "session": session,
            "response": {
                "text": str(answer)[:300],
                "end_session": False
            }
        })

    except Exception as e:
        print("SERVER ERROR:", repr(e), flush=True)
        return jsonify({
            "version": version,
            "session": session,
            "response": {
                "text": "Сервер не смог вовремя получить ответ от ChatGPT.",
                "end_session": False
            }
        })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
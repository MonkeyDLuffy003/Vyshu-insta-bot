import json
import os
from flask import Flask, request, jsonify
from instagrapi import Client
from rapidfuzz import process
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
cl = Client()
cl.load_settings("session.json")
cl.login(os.getenv("IG_USERNAME"), os.getenv("IG_PASSWORD"))

with open("followers_cache.json") as f:
    followers_cache = json.load(f)

def resolve_username(spoken_name):
    match, score, _ = process.extractOne(spoken_name, followers_cache.keys())
    if score > 70:  # confidence threshold
        return followers_cache[match], match
    return None, None

@app.route('/send_dm', methods=['POST'])
def send_dm():
    data = request.json
    spoken_name = data.get('name')
    message = data.get('message')

    username, matched_name = resolve_username(spoken_name)
    if not username:
        return jsonify({"status": "failed", "error": "No matching follower found"}), 404

    try:
        user_id = cl.user_id_from_username(username)
        cl.direct_send(message, [user_id])
        return jsonify({"status": "sent", "to": matched_name})
    except Exception as e:
        return jsonify({"status": "failed", "error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)

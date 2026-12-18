from uuid import uuid4

from flask import Flask, jsonify, request
from chatterbot import ChatBot

# Chatbot instance with name, add "read_only=True" to prevent training
chatbot = ChatBot(
    "GalacticGPT",
    read_only=True,
    logic_adapters=[
        {
            "import_path": "chatterbot.logic.BestMatch",
            "default_response": "It looks like the thing you are looking for does not exist.",
            "maximum_similarity_threshold": 0.70,
        }
    ]
)

# Flask app instance
app = Flask(__name__)

# List of exit conditions
exit_conditions = (":q", ":quit", ":exit", ":Q")

@app.route("/", methods=["GET"])
def intro():
    """
    Handle the initial connection and display the intro message.
    """
    intro_text = r"""
    ╔═══════════════════════════════════════════════════════════════════════════════════════════╗
    ║                                                                                           ║
    ║                                                                                           ║
    ║   ██████╗  █████╗ ██╗      █████╗  ██████╗████████╗██╗ ██████╗ ██████╗ ██████╗ ████████╗  ║
    ║  ██╔════╝ ██╔══██╗██║     ██╔══██╗██╔════╝╚══██╔══╝██║██╔════╝██╔════╝ ██╔══██╗╚══██╔══╝  ║
    ║  ██║  ███╗███████║██║     ███████║██║        ██║   ██║██║     ██║  ███╗██████╔╝   ██║     ║
    ║  ██║   ██║██╔══██║██║     ██╔══██║██║        ██║   ██║██║     ██║   ██║██╔═══╝    ██║     ║
    ║  ╚██████╔╝██║  ██║███████╗██║  ██║╚██████╗   ██║   ██║╚██████╗╚██████╔╝██║        ██║     ║
    ║   ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝ ╚═════╝   ╚═╝   ╚═╝ ╚═════╝ ╚═════╝ ╚═╝        ╚═╝     ║
    ║                                                                                           ║
    ║===========================================================================================║
    ║                      Devout yourself to the Empire with GalacticGPT!                      ║
    ║===========================================================================================║
    ║                   Type ':q', ':quit', or ':exit' to end the conversation.                 ║
    ╚═══════════════════════════════════════════════════════════════════════════════════════════╝
    """
    response = jsonify({"intro": intro_text})
    if not request.cookies.get("conversation_id"):
        response.set_cookie(
            "conversation_id",
            get_conversation_id(),
            httponly=True,
            samesite="Lax",
        )
    return response

def send_chatbot_message(message, conversation_id):
    """
    Send a message to the chatbot in the given conversation.
    """
    # Preprocess the message if needed
    preprocessed_message = message.lower()
    response = chatbot.get_response(
        preprocessed_message,
        conversation_id=conversation_id,
    )
    return response

def get_conversation_id():
    """
    Return the conversation ID associated with this client's session cookie.
    """
    return request.cookies.get("conversation_id") or uuid4().hex

@app.route("/", methods=["POST"])
def chat():
    """
    Handle a chat message in this client's conversation.
    """
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "")
    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    conversation_id = get_conversation_id()
    response = send_chatbot_message(user_message, conversation_id)
    result = jsonify({"response": str(response)})
    if not request.cookies.get("conversation_id"):
        result.set_cookie(
            "conversation_id",
            conversation_id,
            httponly=True,
            samesite="Lax",
        )
    return result

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
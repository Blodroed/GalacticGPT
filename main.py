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
    return jsonify({"intro": intro_text})

def send_chatbot_message(message):
    """
    Send a message to the chatbot and return the response.
    """
    # Preprocess the message if needed
    preprocessed_message = message.lower()
    response = chatbot.get_response(preprocessed_message)
    return response

@app.route("/", methods=["POST"])
def chat():
    """
    Handle a persistent chat session with the chatbot.
    """
    user_message = request.json.get("message", "")
    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    response = chatbot.get_response(user_message.lower())
    return jsonify({"response": str(response)})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
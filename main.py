from flask import Flask, jsonify, request
from chatterbot import ChatBot
from chatterbot.trainers import JsonFileTrainer
from chatterbot.trainers import ListTrainer
import json
import os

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


# Set up custom empire training
def train_chatbot_with_json(chatbot, json_file):
    json_trainer = JsonFileTrainer(chatbot)
    # Override the field_map to exclude 'created_at'
    json_trainer.field_map = {
        "text": "text",
        "tags": "tags",
        "in_response_to": "in_response_to",
    }
    print(f"Resolved JSON file path: {json_file}")
    if not os.path.exists(json_file):
        print(f"File {json_file} not found. Please ensure the file exists.")
    else:
        print(f"File {json_file} exists.")
        json_trainer.train(json_file)


# A janky solution to train with the JSON file
def list_train_json(chatbot, json_folder):
    if not os.path.exists(json_folder):
        print(f"Folder {json_folder} not found. Please ensure the folder exists.")
        return

    for file_name in os.listdir(json_folder):
        if file_name.endswith(".json"):
            json_file = os.path.join(json_folder, file_name)
            print(f"Training with file: {json_file}")
            with open(json_file, "r") as file:
                data = json.load(file)
                for element in data.get("conversation", []):
                    if "in_response_to" in element and "text" in element:
                        list_trainer = ListTrainer(chatbot)
                        # Preprocess both 'in_response_to' and 'text'
                        in_response_to = element["in_response_to"].lower()
                        text = element["text"]
                        list_trainer.train([in_response_to, text])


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
    
    if user_message == ":train":
        # Train the chatbot with the JSON file
        json_file = "./data/"
        print(f"Resolved JSON file path: {json_file}")
        list_train_json(chatbot, json_file)
        return jsonify({"response": "Training completed!"})

    response = chatbot.get_response(user_message.lower())
    return jsonify({"response": str(response)})

if __name__ == "__main__":
    app.run(debug=True)
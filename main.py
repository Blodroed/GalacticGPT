from chatterbot import ChatBot
from chatterbot.trainers import JsonFileTrainer
from chatterbot.trainers import ListTrainer
import json
import os

# Chatbot instance with name, add "read_only=True" to prevent training
chatbot = ChatBot(
    "GalacticGPT",
    logic_adapters=[
        {
            "import_path": "chatterbot.logic.BestMatch",
            "default_response": "It looks like the thing you are looking for does not exist.",
            "maximum_similarity_threshold": 0.70,
        }
    ],
)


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


def display_intro():
    intro = r"""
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
    print(intro)


if __name__ == "__main__":
    display_intro()
    print("Do you wish to train the chatbot? (y/n)")
    train = input().strip().lower()
    if train == "y":
        print("Training the chatbot...")
        # Train the chatbot with the JSON file
        json_file = "./data/"
        print(f"Resolved JSON file path: {json_file}")
        # if not os.path.exists(json_file):
        #     print(f"File {json_file} not found. Please ensure the file exists.")
        # else:
        #     print(f"File {json_file} exists.")
        list_train_json(chatbot, json_file)
    elif train == "n":
        print("Skipping training.")
    else:
        print("Invalid input. Skipping training.")

    while True:
        query = input("> ")
        if query in exit_conditions:
            print("Closing GalacticGPT. Hail the Empire!")
            break
        else:
            print(f"⚫ {chatbot.get_response(query.lower())}")

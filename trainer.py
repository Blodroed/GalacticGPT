from chatterbot import ChatBot
from chatterbot.trainers import JsonFileTrainer, ListTrainer
import os
import json

# Path to the SQLite database
DATABASE_PATH = "db.sqlite3"

def wipe_database():
    """
    Wipe the SQLite database by deleting the file.
    """
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
        print(f"Database {DATABASE_PATH} has been wiped.")
    else:
        print(f"No database found at {DATABASE_PATH} to wipe.")

def train_with_json_file(chatbot, json_file):
    """
    Train the chatbot with a single JSON file.
    """
    if not os.path.exists(json_file):
        print(f"File {json_file} not found. Please ensure the file exists.")
        return

    print(f"Training with file: {json_file}")
    json_trainer = JsonFileTrainer(chatbot)
    json_trainer.field_map = {
        "text": "text",
        "tags": "tags",
        "in_response_to": "in_response_to",
    }
    json_trainer.train(json_file)
    print(f"Training completed for file: {json_file}")


def train_with_json_folder(chatbot, folder_path):
    """
    Train the chatbot with all JSON files in a folder.
    """
    if not os.path.exists(folder_path):
        print(f"Folder {folder_path} not found. Please ensure the folder exists.")
        return

    for file_name in os.listdir(folder_path):
        if file_name.endswith(".json"):
            json_file = os.path.join(folder_path, file_name)
            train_with_list(chatbot, json_file)


def train_with_list(chatbot, json_file):
    """
    Train the chatbot using a list-based approach with a JSON file.
    """
    if not os.path.exists(json_file):
        print(f"File {json_file} not found. Please ensure the file exists.")
        return

    print(f"Training with file: {json_file}")
    with open(json_file, "r") as file:
        data = json.load(file)
        for element in data.get("conversation", []):
            if "in_response_to" in element and "text" in element:
                list_trainer = ListTrainer(chatbot)
                in_response_to = element["in_response_to"].lower()
                text = element["text"]
                list_trainer.train([in_response_to, text])
    print(f"List-based training completed for file: {json_file}")


if __name__ == "__main__":
    print("Welcome to GalacticGPT Trainer!")
    
    # Ask if the user wants to wipe the database
    wipe_choice = input("Do you want to wipe the database before training? (yes/no): ").strip().lower()
    if wipe_choice in ["yes", "y"]:
        wipe_database()

    # Initialize the chatbot after the database wipe decision
    chatbot = ChatBot(
        "GalacticGPT",
        storage_adapter="chatterbot.storage.SQLStorageAdapter",
        database_uri=f"sqlite:///{DATABASE_PATH}",
        read_only=False,  # Allow training
        logic_adapters=[
            {
                "import_path": "chatterbot.logic.BestMatch",
                "default_response": "It looks like the thing you are looking for does not exist.",
                "maximum_similarity_threshold": 0.70,
            }
        ]
    )

    print("1. Train with a single JSON file")
    print("2. Train with all JSON files in a folder")
    print("3. Train with a list-based approach (single JSON file)")
    choice = input("Enter your choice (1/2/3): ").strip()

    if choice == "1":
        json_file = input("Enter the path to the JSON file: ").strip()
        train_with_json_file(chatbot, json_file)
    elif choice == "2":
        folder_path = input("Enter the path to the folder containing JSON files: ").strip()
        train_with_json_folder(chatbot, folder_path)
    elif choice == "3":
        json_file = input("Enter the path to the JSON file: ").strip()
        train_with_list(chatbot, json_file)
    else:
        print("Invalid choice. Exiting.")
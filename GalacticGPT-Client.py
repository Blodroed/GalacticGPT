import requests

def main():
    # Ask the user for the server IP and port
    print("Welcome to GalacticGPT Client!")
    server_ip = input("Enter the server IP (default: 127.0.0.1): ").strip() or "127.0.0.1"
    server_port = input("Enter the server port (default: 5000): ").strip() or "5000"
    base_url = f"http://{server_ip}:{server_port}/"
    client = requests.Session()

    # Fetch and display the intro text
    try:
        response = client.get(base_url)
        if response.status_code == 200:
            intro_text = response.json().get("intro", "")
            print(intro_text)
        else:
            print("Failed to fetch intro text from the server.")
            return
    except requests.exceptions.ConnectionError:
        print("Error: Unable to connect to the Flask server. Is it running?")
        return

    # Start the chat loop
    while True:
        user_input = input("> ")
        if user_input.lower() in [":q", ":quit", ":exit"]:
            print("Closing GalacticGPT. Hail the Empire!")
            break

        # Send the user input to the chatbot
        try:
            response = client.post(base_url, json={"message": user_input})
            if response.status_code == 200:
                chatbot_response = response.json().get("response", "No response from chatbot.")
                print(f"⭕ {chatbot_response}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except requests.exceptions.ConnectionError:
            print("Error: Unable to connect to the Flask server. Is it still running?")
            break

if __name__ == "__main__":
    main()
import unittest
from unittest.mock import patch

import main


class ChatSessionTests(unittest.TestCase):
    def test_clients_keep_separate_conversations(self):
        conversations = []

        class FakeChatBot:
            def get_response(self, message, conversation_id):
                conversations.append((message, conversation_id))
                return "reply"

        first_client = main.app.test_client()
        second_client = main.app.test_client()

        with patch.object(main, "chatbot", FakeChatBot()):
            first_client.get("/")
            second_client.get("/")
            first_client.post("/", json={"message": "First"})
            first_client.post("/", json={"message": "Again"})
            second_client.post("/", json={"message": "Second"})

        self.assertEqual(len(conversations), 3)
        self.assertEqual(conversations[0][0], "first")
        self.assertEqual(conversations[1][0], "again")
        self.assertEqual(conversations[2][0], "second")
        self.assertEqual(conversations[0][1], conversations[1][1])
        self.assertNotEqual(conversations[0][1], conversations[2][1])


if __name__ == "__main__":
    unittest.main()

import socket
import threading
import json
from user_manager import UserManager
from poll_manager import PollManager

class ChatServer:
    def __init__(self, host, port, admin_password):
        self.host = host
        self.port = port
        self.admin_password = admin_password
        self.clients = {}
        self.user_manager = UserManager()
        self.poll_manager = PollManager()

    def broadcast(self, message):
        for conn in self.clients.values():
            conn.send(message.encode())

    def handle_client(self, conn):
        username = None
        try:
            raw = conn.recv(1024).decode()
            if not raw:
                conn.close()
                return

            login = json.loads(raw)
            username = login["username"]
            password = login["password"]

            if not self.user_manager.authenticate(username, password):
                conn.send(json.dumps({
                    "type": "login",
                    "success": False
                }).encode())
                conn.close()
                return

            is_admin = password == self.admin_password
            self.clients[username] = conn

            conn.send(json.dumps({
                "type": "login",
                "success": True,
                "admin": is_admin
            }).encode())

            while True:
                data = json.loads(conn.recv(4096).decode())

                if data["type"] == "chat":
                    self.broadcast(f"{username}: {data['text']}")

                elif data["type"] == "create_poll" and is_admin:
                    poll = self.poll_manager.create_poll(
                        data["question"],
                        data["options"]
                    )
                    self.broadcast(json.dumps(poll))

                elif data["type"] == "vote":
                    poll = self.poll_manager.get_poll()
                    if poll:
                        chat_name = f"{poll['question']} - {data['answer']}"
                        conn.send(json.dumps({
                            "type": "join_chat",
                            "chat": chat_name
                        }).encode())

        except:
            if username in self.clients:
                del self.clients[username]
            conn.close()

    def start(self):
        server = socket.socket()
        server.bind((self.host, self.port))
        server.listen()
        print("Server running")

        while True:
            conn, _ = server.accept()
            threading.Thread(
                target=self.handle_client,
                args=(conn,),
                daemon=True
            ).start()

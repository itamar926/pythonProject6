from server_core import ChatServer

HOST = "127.0.0.1"
PORT = 5000
ADMIN_PASSWORD = "admin123"

server = ChatServer(HOST, PORT, ADMIN_PASSWORD)
server.start()

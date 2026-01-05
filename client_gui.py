import socket
import threading
import json
import tkinter as tk
from tkinter import simpledialog, messagebox

class ChatClientGUI:
    def __init__(self, host, port):
        self.sock = socket.socket()
        self.sock.connect((host, port))

        self.username = simpledialog.askstring("Login", "Username:")
        self.password = simpledialog.askstring("Login", "Password:", show="*")

        self.sock.send(json.dumps({
            "username": self.username,
            "password": self.password
        }).encode())

        raw = self.sock.recv(1024).decode()
        if not raw:
            messagebox.showerror("Error", "No response from server")
            exit()

        response = json.loads(raw)
        if not response.get("success"):
            messagebox.showerror("Error", "Login failed")
            exit()

        self.is_admin = response.get("admin", False)

        self.root = tk.Tk()
        self.root.title("Chat")

        self.chat = tk.Text(self.root, width=60, height=20)
        self.chat.pack()

        self.entry = tk.Entry(self.root, width=50)
        self.entry.pack(side=tk.LEFT)

        tk.Button(self.root, text="Send", command=self.send).pack(side=tk.LEFT)

        if self.is_admin:
            tk.Button(self.root, text="Create Poll", command=self.create_poll).pack()

        threading.Thread(target=self.listen, daemon=True).start()
        self.root.mainloop()

    def send(self):
        self.sock.send(json.dumps({
            "type": "chat",
            "text": self.entry.get()
        }).encode())
        self.entry.delete(0, tk.END)

    def create_poll(self):
        question = simpledialog.askstring("Poll", "Question:")
        options = simpledialog.askstring("Poll", "Options (comma separated):")
        self.sock.send(json.dumps({
            "type": "create_poll",
            "question": question,
            "options": options.split(",")
        }).encode())

    def listen(self):
        while True:
            try:
                msg = self.sock.recv(4096).decode()
                if msg.startswith("{"):
                    data = json.loads(msg)
                    if data["type"] == "poll":
                        answer = simpledialog.askstring(
                            "Poll",
                            data["question"] + "\n" + ", ".join(data["options"])
                        )
                        self.sock.send(json.dumps({
                            "type": "vote",
                            "answer": answer
                        }).encode())
                    elif data["type"] == "join_chat":
                        self.chat.insert(tk.END, f"נכנסת לצ'אט: {data['chat']}\n")
                else:
                    self.chat.insert(tk.END, msg + "\n")
            except:
                break

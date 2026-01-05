import json
import hashlib

class UserManager:
    def __init__(self, filename="users.json"):
        self.filename = filename
        self.users = self.load_users()

    def load_users(self):
        try:
            with open(self.filename, "r") as f:
                return json.load(f)
        except:
            return {}

    def save_users(self):
        with open(self.filename, "w") as f:
            json.dump(self.users, f)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def authenticate(self, username, password):
        hashed = self.hash_password(password)
        if username not in self.users:
            self.users[username] = hashed
            self.save_users()
            return True
        return self.users[username] == hashed

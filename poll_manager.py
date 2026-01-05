class PollManager:
    def __init__(self):
        self.current_poll = None

    def create_poll(self, question, options):
        self.current_poll = {
            "type": "poll",
            "question": question,
            "options": options
        }
        return self.current_poll

    def get_poll(self):
        return self.current_poll

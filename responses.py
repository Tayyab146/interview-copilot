class Responses:
    """One session. Follow the newest answer until the user moves back."""
    def __init__(self):
        self.clear()

    def clear(self):
        self.items = []
        self.index = -1
        self.stream = None

    @property
    def latest(self):
        return self.index == len(self.items) - 1

    @property
    def visible(self):
        return self.items[self.index] if self.items else ''

    def append(self, stream, token):
        if not token:
            return False
        following = self.latest
        if stream is not self.stream:
            if not token.strip():
                return False
            self.stream = stream
            self.items.append(token)
            if following:
                self.index += 1
        else:
            self.items[-1] += token
        return following

    def move(self, step):
        if self.items:
            self.index = min(len(self.items)-1, max(0, self.index+step))

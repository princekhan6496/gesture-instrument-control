from queue import Queue

class ControlQueue:
    def __init__(self):
        self.q = Queue()

    def push(self, data):
        self.q.put(data)

    def latest(self):
        latest = None
        while not self.q.empty():
            latest = self.q.get()
        return latest
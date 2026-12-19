
import time

class RateLimiter:

    def __init__(self, max_runs=5, time_window=60):
        self.max_runs = max_runs
        self.time_window = time_window
        self.user_runs = {}

    def allow_run(self, user_id):

        current_time = time.time()

        if user_id not in self.user_runs:
            self.user_runs[user_id] = []

        self.user_runs[user_id] = [
            t for t in self.user_runs[user_id]
            if current_time - t < self.time_window
        ]

        if len(self.user_runs[user_id]) >= self.max_runs:
            return False

        self.user_runs[user_id].append(current_time)
        return True
import os
import json


class Leaderboard:
    def __init__(self, filename="leaderboard.json"):
        self.filename = filename
        self.max_entries = 10
        self.entries = []
        self.load()
        
    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.entries = data.get('entries', [])
            except (json.JSONDecodeError, IOError):
                self.entries = []
        else:
            self.entries = []
            
    def save(self):
        try:
            with open(self.filename, 'w') as f:
                json.dump({'entries': self.entries}, f, indent=2)
        except IOError:
            pass
            
    def add_entry(self, player_name, total_time, best_lap):
        entry = {
            'name': player_name,
            'total_time': total_time,
            'best_lap': best_lap
        }
        
        self.entries.append(entry)
        self.entries.sort(key=lambda x: x['total_time'])
        self.entries = self.entries[:self.max_entries]
        self.save()
        
        return self.entries.index(entry) + 1
        
    def get_rank(self, total_time):
        for i, entry in enumerate(self.entries):
            if total_time < entry['total_time']:
                return i + 1
        return len(self.entries) + 1
        
    def format_time(self, seconds):
        if seconds is None:
            return "--:--.---"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        millis = int((seconds * 1000) % 1000)
        return f"{minutes:02d}:{secs:02d}.{millis:03d}"
        
    def clear(self):
        self.entries = []
        self.save()

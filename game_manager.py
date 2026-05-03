import pygame
import time
from config import NUM_LAPS


class GameManager:
    def __init__(self):
        self.current_lap = 0
        self.max_laps = NUM_LAPS
        self.lap_times = []
        self.current_lap_start_time = None
        self.best_lap_time = None
        self.total_time = 0
        
        self.game_started = False
        self.game_finished = False
        self.is_paused = False
        
        self.start_countdown = 3
        self.countdown_start_time = None
        
    def start_countdown_timer(self):
        self.countdown_start_time = time.time()
        
    def update_countdown(self):
        if self.countdown_start_time is None:
            return None
            
        elapsed = time.time() - self.countdown_start_time
        remaining = self.start_countdown - elapsed
        
        if remaining <= 0:
            self.start_game()
            return "GO"
        else:
            return str(int(remaining) + 1)
            
    def start_game(self):
        self.game_started = True
        self.current_lap = 0
        self.lap_times = []
        self.current_lap_start_time = time.time()
        self.game_finished = False
        self.total_time = 0
        
    def complete_lap(self):
        if not self.game_started or self.game_finished:
            return
            
        if self.current_lap_start_time is not None:
            lap_time = time.time() - self.current_lap_start_time
            self.lap_times.append(lap_time)
            self.total_time += lap_time
            
            if self.best_lap_time is None or lap_time < self.best_lap_time:
                self.best_lap_time = lap_time
                
        self.current_lap += 1
        
        if self.current_lap >= self.max_laps:
            self.game_finished = True
            return True
        else:
            self.current_lap_start_time = time.time()
            return False
            
    def get_current_lap_time(self):
        if self.current_lap_start_time is None:
            return 0
        return time.time() - self.current_lap_start_time
        
    def format_time(self, seconds):
        if seconds is None:
            return "--:--.---"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        millis = int((seconds * 1000) % 1000)
        return f"{minutes:02d}:{secs:02d}.{millis:03d}"
        
    def reset(self):
        self.current_lap = 0
        self.lap_times = []
        self.current_lap_start_time = None
        self.best_lap_time = None
        self.total_time = 0
        self.game_started = False
        self.game_finished = False
        self.is_paused = False
        self.countdown_start_time = None
        
    def toggle_pause(self):
        self.is_paused = not self.is_paused

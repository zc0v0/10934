import pygame
import math
from config import (
    TRACK_COLOR, ROAD_MARKING_COLOR, GRASS_COLOR, BARRIER_COLOR,
    SCREEN_WIDTH, SCREEN_HEIGHT
)


class Track:
    def __init__(self):
        self.road_width = 60
        self.track_points = [
            (200, 100),
            (600, 100),
            (700, 200),
            (700, 400),
            (600, 500),
            (400, 500),
            (300, 400),
            (300, 200),
            (200, 100)
        ]
        
        self.barriers = [
            {'x': 550, 'y': 150, 'width': 30, 'height': 20},
            {'x': 650, 'y': 300, 'width': 20, 'height': 40},
            {'x': 500, 'y': 450, 'width': 30, 'height': 20},
            {'x': 350, 'y': 450, 'width': 20, 'height': 40},
            {'x': 350, 'y': 250, 'width': 30, 'height': 20},
        ]
        
        self.checkpoints = self._create_checkpoints()
        self.start_line = self.checkpoints[0]
        
    def _create_checkpoints(self):
        checkpoints = []
        num_points = len(self.track_points)
        
        for i in range(num_points - 1):
            x1, y1 = self.track_points[i]
            x2, y2 = self.track_points[i + 1]
            
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            
            dx = x2 - x1
            dy = y2 - y1
            length = math.sqrt(dx * dx + dy * dy)
            if length > 0:
                dx /= length
                dy /= length
                perp_dx = -dy
                perp_dy = dx
            else:
                perp_dx = 0
                perp_dy = 1
                
            checkpoints.append({
                'x': mid_x,
                'y': mid_y,
                'dir_x': perp_dx,
                'dir_y': perp_dy,
                'index': i,
                'passed': False
            })
            
        return checkpoints
        
    def get_track_bounds(self):
        min_x = min(p[0] for p in self.track_points) - self.road_width
        max_x = max(p[0] for p in self.track_points) + self.road_width
        min_y = min(p[1] for p in self.track_points) - self.road_width
        max_y = max(p[1] for p in self.track_points) + self.road_width
        return min_x, max_x, min_y, max_y
        
    def is_on_track(self, x, y):
        min_dist = float('inf')
        
        for i in range(len(self.track_points) - 1):
            x1, y1 = self.track_points[i]
            x2, y2 = self.track_points[i + 1]
            
            dist = self._point_to_segment_distance(x, y, x1, y1, x2, y2)
            min_dist = min(min_dist, dist)
            
        return min_dist <= self.road_width / 2
        
    def _point_to_segment_distance(self, px, py, x1, y1, x2, y2):
        dx = x2 - x1
        dy = y2 - y1
        
        length_sq = dx * dx + dy * dy
        
        if length_sq == 0:
            return math.sqrt((px - x1) ** 2 + (py - y1) ** 2)
            
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / length_sq))
        
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy
        
        return math.sqrt((px - closest_x) ** 2 + (py - closest_y) ** 2)
        
    def check_barrier_collision(self, car_corners):
        for barrier in self.barriers:
            barrier_rect = pygame.Rect(
                barrier['x'], barrier['y'],
                barrier['width'], barrier['height']
            )
            
            for corner in car_corners:
                if barrier_rect.collidepoint(corner):
                    return True
                    
        return False
        
    def check_checkpoint(self, car_x, car_y, car_angle):
        next_checkpoint_idx = None
        for i, cp in enumerate(self.checkpoints):
            if not cp['passed']:
                next_checkpoint_idx = i
                break
                
        if next_checkpoint_idx is None:
            return None
            
        cp = self.checkpoints[next_checkpoint_idx]
        
        to_car_x = car_x - cp['x']
        to_car_y = car_y - cp['y']
        
        dist = math.sqrt(to_car_x * to_car_x + to_car_y * to_car_y)
        
        if dist < 50:
            dot = to_car_x * cp['dir_x'] + to_car_y * cp['dir_y']
            
            if next_checkpoint_idx == 0:
                all_passed = all(c['passed'] for c in self.checkpoints[1:])
                if all_passed and dot > 0:
                    cp['passed'] = True
                    return 'lap_complete'
            else:
                if dot > 0:
                    cp['passed'] = True
                    return 'checkpoint'
                    
        return None
        
    def reset_checkpoints(self):
        for cp in self.checkpoints:
            cp['passed'] = False
            
    def draw(self, screen, camera_x=0, camera_y=0):
        min_x, max_x, min_y, max_y = self.get_track_bounds()
        bg_rect = pygame.Rect(
            min_x - camera_x, min_y - camera_y,
            max_x - min_x, max_y - min_y
        )
        pygame.draw.rect(screen, GRASS_COLOR, bg_rect)
        
        for i in range(len(self.track_points) - 1):
            x1, y1 = self.track_points[i]
            x2, y2 = self.track_points[i + 1]
            
            pygame.draw.line(screen, TRACK_COLOR,
                            (x1 - camera_x, y1 - camera_y),
                            (x2 - camera_x, y2 - camera_y),
                            self.road_width)
                            
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            dx = x2 - x1
            dy = y2 - y1
            length = math.sqrt(dx * dx + dy * dy)
            
            if length > 0:
                num_dashes = int(length / 20)
                for j in range(num_dashes):
                    t = j / num_dashes
                    dash_x = x1 + dx * t
                    dash_y = y1 + dy * t
                    
                    pygame.draw.circle(screen, ROAD_MARKING_COLOR,
                                      (int(dash_x - camera_x), int(dash_y - camera_y)),
                                      3)
                                      
        for barrier in self.barriers:
            pygame.draw.rect(screen, BARRIER_COLOR,
                           (barrier['x'] - camera_x, barrier['y'] - camera_y,
                            barrier['width'], barrier['height']))
            pygame.draw.rect(screen, (255, 255, 255),
                           (barrier['x'] - camera_x, barrier['y'] - camera_y,
                            barrier['width'], barrier['height']), 1)
                            
        start_x = self.start_line['x']
        start_y = self.start_line['y']
        
        for i in range(8):
            offset = (i - 4) * 8
            color = (255, 255, 255) if i % 2 == 0 else (0, 0, 0)
            pygame.draw.rect(screen, color,
                           (start_x - camera_x - 3,
                            start_y - camera_y + offset,
                            6, 8))

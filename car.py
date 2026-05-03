import pygame
import math
from config import (
    CAR_WIDTH, CAR_HEIGHT, CAR_COLOR, CAR_MAX_SPEED,
    CAR_ACCELERATION, CAR_FRICTION, CAR_TURN_SPEED,
    CAR_DRIFT_FACTOR
)


class Car:
    def __init__(self, x, y, angle=0):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 0
        self.velocity_x = 0
        self.velocity_y = 0
        
        self.width = CAR_WIDTH
        self.height = CAR_HEIGHT
        self.color = CAR_COLOR
        
        self.is_drifting = False
        self.drift_angle = 0
        self.acceleration = CAR_ACCELERATION
        self.max_speed = CAR_MAX_SPEED
        self.friction = CAR_FRICTION
        self.turn_speed = CAR_TURN_SPEED
        self.drift_factor = CAR_DRIFT_FACTOR
        
    def update(self, keys):
        accelerating = False
        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.speed += self.acceleration
            accelerating = True
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed -= self.acceleration * 0.5
            accelerating = True
            
        if self.speed > self.max_speed:
            self.speed = self.max_speed
        if self.speed < -self.max_speed * 0.5:
            self.speed = -self.max_speed * 0.5
            
        if not accelerating:
            self.speed *= self.friction
            
        if abs(self.speed) > 0.1:
            turn_factor = self.turn_speed * (self.speed / self.max_speed)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.angle -= turn_factor
                self.is_drifting = True
                self.drift_angle = max(self.drift_angle - 0.1, -0.3)
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.angle += turn_factor
                self.is_drifting = True
                self.drift_angle = min(self.drift_angle + 0.1, 0.3)
            else:
                self.is_drifting = False
                self.drift_angle *= 0.9
                
        if self.is_drifting:
            forward_x = math.cos(math.radians(self.angle)) * self.speed
            forward_y = math.sin(math.radians(self.angle)) * self.speed
            drift_x = math.cos(math.radians(self.angle + 90)) * self.speed * self.drift_factor * self.drift_angle
            drift_y = math.sin(math.radians(self.angle + 90)) * self.speed * self.drift_factor * self.drift_angle
            
            self.velocity_x = (forward_x + drift_x) * 0.8 + self.velocity_x * 0.2
            self.velocity_y = (forward_y + drift_y) * 0.8 + self.velocity_y * 0.2
        else:
            target_velocity_x = math.cos(math.radians(self.angle)) * self.speed
            target_velocity_y = math.sin(math.radians(self.angle)) * self.speed
            self.velocity_x = target_velocity_x * 0.3 + self.velocity_x * 0.7
            self.velocity_y = target_velocity_y * 0.3 + self.velocity_y * 0.7
            
        self.x += self.velocity_x
        self.y += self.velocity_y
        
    def get_rect(self):
        return pygame.Rect(
            self.x - self.width / 2,
            self.y - self.height / 2,
            self.width,
            self.height
        )
        
    def get_corners(self):
        corners = []
        half_width = self.width / 2
        half_height = self.height / 2
        
        corners_rel = [
            (-half_width, -half_height),
            (half_width, -half_height),
            (half_width, half_height),
            (-half_width, half_height)
        ]
        
        for dx, dy in corners_rel:
            rotated_dx = dx * math.cos(math.radians(self.angle)) - dy * math.sin(math.radians(self.angle))
            rotated_dy = dx * math.sin(math.radians(self.angle)) + dy * math.cos(math.radians(self.angle))
            corners.append((self.x + rotated_dx, self.y + rotated_dy))
            
        return corners
        
    def draw(self, screen, camera_x=0, camera_y=0):
        corners = self.get_corners()
        draw_corners = [(x - camera_x, y - camera_y) for x, y in corners]
        
        pygame.draw.polygon(screen, self.color, draw_corners)
        pygame.draw.polygon(screen, (255, 255, 255), draw_corners, 1)
        
        if self.is_drifting and abs(self.speed) > 2:
            for i in range(3):
                drift_x = self.x - math.cos(math.radians(self.angle)) * (i * 5)
                drift_y = self.y - math.sin(math.radians(self.angle)) * (i * 5)
                pygame.draw.circle(screen, (200, 200, 200), 
                                   (int(drift_x - camera_x), int(drift_y - camera_y)), 2 - i * 0.5)

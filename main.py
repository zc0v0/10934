import pygame
import sys
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW, ORANGE, LIGHT_GRAY
)
from car import Car
from track import Track
from game_manager import GameManager
from leaderboard import Leaderboard


class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        
        self.clock = pygame.time.Clock()
        
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 72)
        
        self.reset_game()
        
        self.leaderboard = Leaderboard()
        
        self.state = 'menu'
        
    def reset_game(self):
        self.track = Track()
        self.car = Car(
            self.track.start_line['x'],
            self.track.start_line['y'],
            angle=0
        )
        self.game_manager = GameManager()
        
        self.camera_x = 0
        self.camera_y = 0
        
        self.player_name = "Player"
        self.name_input_active = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if self.state == 'menu':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.start_new_game()
                    elif event.key == pygame.K_l:
                        self.state = 'leaderboard'
                        
            elif self.state == 'countdown':
                pass
                
            elif self.state == 'playing':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.game_manager.toggle_pause()
                        
            elif self.state == 'paused':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.game_manager.toggle_pause()
                        self.state = 'playing'
                    elif event.key == pygame.K_ESCAPE:
                        self.state = 'menu'
                        
            elif self.state == 'gameover':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if self.name_input_active:
                            self.leaderboard.add_entry(
                                self.player_name,
                                self.game_manager.total_time,
                                self.game_manager.best_lap_time
                            )
                            self.name_input_active = False
                            self.state = 'leaderboard'
                        else:
                            self.name_input_active = True
                    elif event.key == pygame.K_ESCAPE:
                        self.state = 'menu'
                        
                if self.name_input_active and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    elif event.key == pygame.K_SPACE:
                        self.player_name += " "
                    elif event.unicode.isalnum() and len(self.player_name) < 10:
                        self.player_name += event.unicode
                        
            elif self.state == 'leaderboard':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        self.state = 'menu'
                        
    def start_new_game(self):
        self.reset_game()
        self.game_manager.start_countdown_timer()
        self.state = 'countdown'
        
    def update(self):
        keys = pygame.key.get_pressed()
        
        if self.state == 'countdown':
            countdown_status = self.game_manager.update_countdown()
            if countdown_status == "GO":
                self.state = 'playing'
                self.track.reset_checkpoints()
                
        elif self.state == 'playing':
            if not self.game_manager.is_paused:
                prev_x = self.car.x
                prev_y = self.car.y
                prev_speed = self.car.speed
                prev_angle = self.car.angle
                
                self.car.update(keys)
                
                car_corners = self.car.get_corners()
                
                if self.track.check_barrier_collision(car_corners):
                    self.car.x = prev_x
                    self.car.y = prev_y
                    self.car.speed = -prev_speed * 0.5
                    self.car.angle = prev_angle
                    
                elif not self.track.is_on_track(self.car.x, self.car.y):
                    if self.car.speed > 2:
                        self.car.speed *= 0.98
                        
                checkpoint_status = self.track.check_checkpoint(
                    self.car.x, self.car.y, self.car.angle
                )
                
                if checkpoint_status == 'lap_complete':
                    is_finished = self.game_manager.complete_lap()
                    self.track.reset_checkpoints()
                    
                    if is_finished:
                        self.state = 'gameover'
                        self.player_name = "Player"
                        self.name_input_active = False
                        
                self.camera_x = self.car.x - SCREEN_WIDTH // 2
                self.camera_y = self.car.y - SCREEN_HEIGHT // 2
            else:
                self.state = 'paused'
                
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.state == 'menu':
            self.draw_menu()
        elif self.state == 'countdown':
            self.draw_playing()
            self.draw_countdown()
        elif self.state == 'playing' or self.state == 'paused':
            self.draw_playing()
            if self.state == 'paused':
                self.draw_pause_overlay()
        elif self.state == 'gameover':
            self.draw_gameover()
        elif self.state == 'leaderboard':
            self.draw_leaderboard()
            
        pygame.display.flip()
        
    def draw_menu(self):
        title_text = self.font_large.render(TITLE, True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        start_text = self.font_medium.render("按 ENTER 开始游戏", True, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(start_text, start_rect)
        
        leaderboard_text = self.font_medium.render("按 L 查看排行榜", True, LIGHT_GRAY)
        leaderboard_rect = leaderboard_text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        self.screen.blit(leaderboard_text, leaderboard_rect)
        
        controls_text = self.font_small.render("控制: WASD 或 方向键 移动 | P 暂停", True, LIGHT_GRAY)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(controls_text, controls_rect)
        
    def draw_playing(self):
        self.track.draw(self.screen, self.camera_x, self.camera_y)
        self.car.draw(self.screen, self.camera_x, self.camera_y)
        self.draw_hud()
        
    def draw_hud(self):
        lap_text = f"圈数: {self.game_manager.current_lap + 1} / {self.game_manager.max_laps}"
        lap_surface = self.font_small.render(lap_text, True, WHITE)
        self.screen.blit(lap_surface, (20, 20))
        
        current_lap_time = self.game_manager.get_current_lap_time()
        time_text = f"当前圈: {self.game_manager.format_time(current_lap_time)}"
        time_surface = self.font_small.render(time_text, True, YELLOW)
        self.screen.blit(time_surface, (20, 50))
        
        if self.game_manager.best_lap_time:
            best_text = f"最佳圈: {self.game_manager.format_time(self.game_manager.best_lap_time)}"
            best_surface = self.font_small.render(best_text, True, GREEN)
            self.screen.blit(best_surface, (20, 80))
            
        if self.game_manager.lap_times:
            for i, lap_time in enumerate(self.game_manager.lap_times):
                lap_history_text = f"第{i+1}圈: {self.game_manager.format_time(lap_time)}"
                lap_history_surface = self.font_small.render(lap_history_text, True, LIGHT_GRAY)
                self.screen.blit(lap_history_surface, (SCREEN_WIDTH - 180, 20 + i * 30))
                
        speed_text = f"速度: {int(abs(self.car.speed) * 10)}"
        speed_surface = self.font_small.render(speed_text, True, ORANGE)
        self.screen.blit(speed_surface, (20, SCREEN_HEIGHT - 40))
        
    def draw_countdown(self):
        countdown_status = self.game_manager.update_countdown()
        if countdown_status:
            if countdown_status == "GO":
                text = self.font_large.render("GO!", True, GREEN)
            else:
                text = self.font_large.render(countdown_status, True, RED)
                
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            self.screen.blit(overlay, (0, 0))
            
            self.screen.blit(text, text_rect)
            
    def draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("暂停", True, YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        resume_text = self.font_medium.render("按 P 继续", True, WHITE)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(resume_text, resume_rect)
        
        menu_text = self.font_medium.render("按 ESC 返回菜单", True, LIGHT_GRAY)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(menu_text, menu_rect)
        
    def draw_gameover(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        title_text = self.font_large.render("比赛完成!", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        total_time_text = f"总时间: {self.game_manager.format_time(self.game_manager.total_time)}"
        total_time_surface = self.font_medium.render(total_time_text, True, YELLOW)
        total_time_rect = total_time_surface.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(total_time_surface, total_time_rect)
        
        if self.game_manager.best_lap_time:
            best_text = f"最佳单圈: {self.game_manager.format_time(self.game_manager.best_lap_time)}"
            best_surface = self.font_medium.render(best_text, True, GREEN)
            best_rect = best_surface.get_rect(center=(SCREEN_WIDTH // 2, 230))
            self.screen.blit(best_surface, best_rect)
            
        for i, lap_time in enumerate(self.game_manager.lap_times):
            lap_text = f"第{i+1}圈: {self.game_manager.format_time(lap_time)}"
            lap_surface = self.font_small.render(lap_text, True, LIGHT_GRAY)
            self.screen.blit(lap_surface, (SCREEN_WIDTH // 2 - 80, 280 + i * 25))
            
        rank = self.leaderboard.get_rank(self.game_manager.total_time)
        if rank <= self.leaderboard.max_entries:
            rank_text = f"您的排名: 第 {rank} 名!"
            rank_surface = self.font_medium.render(rank_text, True, ORANGE)
            rank_rect = rank_surface.get_rect(center=(SCREEN_WIDTH // 2, 380))
            self.screen.blit(rank_surface, rank_rect)
            
            if self.name_input_active:
                name_label = self.font_small.render("输入名字: ", True, WHITE)
                self.screen.blit(name_label, (SCREEN_WIDTH // 2 - 100, 430))
                
                name_surface = self.font_medium.render(self.player_name, True, YELLOW)
                self.screen.blit(name_surface, (SCREEN_WIDTH // 2 - 30, 425))
                
                confirm_text = self.font_small.render("按 ENTER 保存", True, GREEN)
                confirm_rect = confirm_text.get_rect(center=(SCREEN_WIDTH // 2, 480))
                self.screen.blit(confirm_text, confirm_rect)
            else:
                save_text = self.font_medium.render("按 ENTER 保存成绩", True, YELLOW)
                save_rect = save_text.get_rect(center=(SCREEN_WIDTH // 2, 430))
                self.screen.blit(save_text, save_rect)
        else:
            not_rank_text = "未能进入排行榜前10名"
            not_rank_surface = self.font_medium.render(not_rank_text, True, LIGHT_GRAY)
            not_rank_rect = not_rank_surface.get_rect(center=(SCREEN_WIDTH // 2, 430))
            self.screen.blit(not_rank_surface, not_rank_rect)
            
        menu_text = self.font_medium.render("按 ESC 返回菜单", True, LIGHT_GRAY)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        self.screen.blit(menu_text, menu_rect)
        
    def draw_leaderboard(self):
        title_text = self.font_large.render("排行榜", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        header_text = self.font_small.render("排名   名字           总时间           最佳单圈", True, LIGHT_GRAY)
        self.screen.blit(header_text, (100, 120))
        
        pygame.draw.line(self.screen, LIGHT_GRAY, (100, 145), (700, 145), 2)
        
        if not self.leaderboard.entries:
            no_data_text = self.font_medium.render("暂无记录", True, LIGHT_GRAY)
            no_data_rect = no_data_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
            self.screen.blit(no_data_text, no_data_rect)
        else:
            for i, entry in enumerate(self.leaderboard.entries):
                rank = i + 1
                
                if rank == 1:
                    color = YELLOW
                elif rank == 2:
                    color = LIGHT_GRAY
                elif rank == 3:
                    color = ORANGE
                else:
                    color = WHITE
                    
                rank_text = f"{rank:2d}."
                rank_surface = self.font_small.render(rank_text, True, color)
                self.screen.blit(rank_surface, (100, 160 + i * 35))
                
                name_surface = self.font_small.render(entry['name'], True, color)
                self.screen.blit(name_surface, (180, 160 + i * 35))
                
                total_time = self.leaderboard.format_time(entry['total_time'])
                total_surface = self.font_small.render(total_time, True, color)
                self.screen.blit(total_surface, (350, 160 + i * 35))
                
                best_lap = self.leaderboard.format_time(entry['best_lap'])
                best_surface = self.font_small.render(best_lap, True, GREEN if entry['best_lap'] else color)
                self.screen.blit(best_surface, (550, 160 + i * 35))
                
        back_text = self.font_medium.render("按 ESC 或 ENTER 返回", True, LIGHT_GRAY)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, 550))
        self.screen.blit(back_text, back_rect)
        
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()

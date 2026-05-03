import pygame
import sys
import traceback
import math
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    WHITE, BLACK, RED, GREEN, YELLOW, ORANGE, LIGHT_GRAY
)
from car import Car
from track import (
    Track, BOUNDARY_ON_TRACK, BOUNDARY_WARNING,
    BOUNDARY_DANGER, BOUNDARY_OUT_OF_BOUNDS
)
from game_manager import GameManager
from leaderboard import Leaderboard
from font_manager import font_manager


FONT_SMALL = 24
FONT_MEDIUM = 36
FONT_LARGE = 72


class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        
        try:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption(TITLE)
        except Exception as e:
            print(f"初始化显示失败: {e}")
            pygame.quit()
            sys.exit(1)
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.reset_game()
        
        self.leaderboard = Leaderboard()
        
        self.state = 'menu'
        self._last_countdown_status = None
        
        self.boundary_status = BOUNDARY_ON_TRACK
        self.boundary_distance = 0.0
        
    def reset_game(self):
        try:
            self.track = Track()
            self.car = Car(
                self.track.start_line['x'],
                self.track.start_line['y'],
                angle=0
            )
            self.game_manager = GameManager()
        except Exception as e:
            print(f"重置游戏失败: {e}")
            traceback.print_exc()
        
        self.camera_x = 0
        self.camera_y = 0
        
        self.player_name = "Player"
        self.name_input_active = False
        
        self.boundary_status = BOUNDARY_ON_TRACK
        self.boundary_distance = 0.0
        
    def _render_text(self, text, size, color):
        return font_manager.render(text, size, color)
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
                
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
                
            if self.name_input_active and self.state == 'gameover':
                self._handle_name_input(event)
                
    def _handle_keydown(self, event):
        key = event.key
        
        if self.state == 'menu':
            if key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                self.start_new_game()
            elif key == pygame.K_l:
                self.state = 'leaderboard'
                
        elif self.state == 'countdown':
            pass
            
        elif self.state == 'playing':
            if key == pygame.K_p or key == pygame.K_PAUSE:
                self._toggle_pause()
                
        elif self.state == 'paused':
            if key == pygame.K_p or key == pygame.K_PAUSE:
                self._toggle_pause()
            elif key == pygame.K_ESCAPE:
                self.state = 'menu'
                self.game_manager.is_paused = False
                
        elif self.state == 'gameover':
            if key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                if self.name_input_active:
                    if not self.player_name.strip():
                        self.player_name = "Player"
                    try:
                        self.leaderboard.add_entry(
                            self.player_name.strip(),
                            self.game_manager.total_time,
                            self.game_manager.best_lap_time
                        )
                    except Exception as e:
                        print(f"保存排行榜失败: {e}")
                    self.name_input_active = False
                    self.state = 'leaderboard'
                else:
                    self.name_input_active = True
                    self.player_name = ""
            elif key == pygame.K_ESCAPE:
                self.name_input_active = False
                self.state = 'menu'
                
        elif self.state == 'leaderboard':
            if key == pygame.K_ESCAPE or key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                self.state = 'menu'
                
    def _handle_name_input(self, event):
        if event.type != pygame.KEYDOWN:
            return
            
        key = event.key
        
        if key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
        elif key == pygame.K_SPACE:
            if len(self.player_name) < 10:
                self.player_name += " "
        elif event.unicode:
            if len(self.player_name) < 10 and (event.unicode.isalnum() or event.unicode in '_- '):
                self.player_name += event.unicode
                
    def _toggle_pause(self):
        self.game_manager.toggle_pause()
        if self.game_manager.is_paused:
            self.state = 'paused'
        else:
            self.state = 'playing'
            
    def start_new_game(self):
        self.reset_game()
        self.game_manager.start_countdown_timer()
        self.state = 'countdown'
        self._last_countdown_status = None
        
    def _handle_boundary(self):
        prev_status = self.boundary_status
        self.boundary_status, self.boundary_distance = self.track.get_boundary_status(
            self.car.x, self.car.y
        )
        
        if self.boundary_status == BOUNDARY_ON_TRACK:
            pass
            
        elif self.boundary_status == BOUNDARY_WARNING:
            if abs(self.car.speed) > 1:
                self.car.speed *= 0.985
                
        elif self.boundary_status == BOUNDARY_DANGER:
            if abs(self.car.speed) > 0.5:
                self.car.speed *= 0.96
                
        elif self.boundary_status == BOUNDARY_OUT_OF_BOUNDS:
            closest_x, closest_y, dir_x, dir_y = self.track.get_closest_track_point(
                self.car.x, self.car.y
            )
            
            self.car.x = closest_x
            self.car.y = closest_y
            
            angle_to_track = math.degrees(math.atan2(dir_y, dir_x))
            self.car.angle = angle_to_track
            
            self.car.speed = max(self.car.speed * 0.3, 1.0)
            self.car.velocity_x = dir_x * self.car.speed
            self.car.velocity_y = dir_y * self.car.speed
            
            self.boundary_status = BOUNDARY_ON_TRACK
            
    def update(self):
        if not self.running:
            return
            
        keys = pygame.key.get_pressed()
        
        try:
            if self.state == 'countdown':
                countdown_status = self.game_manager.update_countdown()
                self._last_countdown_status = countdown_status
                if countdown_status == "GO":
                    self.state = 'playing'
                    self.track.reset_checkpoints()
                    
            elif self.state == 'playing':
                if not self.game_manager.is_paused:
                    prev_x = self.car.x
                    prev_y = self.car.y
                    prev_speed = self.car.speed
                    prev_angle = self.car.angle
                    prev_vel_x = self.car.velocity_x
                    prev_vel_y = self.car.velocity_y
                    
                    try:
                        self.car.update(keys)
                    except Exception as e:
                        print(f"车辆更新错误: {e}")
                        self.car.x = prev_x
                        self.car.y = prev_y
                        self.car.speed = prev_speed * 0.5
                        
                    car_corners = self.car.get_corners()
                    
                    if self.track.check_barrier_collision(car_corners):
                        self.car.x = prev_x
                        self.car.y = prev_y
                        self.car.velocity_x = prev_vel_x * 0.5
                        self.car.velocity_y = prev_vel_y * 0.5
                        self.car.speed = -prev_speed * 0.3
                        self.car.angle = prev_angle
                    else:
                        self._handle_boundary()
                        
                    try:
                        checkpoint_status = self.track.check_checkpoint(
                            self.car.x, self.car.y, self.car.angle
                        )
                    except Exception as e:
                        print(f"检查点检测错误: {e}")
                        checkpoint_status = None
                        
                    if checkpoint_status == 'lap_complete':
                        try:
                            is_finished = self.game_manager.complete_lap()
                        except Exception as e:
                            print(f"完成圈数错误: {e}")
                            is_finished = False
                        self.track.reset_checkpoints()
                        
                        if is_finished:
                            self.state = 'gameover'
                            self.player_name = "Player"
                            self.name_input_active = False
                            self.boundary_status = BOUNDARY_ON_TRACK
                            
                    self.camera_x = self.car.x - SCREEN_WIDTH // 2
                    self.camera_y = self.car.y - SCREEN_HEIGHT // 2
                    
        except Exception as e:
            print(f"游戏更新错误: {e}")
            traceback.print_exc()
            
    def draw(self):
        try:
            self.screen.fill(BLACK)
            
            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'countdown':
                self.draw_playing()
                self.draw_countdown()
            elif self.state == 'playing' or self.state == 'paused':
                self.draw_playing()
                self._draw_boundary_warning()
                if self.state == 'paused':
                    self.draw_pause_overlay()
            elif self.state == 'gameover':
                self.draw_gameover()
            elif self.state == 'leaderboard':
                self.draw_leaderboard()
                
            pygame.display.flip()
        except Exception as e:
            print(f"绘制错误: {e}")
            traceback.print_exc()
            
    def _draw_boundary_warning(self):
        ticks = pygame.time.get_ticks()
        
        if self.boundary_status == BOUNDARY_WARNING:
            warning_text = self._render_text("⚠ 已离开赛道！", FONT_MEDIUM, YELLOW)
            text_rect = warning_text.get_rect(center=(SCREEN_WIDTH // 2, 60))
            self.screen.blit(warning_text, text_rect)
            
            if ticks % 1000 < 500:
                border = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(border, (255, 200, 0, 30), 
                                (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), 8)
                self.screen.blit(border, (0, 0))
                
        elif self.boundary_status == BOUNDARY_DANGER:
            danger_text = self._render_text("⚠⚠ 危险！即将返回赛道！", FONT_MEDIUM, (255, 100, 100))
            text_rect = danger_text.get_rect(center=(SCREEN_WIDTH // 2, 60))
            self.screen.blit(danger_text, text_rect)
            
            if ticks % 600 < 300:
                border = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(border, (255, 0, 0, 60), 
                                (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), 12)
                self.screen.blit(border, (0, 0))
                
    def draw_menu(self):
        title_text = self._render_text(TITLE, FONT_LARGE, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        start_text = self._render_text("按 ENTER 开始游戏", FONT_MEDIUM, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(start_text, start_rect)
        
        leaderboard_text = self._render_text("按 L 查看排行榜", FONT_MEDIUM, LIGHT_GRAY)
        leaderboard_rect = leaderboard_text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        self.screen.blit(leaderboard_text, leaderboard_rect)
        
        controls_text = self._render_text("控制: WASD 或 方向键 移动 | P 暂停", FONT_SMALL, LIGHT_GRAY)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(controls_text, controls_rect)
        
    def draw_playing(self):
        try:
            self.track.draw(self.screen, self.camera_x, self.camera_y)
            self.car.draw(self.screen, self.camera_x, self.camera_y)
            self.draw_hud()
        except Exception as e:
            print(f"绘制游戏画面错误: {e}")
            
    def draw_hud(self):
        lap_text = f"圈数: {self.game_manager.current_lap + 1} / {self.game_manager.max_laps}"
        lap_surface = self._render_text(lap_text, FONT_SMALL, WHITE)
        self.screen.blit(lap_surface, (20, 20))
        
        current_lap_time = self.game_manager.get_current_lap_time()
        time_text = f"当前圈: {self.game_manager.format_time(current_lap_time)}"
        time_surface = self._render_text(time_text, FONT_SMALL, YELLOW)
        self.screen.blit(time_surface, (20, 50))
        
        if self.game_manager.best_lap_time:
            best_text = f"最佳圈: {self.game_manager.format_time(self.game_manager.best_lap_time)}"
            best_surface = self._render_text(best_text, FONT_SMALL, GREEN)
            self.screen.blit(best_surface, (20, 80))
            
        if self.game_manager.lap_times:
            for i, lap_time in enumerate(self.game_manager.lap_times):
                lap_history_text = f"第{i+1}圈: {self.game_manager.format_time(lap_time)}"
                lap_history_surface = self._render_text(lap_history_text, FONT_SMALL, LIGHT_GRAY)
                self.screen.blit(lap_history_surface, (SCREEN_WIDTH - 180, 20 + i * 30))
                
        speed_text = f"速度: {int(abs(self.car.speed) * 10)}"
        speed_surface = self._render_text(speed_text, FONT_SMALL, ORANGE)
        self.screen.blit(speed_surface, (20, SCREEN_HEIGHT - 40))
        
    def draw_countdown(self):
        countdown_status = self._last_countdown_status
        if countdown_status:
            if countdown_status == "GO":
                text = self._render_text("GO!", FONT_LARGE, GREEN)
            else:
                text = self._render_text(countdown_status, FONT_LARGE, RED)
                
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            self.screen.blit(overlay, (0, 0))
            
            self.screen.blit(text, text_rect)
            
    def draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self._render_text("暂停", FONT_LARGE, YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        resume_text = self._render_text("按 P 继续", FONT_MEDIUM, WHITE)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(resume_text, resume_rect)
        
        menu_text = self._render_text("按 ESC 返回菜单", FONT_MEDIUM, LIGHT_GRAY)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(menu_text, menu_rect)
        
    def draw_gameover(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        title_text = self._render_text("比赛完成!", FONT_LARGE, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        total_time_text = f"总时间: {self.game_manager.format_time(self.game_manager.total_time)}"
        total_time_surface = self._render_text(total_time_text, FONT_MEDIUM, YELLOW)
        total_time_rect = total_time_surface.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(total_time_surface, total_time_rect)
        
        if self.game_manager.best_lap_time:
            best_text = f"最佳单圈: {self.game_manager.format_time(self.game_manager.best_lap_time)}"
            best_surface = self._render_text(best_text, FONT_MEDIUM, GREEN)
            best_rect = best_surface.get_rect(center=(SCREEN_WIDTH // 2, 230))
            self.screen.blit(best_surface, best_rect)
            
        for i, lap_time in enumerate(self.game_manager.lap_times):
            lap_text = f"第{i+1}圈: {self.game_manager.format_time(lap_time)}"
            lap_surface = self._render_text(lap_text, FONT_SMALL, LIGHT_GRAY)
            self.screen.blit(lap_surface, (SCREEN_WIDTH // 2 - 80, 280 + i * 25))
            
        rank = self.leaderboard.get_rank(self.game_manager.total_time)
        if rank <= self.leaderboard.max_entries:
            rank_text = f"您的排名: 第 {rank} 名!"
            rank_surface = self._render_text(rank_text, FONT_MEDIUM, ORANGE)
            rank_rect = rank_surface.get_rect(center=(SCREEN_WIDTH // 2, 380))
            self.screen.blit(rank_surface, rank_rect)
            
            if self.name_input_active:
                name_label = self._render_text("输入名字: ", FONT_SMALL, WHITE)
                self.screen.blit(name_label, (SCREEN_WIDTH // 2 - 100, 430))
                
                display_name = self.player_name + "_" if pygame.time.get_ticks() % 1000 < 500 else self.player_name
                name_surface = self._render_text(display_name, FONT_MEDIUM, YELLOW)
                self.screen.blit(name_surface, (SCREEN_WIDTH // 2 - 30, 425))
                
                confirm_text = self._render_text("按 ENTER 保存", FONT_SMALL, GREEN)
                confirm_rect = confirm_text.get_rect(center=(SCREEN_WIDTH // 2, 480))
                self.screen.blit(confirm_text, confirm_rect)
            else:
                save_text = self._render_text("按 ENTER 保存成绩", FONT_MEDIUM, YELLOW)
                save_rect = save_text.get_rect(center=(SCREEN_WIDTH // 2, 430))
                self.screen.blit(save_text, save_rect)
        else:
            not_rank_text = "未能进入排行榜前10名"
            not_rank_surface = self._render_text(not_rank_text, FONT_MEDIUM, LIGHT_GRAY)
            not_rank_rect = not_rank_surface.get_rect(center=(SCREEN_WIDTH // 2, 430))
            self.screen.blit(not_rank_surface, not_rank_rect)
            
        menu_text = self._render_text("按 ESC 返回菜单", FONT_MEDIUM, LIGHT_GRAY)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        self.screen.blit(menu_text, menu_rect)
        
    def draw_leaderboard(self):
        title_text = self._render_text("排行榜", FONT_LARGE, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        header_text = self._render_text("排名   名字           总时间           最佳单圈", FONT_SMALL, LIGHT_GRAY)
        self.screen.blit(header_text, (100, 120))
        
        pygame.draw.line(self.screen, LIGHT_GRAY, (100, 145), (700, 145), 2)
        
        if not self.leaderboard.entries:
            no_data_text = self._render_text("暂无记录", FONT_MEDIUM, LIGHT_GRAY)
            no_data_rect = no_data_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
            self.screen.blit(no_data_text, no_data_rect)
        else:
            for i, entry in enumerate(self.leaderboard.entries):
                rank = i + 1
                
                if rank == 1:
                    color = YELLOW
                elif rank == 2:
                    color = (192, 192, 192)
                elif rank == 3:
                    color = (205, 127, 50)
                else:
                    color = WHITE
                    
                rank_text = f"{rank:2d}."
                rank_surface = self._render_text(rank_text, FONT_SMALL, color)
                self.screen.blit(rank_surface, (100, 160 + i * 35))
                
                name_surface = self._render_text(entry['name'], FONT_SMALL, color)
                self.screen.blit(name_surface, (180, 160 + i * 35))
                
                total_time = self.leaderboard.format_time(entry['total_time'])
                total_surface = self._render_text(total_time, FONT_SMALL, color)
                self.screen.blit(total_surface, (350, 160 + i * 35))
                
                best_lap = self.leaderboard.format_time(entry['best_lap'])
                best_surface = self._render_text(best_lap, FONT_SMALL, GREEN if entry['best_lap'] else color)
                self.screen.blit(best_surface, (550, 160 + i * 35))
                
        back_text = self._render_text("按 ESC 或 ENTER 返回", FONT_MEDIUM, LIGHT_GRAY)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, 550))
        self.screen.blit(back_text, back_rect)
        
    def run(self):
        while self.running:
            try:
                self.handle_events()
                self.update()
                self.draw()
                self.clock.tick(FPS)
            except Exception as e:
                print(f"游戏主循环错误: {e}")
                traceback.print_exc()
                
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏启动失败: {e}")
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)

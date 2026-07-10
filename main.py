"""
Azeez - A 2D Platformer Game
Move left/right with arrow keys or A/D
Jump with SPACE or W
Collect coins, avoid enemies, reach the door!
"""

import pygame
import sys
from config import *
from player import Player
from level import Level
from collectible import Coin


class Game:
    """Main game class."""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Azeez - 2D Platformer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Game state
        self.score = 0
        self.lives = MAX_LIVES
        self.current_level = 1
        self.level = Level()
        self.player = Player(PLAYER_START_X, PLAYER_START_Y)
        self.running = True
        self.game_over = False
        self.level_complete = False
        
        # Load first level
        self.load_level(1)
    
    def load_level(self, level_num):
        """Load a specific level."""
        self.current_level = level_num
        self.level_complete = False
        
        if level_num == 1:
            self.level.create_level_1()
        elif level_num == 2:
            self.level.create_level_2()
        elif level_num == 3:
            self.level.create_level_3()
        else:
            # Game won!
            self.game_over = True
            self.show_victory()
            return
        
        self.player.reset_position(PLAYER_START_X, PLAYER_START_Y)
    
    def handle_events(self):
        """Handle user input and events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_RETURN and (self.game_over or self.level_complete):
                    self.reset_game()
    
    def update(self):
        """Update game state."""
        if self.game_over or self.level_complete:
            return
        
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        
        # Update player
        if not self.player.update(self.level.platforms):
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
                self.show_game_over()
            else:
                self.player.reset_position(PLAYER_START_X, PLAYER_START_Y)
        
        # Update enemies
        for enemy in self.level.enemies:
            enemy.update(self.level.platforms)
            if enemy.check_collision(self.player):
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    self.show_game_over()
                else:
                    self.player.reset_position(PLAYER_START_X, PLAYER_START_Y)
        
        # Check coin collection
        coins_collected = pygame.sprite.spritecollide(self.player, self.level.coins, True)
        self.score += len(coins_collected) * COIN_POINTS
        
        # Check if level complete
        if self.level.door and self.level.door.check_reached(self.player):
            self.level_complete = True
            self.score += LEVEL_COMPLETE_POINTS
            self.show_level_complete()
    
    def draw(self):
        """Draw everything to screen."""
        # Clear screen
        self.screen.fill(BACKGROUND_COLOR)
        
        # Draw game objects
        for sprite in self.level.get_all_sprites():
            self.screen.blit(sprite.image, sprite.rect)
        
        self.screen.blit(self.player.image, self.player.rect)
        
        # Draw HUD
        score_text = self.font.render(f"Score: {self.score}", True, (0, 0, 0))
        lives_text = self.font.render(f"Lives: {self.lives}", True, (0, 0, 0))
        level_text = self.font.render(f"Level: {self.current_level}", True, (0, 0, 0))
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (SCREEN_WIDTH - 250, 10))
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - 50, 10))
        
        pygame.display.flip()
    
    def show_game_over(self):
        """Show game over screen."""
        self.screen.fill(BACKGROUND_COLOR)
        title = self.font.render("GAME OVER", True, (255, 0, 0))
        score_msg = self.small_font.render(f"Final Score: {self.score}", True, (0, 0, 0))
        restart_msg = self.small_font.render("Press RETURN to restart or ESC to quit", True, (0, 0, 0))
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_msg, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(restart_msg, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 80))
        pygame.display.flip()
    
    def show_level_complete(self):
        """Show level complete screen."""
        self.screen.fill(BACKGROUND_COLOR)
        title = self.font.render(f"LEVEL {self.current_level} COMPLETE!", True, (0, 255, 0))
        score_msg = self.small_font.render(f"Score: {self.score}", True, (0, 0, 0))
        next_msg = self.small_font.render("Press RETURN for next level", True, (0, 0, 0))
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_msg, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(next_msg, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 + 80))
        pygame.display.flip()
    
    def show_victory(self):
        """Show victory screen."""
        self.screen.fill(BACKGROUND_COLOR)
        title = self.font.render("YOU WIN!", True, (0, 255, 0))
        score_msg = self.small_font.render(f"Final Score: {self.score}", True, (0, 0, 0))
        restart_msg = self.small_font.render("Press RETURN to play again or ESC to quit", True, (0, 0, 0))
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_msg, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(restart_msg, (SCREEN_WIDTH // 2 - 190, SCREEN_HEIGHT // 2 + 80))
        pygame.display.flip()
    
    def reset_game(self):
        """Reset game to start."""
        self.score = 0
        self.lives = MAX_LIVES
        self.game_over = False
        self.level_complete = False
        self.load_level(1)
    
    def run(self):
        """Main game loop."""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()

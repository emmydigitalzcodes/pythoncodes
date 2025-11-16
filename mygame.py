import pygame
import math
import random
import sys

# Initialize pygame
pygame.init()

# Set up the screen
screen_width, screen_height = 800, 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Advanced Paddle Ball Game")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
PURPLE = (180, 0, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)

# Game variables
class Ball:
    def __init__(self):
        self.rect = pygame.Rect(screen_width // 2, screen_height // 2, 20, 20)
        self.reset_ball()
        self.trail = []
        self.max_trail = 10
        
    def reset_ball(self):
        self.rect.center = (screen_width // 2, screen_height // 2)
        angle = math.radians(random.randint(30, 60))
        self.speed = [5 * math.cos(angle), 5 * math.sin(angle)]
        if random.random() > 0.5:
            self.speed[0] *= -1
            
    def update(self):
        # Add current position to trail
        self.trail.append((self.rect.centerx, self.rect.centery))
        if len(self.trail) > self.max_trail:
            self.trail.pop(0)
            
        self.rect.x += self.speed[0]
        self.rect.y += self.speed[1]
        
    def draw(self, surface):
        # Draw trail
        for i, pos in enumerate(self.trail):
            alpha = i / len(self.trail)
            radius = int(10 * alpha)
            color = (255, int(255 * alpha), int(255 * alpha))
            pygame.draw.circle(surface, color, pos, radius)
            
        # Draw ball
        pygame.draw.ellipse(surface, RED, self.rect)
        pygame.draw.ellipse(surface, WHITE, self.rect, 2)

class Paddle:
    def __init__(self):
        self.width = 100
        self.height = 15
        self.rect = pygame.Rect(screen_width // 2 - self.width // 2, 
                               screen_height - 40, self.width, self.height)
        self.speed = 10
        self.color = GREEN
        self.power_up_timer = 0
        self.power_up_type = None
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < screen_width:
            self.rect.x += self.speed
            
        # Update power-up timer
        if self.power_up_timer > 0:
            self.power_up_timer -= 1
            if self.power_up_timer == 0:
                self.remove_power_up()
                
    def apply_power_up(self, power_type, duration=500):
        self.power_up_type = power_type
        self.power_up_timer = duration
        
        if power_type == "wide":
            self.width = 150
            self.color = BLUE
        elif power_type == "fast":
            self.speed = 15
            self.color = YELLOW
        elif power_type == "sticky":
            self.color = PURPLE
            
    def remove_power_up(self):
        self.width = 100
        self.speed = 10
        self.color = GREEN
        self.power_up_type = None
        
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)
        
        # Draw power-up indicator
        if self.power_up_timer > 0:
            indicator_width = (self.power_up_timer / 500) * self.rect.width
            pygame.draw.rect(surface, ORANGE, 
                           (self.rect.x, self.rect.y - 10, indicator_width, 5))

class Brick:
    def __init__(self, x, y, width, height, color, hits_required=1):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.hits_required = hits_required
        self.original_hits = hits_required
        
    def draw(self, surface):
        if self.hits_required > 0:
            # Calculate color intensity based on hits remaining
            intensity = max(100, 255 * (self.hits_required / self.original_hits))
            color = tuple(min(255, int(c * intensity / 255)) for c in self.color)
            
            pygame.draw.rect(surface, color, self.rect)
            pygame.draw.rect(surface, WHITE, self.rect, 2)
            
            # Show hit count for bricks that require multiple hits
            if self.hits_required > 1:
                font = pygame.font.Font(None, 20)
                text = font.render(str(self.hits_required), True, WHITE)
                surface.blit(text, (self.rect.centerx - 5, self.rect.centery - 8))

class PowerUp:
    def __init__(self, x, y, power_type):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.power_type = power_type
        self.speed = 2
        self.colors = {
            "wide": BLUE,
            "fast": YELLOW,
            "sticky": PURPLE,
            "extra_ball": CYAN
        }
        
    def update(self):
        self.rect.y += self.speed
        
    def draw(self, surface):
        color = self.colors.get(self.power_type, WHITE)
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)
        
        # Draw symbol based on power-up type
        if self.power_type == "wide":
            pygame.draw.rect(surface, WHITE, (self.rect.x + 5, self.rect.centery - 2, 10, 4))
        elif self.power_type == "fast":
            pygame.draw.polygon(surface, WHITE, [
                (self.rect.x + 5, self.rect.centery),
                (self.rect.x + 15, self.rect.centery - 5),
                (self.rect.x + 15, self.rect.centery + 5)
            ])
        elif self.power_type == "sticky":
            pygame.draw.circle(surface, WHITE, self.rect.center, 5)
        elif self.power_type == "extra_ball":
            pygame.draw.circle(surface, WHITE, self.rect.center, 5, 2)

class Enemy:
    def __init__(self):
        self.width = 60
        self.height = 20
        self.rect = pygame.Rect(random.randint(0, screen_width - self.width), 
                               random.randint(50, 200), self.width, self.height)
        self.speed = random.choice([-2, -1, 1, 2])
        self.color = ORANGE
        
    def update(self):
        self.rect.x += self.speed
        if self.rect.left <= 0 or self.rect.right >= screen_width:
            self.speed *= -1
            
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)

class Game:
    def __init__(self):
        self.ball = Ball()
        self.paddle = Paddle()
        self.bricks = []
        self.power_ups = []
        self.enemies = []
        self.balls = [self.ball]
        self.score = 0
        self.lives = 3
        self.level = 1
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.game_state = "start"  # start, playing, game_over
        self.create_level()
        
    def create_level(self):
        self.bricks.clear()
        self.power_ups.clear()
        self.enemies.clear()
        
        brick_width = 70
        brick_height = 25
        brick_margin = 5
        
        # Create bricks based on level
        rows = 4 + self.level
        cols = 10
        
        for row in range(rows):
            for col in range(cols):
                x = col * (brick_width + brick_margin) + 50
                y = row * (brick_height + brick_margin) + 50
                
                # Different brick types based on row and level
                if row == 0:
                    color = RED
                    hits = 3
                elif row < 2:
                    color = ORANGE
                    hits = 2
                elif row < 4:
                    color = YELLOW
                    hits = 1
                else:
                    color = GREEN
                    hits = 1
                    
                # Increase difficulty with levels
                hits = min(5, hits + (self.level - 1) // 2)
                
                self.bricks.append(Brick(x, y, brick_width, brick_height, color, hits))
        
        # Add enemies based on level
        for _ in range(min(self.level, 5)):
            self.enemies.append(Enemy())
            
    def handle_collisions(self):
        for ball in self.balls[:]:
            # Ball collision with walls
            if ball.rect.left < 0 or ball.rect.right > screen_width:
                ball.speed[0] = -ball.speed[0]
                
            if ball.rect.top < 0:
                ball.speed[1] = -ball.speed[1]
                
            # Ball collision with paddle
            if ball.rect.colliderect(self.paddle.rect) and ball.speed[1] > 0:
                # Calculate bounce angle based on where the ball hits the paddle
                relative_intersect_x = (self.paddle.rect.centerx - ball.rect.centerx) / (self.paddle.rect.width / 2)
                bounce_angle = relative_intersect_x * (math.pi / 3)
                
                speed_magnitude = math.sqrt(ball.speed[0]**2 + ball.speed[1]**2)
                ball.speed[0] = -speed_magnitude * math.sin(bounce_angle)
                ball.speed[1] = -abs(speed_magnitude * math.cos(bounce_angle))
                
                # Sticky paddle power-up
                if self.paddle.power_up_type == "sticky":
                    ball.speed = [0, 0]
                    # Ball will be released on spacebar
                    
            # Ball collision with bricks
            for brick in self.bricks[:]:
                if ball.rect.colliderect(brick.rect) and brick.hits_required > 0:
                    # Determine which side was hit
                    dx1 = abs(ball.rect.right - brick.rect.left)
                    dx2 = abs(ball.rect.left - brick.rect.right)
                    dy1 = abs(ball.rect.bottom - brick.rect.top)
                    dy2 = abs(ball.rect.top - brick.rect.bottom)
                    
                    min_overlap = min(dx1, dx2, dy1, dy2)
                    
                    if min_overlap == dx1 or min_overlap == dx2:
                        ball.speed[0] = -ball.speed[0]
                    else:
                        ball.speed[1] = -ball.speed[1]
                    
                    brick.hits_required -= 1
                    if brick.hits_required <= 0:
                        self.bricks.remove(brick)
                        self.score += 10 * self.level
                        
                        # Chance to spawn power-up
                        if random.random() < 0.2:  # 20% chance
                            power_types = ["wide", "fast", "sticky", "extra_ball"]
                            power_type = random.choice(power_types)
                            self.power_ups.append(PowerUp(brick.rect.centerx, brick.rect.centery, power_type))
                    
            # Ball collision with enemies
            for enemy in self.enemies[:]:
                if ball.rect.colliderect(enemy.rect):
                    ball.speed[1] = -ball.speed[1]
                    self.enemies.remove(enemy)
                    self.score += 50
                    
            # Ball goes out of bounds
            if ball.rect.top > screen_height:
                self.balls.remove(ball)
                
        # Power-up collection
        for power_up in self.power_ups[:]:
            power_up.update()
            if power_up.rect.colliderect(self.paddle.rect):
                self.paddle.apply_power_up(power_up.power_type)
                if power_up.power_type == "extra_ball":
                    new_ball = Ball()
                    new_ball.rect.center = (self.paddle.rect.centerx, self.paddle.rect.top - 10)
                    angle = math.radians(random.randint(30, 60))
                    new_ball.speed = [5 * math.cos(angle), 5 * math.sin(angle)]
                    self.balls.append(new_ball)
                self.power_ups.remove(power_up)
            elif power_up.rect.top > screen_height:
                self.power_ups.remove(power_up)
                
        # Update enemies
        for enemy in self.enemies:
            enemy.update()
            
    def update(self):
        if self.game_state == "playing":
            self.paddle.update()
            
            for ball in self.balls:
                ball.update()
                
            self.handle_collisions()
            
            # Check if all bricks are destroyed
            if not any(brick.hits_required > 0 for brick in self.bricks):
                self.level += 1
                self.create_level()
                for ball in self.balls:
                    ball.reset_ball()
                    
            # Check if all balls are lost
            if not self.balls:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_state = "game_over"
                else:
                    self.balls = [Ball()]
                    
    def draw(self, surface):
        surface.fill((0, 0, 0))
        
        # Draw game elements
        for ball in self.balls:
            ball.draw(surface)
            
        self.paddle.draw(surface)
        
        for brick in self.bricks:
            brick.draw(surface)
            
        for power_up in self.power_ups:
            power_up.draw(surface)
            
        for enemy in self.enemies:
            enemy.draw(surface)
            
        # Draw UI
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        level_text = self.font.render(f"Level: {self.level}", True, WHITE)
        
        surface.blit(score_text, (10, 10))
        surface.blit(lives_text, (screen_width - 120, 10))
        surface.blit(level_text, (screen_width // 2 - 50, 10))
        
        # Game state messages
        if self.game_state == "start":
            title_font = pygame.font.Font(None, 72)
            title_text = title_font.render("PADDLE BALL", True, CYAN)
            start_text = self.font.render("Press SPACE to Start", True, WHITE)
            surface.blit(title_text, (screen_width // 2 - title_text.get_width() // 2, 200))
            surface.blit(start_text, (screen_width // 2 - start_text.get_width() // 2, 300))
            
        elif self.game_state == "game_over":
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("GAME OVER", True, RED)
            final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = self.font.render("Press R to Restart", True, WHITE)
            
            surface.blit(game_over_text, (screen_width // 2 - game_over_text.get_width() // 2, 200))
            surface.blit(final_score_text, (screen_width // 2 - final_score_text.get_width() // 2, 300))
            surface.blit(restart_text, (screen_width // 2 - restart_text.get_width() // 2, 350))

# Create game instance
game = Game()

# Main game loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game.game_state == "start":
                    game.game_state = "playing"
                elif game.game_state == "playing":
                    # Release stuck balls
                    for ball in game.balls:
                        if ball.speed == [0, 0]:
                            angle = math.radians(random.randint(30, 60))
                            ball.speed = [5 * math.cos(angle), 5 * math.sin(angle)]
                            
            if event.key == pygame.K_r and game.game_state == "game_over":
                game = Game()  # Reset game
                
    game.update()
    game.draw(screen)
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
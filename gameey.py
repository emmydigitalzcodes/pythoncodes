import pygame
import sys
import math
from pygame import gfxdraw

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Enhanced Pygame Application")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PRIMARY_COLOR = (70, 130, 180)
SECONDARY_COLOR = (100, 160, 210)
ACCENT_COLOR = (255, 215, 0)
HOVER_COLOR = (90, 150, 200)
DISABLED_COLOR = (150, 150, 150)

# Fonts
font_large = pygame.font.SysFont('Arial', 32, bold=True)
font_medium = pygame.font.SysFont('Arial', 24)
font_small = pygame.font.SysFont('Arial', 18)

# Button class with improved UI
class Button:
    def __init__(self, x, y, width, height, text, color=PRIMARY_COLOR, hover_color=HOVER_COLOR, 
                 text_color=WHITE, rounded=False, border_radius=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.rounded = rounded
        self.border_radius = border_radius
        self.is_hovered = False
        self.clicked = False
        self.enabled = True
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        if not self.enabled:
            color = DISABLED_COLOR
            
        if self.rounded:
            # Draw rounded rectangle
            pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
            
            # Add subtle shadow effect
            shadow_rect = self.rect.move(2, 2)
            pygame.draw.rect(surface, (0, 0, 0, 50), shadow_rect, border_radius=self.border_radius)
            
            # Add highlight on top
            highlight_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height//3)
            pygame.draw.rect(surface, (255, 255, 255, 30), highlight_rect, border_radius=self.border_radius)
        else:
            pygame.draw.rect(surface, color, self.rect)
        
        # Draw text
        text_surf = font_medium.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
        # Add border if hovered
        if self.is_hovered and self.enabled:
            border_rect = self.rect.inflate(4, 4)
            pygame.draw.rect(surface, ACCENT_COLOR, border_rect, 2, border_radius=self.border_radius)
    
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos) and self.enabled
        return self.is_hovered
    
    def check_click(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos) and self.enabled:
                self.clicked = True
                return True
        return False

# Create buttons
start_button = Button(WIDTH//2 - 100, HEIGHT//2 - 50, 200, 50, "Start Game", rounded=True)
options_button = Button(WIDTH//2 - 100, HEIGHT//2 + 20, 200, 50, "Options", rounded=True)
quit_button = Button(WIDTH//2 - 100, HEIGHT//2 + 90, 200, 50, "Quit", rounded=True)

# Game state
game_state = "menu"  # Can be "menu", "game", "options"

# Main game loop
clock = pygame.time.Clock()
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Check button clicks
        if game_state == "menu":
            if start_button.check_click(mouse_pos, event):
                game_state = "game"
                print("Starting game...")
            elif options_button.check_click(mouse_pos, event):
                game_state = "options"
                print("Opening options...")
            elif quit_button.check_click(mouse_pos, event):
                running = False
                print("Quitting game...")
    
    # Fill background with a gradient
    for y in range(HEIGHT):
        # Calculate gradient color
        r = int(10 + y / HEIGHT * 30)
        g = int(20 + y / HEIGHT * 50)
        b = int(30 + y / HEIGHT * 70)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))
    
    # Check button hovers
    if game_state == "menu":
        start_button.check_hover(mouse_pos)
        options_button.check_hover(mouse_pos)
        quit_button.check_hover(mouse_pos)
    
    # Draw appropriate content based on game state
    if game_state == "menu":
        # Draw title
        title_text = font_large.render("PYGAME ADVENTURE", True, WHITE)
        title_shadow = font_large.render("PYGAME ADVENTURE", True, (50, 50, 50))
        screen.blit(title_shadow, (WIDTH//2 - title_text.get_width()//2 + 3, 100 + 3))
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, 100))
        
        # Draw buttons
        start_button.draw(screen)
        options_button.draw(screen)
        quit_button.draw(screen)
        
        # Draw footer
        footer_text = font_small.render("© 2023 Pygame Studio", True, (150, 150, 150))
        screen.blit(footer_text, (WIDTH//2 - footer_text.get_width()//2, HEIGHT - 30))
    
    elif game_state == "game":
        # Simple game content
        pygame.draw.circle(screen, ACCENT_COLOR, (WIDTH//2, HEIGHT//2), 50)
        
        # Back button
        back_button = Button(20, 20, 100, 40, "Back", SECONDARY_COLOR, rounded=True)
        back_button.check_hover(mouse_pos)
        if back_button.check_click(mouse_pos, event):
            game_state = "menu"
        back_button.draw(screen)
    
    elif game_state == "options":
        # Options menu content
        options_text = font_large.render("OPTIONS", True, WHITE)
        screen.blit(options_text, (WIDTH//2 - options_text.get_width()//2, 100))
        
        # Back button
        back_button = Button(20, 20, 100, 40, "Back", SECONDARY_COLOR, rounded=True)
        back_button.check_hover(mouse_pos)
        if back_button.check_click(mouse_pos, event):
            game_state = "menu"
        back_button.draw(screen)
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
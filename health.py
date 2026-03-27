  
import pygame

class HealthItem(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load("assets/health_item.png").convert_alpha()
        self.image = pygame.transform.scale(img, (40, 40))  # Kalp boyutunda
        self.rect = self.image.get_rect(topleft=(x, y))

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()

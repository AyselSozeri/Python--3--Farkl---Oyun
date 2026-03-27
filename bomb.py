
import pygame

class Bomb(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load("assets/Bomb_03.png").convert_alpha()
        self.image = pygame.transform.scale(img, (50, 50))
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()

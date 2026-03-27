#door358.png için sınıf
import pygame

class DoorPortal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load("assets/door358.png").convert_alpha()
        self.image = pygame.transform.scale(img, (100, 140))  # Boyutu ayarlayabilirsin
        self.rect = self.image.get_rect(midbottom=(x, y))
    
    def update(self, speed):
        self.rect.x -= speed

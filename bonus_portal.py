import pygame

class BonusPortal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        img = pygame.image.load("assets/portal.png").convert_alpha()
        self.image = pygame.transform.scale(img, (50, 100))  # Kapı boyutuna göre ayar
        self.rect = self.image.get_rect(topleft=(x, y))

    def update(self, scroll_speed):
        self.rect.x -= scroll_speed
        if self.rect.right < 0:
            self.kill()

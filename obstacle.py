import pygame

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y, obst_type):
        super().__init__()
        if obst_type == "high":
            img = pygame.image.load("assets/obstacle_high.png").convert_alpha()
            self.image = pygame.transform.scale(img, (50, 65))
            self.rect = self.image.get_rect(midbottom=(x, y + 15))
        else:
            img = pygame.image.load("assets/obstacle_low.png").convert_alpha()
            self.image = pygame.transform.scale(img, (50, 50))
            self.rect = self.image.get_rect(midbottom=(x, y + 15))

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()

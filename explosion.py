
import pygame

class ExplosionObstacle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.frames = []
        for i in range(1, 11):
            img = pygame.image.load(f"assets/Explosion_{i}.png").convert_alpha()
            img = pygame.transform.scale(img, (80, 80))
            self.frames.append(img)

        self.image = self.frames[0]
        self.rect = self.image.get_rect(midbottom=(x, y))

        self.frame_index = 0
        self.exploding = False
        self.done = False

    def update(self, scroll_speed):
        self.rect.x -= scroll_speed

        if self.exploding:
            self.frame_index += 0.5
            if self.frame_index >= len(self.frames):
                self.done = True
                self.kill()
            else:
                self.image = self.frames[int(self.frame_index)]

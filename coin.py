import pygame

class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.original_image = pygame.image.load("assets/coin.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (40, 40))  # 🔁 Normal boyut
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(x, y))

        self.angle = 0
        self.brightness = 255
        self.fade_direction = -5

    def update(self, speed):
        self.rect.x -= speed

        # 🔄 Dönme efekti
        self.angle = (self.angle + 4) % 360
        rotated_image = pygame.transform.rotate(self.original_image, self.angle)
        rotated_rect = rotated_image.get_rect(center=self.rect.center)

        # ✨ Parlaklık efekti
        self.brightness += self.fade_direction
        if self.brightness <= 100 or self.brightness >= 255:
            self.fade_direction *= -1

        bright_image = rotated_image.copy()
        bright_image.fill(
            (self.brightness, self.brightness, self.brightness, 0),
            special_flags=pygame.BLEND_RGB_MULT
        )

        self.image = bright_image
        self.rect = bright_image.get_rect(center=rotated_rect.center)

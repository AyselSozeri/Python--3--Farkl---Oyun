import pygame

class PowerItem(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        original_image = pygame.image.load("assets/güç.png").convert_alpha()
        self.original_image = pygame.transform.scale(original_image, (40, 40))  # Küçük boyut!
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.angle = 0  # Dönme açısı
        self.brightness = 255  # Başlangıç parlaklığı
        self.fade_direction = -5  # Parlaklık yönü (azaltarak başla)

    def update(self, speed):
        self.rect.x -= speed

        # 🔁 Dönme animasyonu
        self.angle = (self.angle + 2) % 360
        rotated_image = pygame.transform.rotate(self.original_image, self.angle)
        rotated_rect = rotated_image.get_rect(center=self.rect.center)

        # ✨ Parlaklık (fade in-out)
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

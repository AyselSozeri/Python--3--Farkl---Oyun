import pygame

class TrackSegment(pygame.sprite.Sprite):
    def __init__(self, x, y, image_path="assets/concrete_tile.png"):
        super().__init__()
        img = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(img, (100, 70))
        self.rect = self.image.get_rect(topleft=(x, y))

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()

def generate_track(group, screen_width, start_x=0, y=530):
    tile_width = 100
    while start_x < screen_width + tile_width:
        block = TrackSegment(start_x, y)
        group.add(block)
        start_x += tile_width

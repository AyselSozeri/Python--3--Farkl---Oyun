import pygame

# Sprite sheet'ten animasyon karelerini ayırma fonksiyonu
def load_sprite_sheet(path, frame_width, frame_height):
    sheet = pygame.image.load(path).convert_alpha()
    sheet_width = sheet.get_width()
    num_frames = sheet_width // frame_width
    frames = []
    for i in range(num_frames):
        frame = sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, frame_height))
        frames.append(pygame.transform.scale(frame, (160, 240)))
    return frames

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, character_name="animated"):
        super().__init__()
        self.character_name = character_name

        if character_name == "animated":
            self.animations = {
                "idle": load_sprite_sheet("assets/Idle.png", 128, 128),
                "run": load_sprite_sheet("assets/Run.png", 128, 128),
                "jump": load_sprite_sheet("assets/Jump.png", 128, 128),
                "attack": load_sprite_sheet("assets/Attack_1.png", 128, 128),
                "dead": load_sprite_sheet("assets/Dead.png", 128, 128),
                "hurt": load_sprite_sheet("assets/Hurt.png", 128, 128),
                "burn": load_sprite_sheet("assets/Hurt.png", 128, 128)
            }
        elif character_name == "girl":
            self.animations = {
                "idle": load_sprite_sheet("assets/Idle1.png", 128, 128),
                "run": load_sprite_sheet("assets/Walk1.png", 128, 128),
                "jump": load_sprite_sheet("assets/Walk1.png", 128, 128),
                "attack": load_sprite_sheet("assets/Attack1.png", 128, 128),
                "dead": load_sprite_sheet("assets/Dialogue1.png", 128, 128),
                "hurt": load_sprite_sheet("assets/Protection1.png", 128, 128),
                "burn": load_sprite_sheet("assets/Protection1.png", 128, 128)
            }
        elif character_name == "fighter":
            self.animations = {
                "idle": load_sprite_sheet("assets/Idle3.png", 128, 128),
                "run": load_sprite_sheet("assets/Walk3.png", 128, 128),
                "jump": load_sprite_sheet("assets/Walk3.png", 128, 128),
                "attack": load_sprite_sheet("assets/Attack3.png", 128, 128),
                "dead": load_sprite_sheet("assets/Dialogue3.png", 128, 128),
                "hurt": load_sprite_sheet("assets/Protection3.png", 128, 128),
                "burn": load_sprite_sheet("assets/Protection3.png", 128, 128)
            }
        elif character_name == "wizard":
            self.animations = {
                "idle": load_sprite_sheet("assets/Idle_büyücü.png", 140, 140),
                "run": load_sprite_sheet("assets/Run_büyücü.png", 140, 140),
                "jump": load_sprite_sheet("assets/Jump_büyücü.png", 140, 140),
                "attack": load_sprite_sheet("assets/Attack_büyücü.png", 140, 140),
                "dead": load_sprite_sheet("assets/Death_büyücü.png", 140, 140),
                "hurt": load_sprite_sheet("assets/Get hit_büyücü.png", 140, 140),
               
            }

        if character_name in ["animated", "girl", "fighter", "wizard"]:
            self.state = "idle"
            self.frame_index = 0
            self.image = self.animations[self.state][0]
        else:
            self.image = pygame.image.load(f"assets/{character_name}.png").convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 80))

        if character_name == "wizard":
            self.image = pygame.transform.scale(self.image, (120, 180))  # Boyutu büyüt
            self.rect = self.image.get_rect(midbottom=(x, y + 80))
           



        self.rect = self.image.get_rect(midbottom=(x, y))
        self.velocity_y = 0
        self.gravity = 1
        self.jump_power = -18
        self.jump_count = 0
        self.max_jumps = 2
        self.jump_pressed = False

        self.attacking = False
        self.hurt = False
        self.dead = False
        self.burning = False
        self.health = 3
        self.death_animation_finished = False
        self.invincible = False
        self.invincible_timer = 0

    def take_damage(self):
        if not self.invincible and self.health > 0:
            self.health -= 1
            self.hurt = True
            self.frame_index = 0
            self.invincible = True
            self.invincible_timer = pygame.time.get_ticks()
            if self.health <= 0:
                self.die()

    def die(self):
        self.dead = True
        self.death_animation_finished = False
        self.frame_index = 0

    def burn(self):
        self.burning = True
        self.frame_index = 0

    def attack(self):
        self.attacking = True
        self.frame_index = 0

    def update(self, keys, track_group):
        if self.dead:
            self.state = "dead"
        elif self.burning:
            self.state = "burn"
        elif self.hurt:
            self.state = "hurt"
        elif self.attacking:
            self.state = "attack"
        elif self.jump_count > 0:
            self.state = "jump"
        elif keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]:
            self.state = "run"
        else:
            self.state = "idle"

        if self.state == "attack" and self.frame_index >= len(self.animations["attack"]) - 1:
            self.attacking = False
            self.frame_index = 0
        if self.state == "hurt" and self.frame_index >= len(self.animations["hurt"]) - 1:
            self.hurt = False
            self.frame_index = 0
        if self.state == "burn" and self.frame_index >= len(self.animations["burn"]) - 1:
            self.burning = False
            self.frame_index = 0

        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and not self.jump_pressed and self.jump_count < self.max_jumps:
            self.velocity_y = self.jump_power
            self.jump_count += 1
            self.jump_pressed = True
        elif not (keys[pygame.K_SPACE] or keys[pygame.K_UP]):
            self.jump_pressed = False

        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        hits = pygame.sprite.spritecollide(self, track_group, False)
        if hits:
            self.rect.bottom = hits[0].rect.top
            self.velocity_y = 0
            self.jump_count = 0

        if self.rect.bottom > 600:
            self.rect.bottom = 600
            self.velocity_y = 0
            self.jump_count = 0

        if self.character_name in ["animated", "girl", "fighter", "wizard"]:

            self.frame_index += 0.2
            if self.frame_index >= len(self.animations[self.state]):
                if self.state in ["dead", "attack", "hurt", "burn"]:
                    self.frame_index = len(self.animations[self.state]) - 1
                else:
                    self.frame_index = 0
            self.image = self.animations[self.state][int(self.frame_index)]

        if self.dead and self.frame_index >= len(self.animations["dead"]) - 1:
            self.death_animation_finished = True

        if self.invincible:
            now = pygame.time.get_ticks()
            if now - self.invincible_timer >= 1000:
                self.invincible = False

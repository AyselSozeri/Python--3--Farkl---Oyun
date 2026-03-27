import pygame
import sys
import random
import subprocess
from player import Player
from track import TrackSegment, generate_track
from obstacle import Obstacle
from coin import Coin
from bomb import Bomb
from explosion import ExplosionObstacle
from health import HealthItem
from poweritem import PowerItem
from door_portal import DoorPortal







pygame.init()
pygame.mixer.init()

coin_sound = pygame.mixer.Sound("assets/pling.wav")
coin_sound.set_volume(0.3)
pygame.mixer.music.load("assets/background.wav")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Subway Runner")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (200, 0, 0)
title_font = pygame.font.SysFont("Impact", 72)
button_font = pygame.font.SysFont("Arial", 32)
big_font = pygame.font.SysFont("Impact", 96, bold=True)
small_font = pygame.font.SysFont("Arial", 24)

bg_img = pygame.image.load("assets/sea.png").convert()
bg = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

logo_img = pygame.image.load("assets/logo1.png").convert_alpha()
logo_img = pygame.transform.scale(logo_img, (400, 300))  # Boyutu istersen değiştir


music_on = True
music_btn = pygame.Rect(WIDTH - 60, 10, 40, 40)

heart_img = pygame.image.load("assets/heart.png").convert_alpha()
heart_img = pygame.transform.scale(heart_img, (40, 40))


power_img = pygame.image.load("assets/güç.png").convert_alpha()
power_img = pygame.transform.scale(power_img, (40, 40))  # Coin gibi boyut


def draw_button(rect, text, color=GRAY):
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, DARK_GRAY, rect, 3)
    label = button_font.render(text, True, DARK_GRAY)
    screen.blit(label, (rect.x + rect.w // 2 - label.get_width() // 2, rect.y + 10))

def draw_music_button():
    if 'player' in globals() and hasattr(player, 'health'):
        draw_health(player.health)
    icon = "🔊" if music_on else "🔇"
    pygame.draw.rect(screen, DARK_GRAY, music_btn)
    label = small_font.render(icon, True, WHITE)
    screen.blit(label, (music_btn.x + 8, music_btn.y + 8))

def draw_outline_text(text, font, x, y, text_color, outline_color=(0, 0, 0)):
    offsets = [(-2, -2), (-2, 0), (-2, 2), (0, -2), (0, 2), (2, -2), (2, 0), (2, 2)]
    for ox, oy in offsets:
        outline = font.render(text, True, outline_color)
        screen.blit(outline, (x + ox, y + oy))
    label = font.render(text, True, text_color)
    screen.blit(label, (x, y))
def start_boss_mode():
    global player, boss, player_group, boss_group
    # Oyuncu sahnede kalsın ama koşu durur
    player.rect.x = 100
    player.rect.y = 460
    player_group = pygame.sprite.Group(player)

    # Boss'u oluştur
    boss = Boss(WIDTH - 200, 400)
    boss_group = pygame.sprite.Group(boss)

def draw_health(health):
    for i in range(health):
        screen.blit(heart_img, (WIDTH - 150 + i * 45, 60))


def show_logo_screen():
        
        logo_img = pygame.image.load("assets/logo1.png").convert_alpha()
        logo_img = pygame.transform.scale(logo_img, (400, 300))  # Gerekirse boyut
        start_time = pygame.time.get_ticks()
        fade_duration = 2000  # 2 saniyede tamamen görünür olacak
        display_duration = 3000  # Toplam gösterim süresi
        while pygame.time.get_ticks() - start_time < display_duration:
            elapsed = pygame.time.get_ticks() - start_time
            alpha = min(255, int((elapsed / fade_duration) * 255))  # Yavaşça 0'dan 255'e
            screen.fill((0, 0, 0))
            logo_copy = logo_img.copy()
            logo_copy.set_alpha(alpha)  # 🔥 İşte fade-in burada oluyor
            screen.blit(logo_copy, (WIDTH//2 - logo_copy.get_width()//2, HEIGHT//2 - logo_copy.get_height()//2))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

         
         


state = "menu"
confirmed_character = None


confirm_btn = pygame.Rect(50, 400, 200, 50)  # Sol altta "Onayla" butonu
selected_character = None
start_btn = pygame.Rect(WIDTH//2 - 100, 300, 200, 50)
char_btn = pygame.Rect(WIDTH//2 - 100, 380, 200, 50)
back_btn = pygame.Rect(20, 20, 120, 40)
char3_btn = pygame.Rect(310, 200, 100, 140)
char4_btn = pygame.Rect(440, 200, 100, 140)
char5_btn = pygame.Rect(570, 200, 100, 140)
char6_btn = pygame.Rect(190, 200, 100, 140)  # Büyücü butonu, diğerlerinden sola koyduk


scroll_speed = 5

OBSTACLE_INTERVAL = 2500      # Önceden 1800’dü → engeller arasına boşluk koyar.
COIN_INTERVAL = 2500          # Bırakılabilir (coin’ler daha sık olabilir, sorun değil)
BOMB_INTERVAL = 7000          # Önceden 5000’di → daha az bomba çıkar
EXPLOSION_INTERVAL = 15000     # Önceden 7000’di → patlamalı engeller daha seyrek olur
HEALTH_INTERVAL = 9000
PORTAL_INTERVAL = 12000  # Kapı üretme sıklığı
portal_timer = 0         # Zamanlayıcı  # 10 saniyede bir yeni can item'i
POWER_INTERVAL = 11000  # 11 saniyede bir çıksın
DOOR_INTERVAL = 15000  # 15 saniyede bir kapı gelsin
door_timer = 0         # Kapı zamanlayıcısını başlat

game_over = False

def start_game(character_name):

    global player, player_group, track_group, obstacle_group, coin_group, bomb_group, explosion_group
    global obstacle_timer, coin_timer, bomb_timer, explosion_timer, score, game_over
    global health_timer, health_group, portal_group, in_bonus_room, bonus_timer, bonus_duration, bonus_score, bonus_coins, portal_timer

    player = Player(100, 460, character_name)
    player.health = 3
    player_group = pygame.sprite.Group(player)
    track_group = pygame.sprite.Group()
    generate_track(track_group, WIDTH, y=530)
    obstacle_group = pygame.sprite.Group()
    coin_group = pygame.sprite.Group()
    bomb_group = pygame.sprite.Group()
    explosion_group = pygame.sprite.Group()
    health_group = pygame.sprite.Group()
    portal_group = pygame.sprite.Group()


    global power_group
    power_group = pygame.sprite.Group()

    global door_group
    door_group= pygame.sprite.Group()

   
    


obstacle_timer = 0
    
health_timer = 0
coin_timer = 0
bomb_timer = 0
explosion_timer = 0
score = 0
game_over = False
    
in_bonus_room = False
bonus_timer = 0
bonus_duration = 10000  # 10 saniye
bonus_score = 0
portal_timer = 0
power_timer = 0
    
PORTAL_INTERVAL = 21000  # Her 21 saniyede bir kapı gelsin
    
    

show_logo_screen()
running = True
  
running = True
while running:
    dt = clock.tick(60)
    screen.blit(bg, (0, 0))
    mouse = pygame.mouse.get_pos()
    click = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            click = True
            if music_btn.collidepoint(event.pos):
                music_on = not music_on
                if music_on:
                    pygame.mixer.music.play(-1)
                else:
                    pygame.mixer.music.stop()
        elif state == "game" and game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            start_game(selected_character)

    if state == "menu":
        title = title_font.render("SUBWAY RUNNER", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        draw_button(start_btn, "Oyunu Baslat")
        draw_button(char_btn, "Karakter Sec")
        draw_music_button()

        if start_btn.collidepoint(mouse) and click:
            if confirmed_character:
                start_game(confirmed_character)
                state = "game"
        elif char_btn.collidepoint(mouse) and click:
            state = "character_select"

    elif state == "character_select":
        if selected_character:
            preview_map = {
                "animated": "Idle.png",
                "girl": "Idle1.png",
                
                "fighter": "Idle3.png",
                "wizard": "Idle_büyücü.png"

                

            }
            preview_path = preview_map.get(selected_character)
            if preview_path:
                preview_img = pygame.image.load(f"assets/{preview_path}").convert_alpha()
                preview_frame = preview_img.subsurface((0, 0, 128, 128))
                preview_scaled = pygame.transform.scale(preview_frame, (150, 200))
                screen.blit(preview_scaled, (80, 180))

        label = title_font.render("Karakter Sec", True, WHITE)
        screen.blit(label, (WIDTH//2 - label.get_width()//2, 60))

        char3_img = pygame.image.load("assets/Idle.png").convert_alpha().subsurface((0, 0, 128, 128))
        char4_img = pygame.image.load("assets/Idle1.png").convert_alpha().subsurface((0, 0, 128, 128))
        char5_img = pygame.image.load("assets/Idle3.png").convert_alpha().subsurface((0, 0, 128, 128))
        char6_img = pygame.image.load("assets/Idle_büyücü.png").convert_alpha().subsurface((0, 0, 140, 140))


        screen.blit(pygame.transform.scale(char3_img, (100, 140)), char3_btn.topleft)
        screen.blit(pygame.transform.scale(char4_img, (100, 140)), char4_btn.topleft)
        screen.blit(pygame.transform.scale(char5_img, (100, 140)), char5_btn.topleft)
        screen.blit(pygame.transform.scale(char6_img, (100, 140)), char6_btn.topleft)

        screen.blit(button_font.render("Animasyonlu", True, WHITE), (char3_btn.centerx - 60, char3_btn.bottom + 5))
        screen.blit(button_font.render("Kiz Karakter", True, WHITE), (char4_btn.centerx - 60, char4_btn.bottom + 5))
        screen.blit(button_font.render("Dovuscu", True, WHITE), (char5_btn.centerx - 50, char5_btn.bottom + 5))
        screen.blit(button_font.render("Buyucu", True, WHITE), (char6_btn.centerx - 40, char6_btn.bottom + 5))

        draw_button(back_btn, "Geri", RED)
        draw_button(confirm_btn, "Onayla", (100, 200, 100))

        draw_music_button()

        if char3_btn.collidepoint(mouse) and click:
            selected_character = "animated"
            confirmed_character = None
        elif char4_btn.collidepoint(mouse) and click:
            selected_character = "girl"
            confirmed_character = None

        elif char6_btn.collidepoint(mouse) and click:
            selected_character = "wizard"
            confirmed_character = None
            
        elif char5_btn.collidepoint(mouse) and click:
            selected_character = "fighter"
            confirmed_character = None
        elif confirm_btn.collidepoint(mouse) and click and selected_character:
            confirmed_character = selected_character
        elif back_btn.collidepoint(mouse) and click:
            state = "menu"

    elif state == "game":

        
        
        
        

        
        keys = pygame.key.get_pressed()
        if not game_over:
            player_group.update(keys, track_group)
            track_group.update(scroll_speed)
            obstacle_group.update(scroll_speed)
            coin_group.update(scroll_speed)
            bomb_group.update(scroll_speed)
            explosion_group.update(scroll_speed)


            if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                player.attack()

            if len(track_group) > 0:
                last_block = max(track_group, key=lambda b: b.rect.x)
                if last_block.rect.right < WIDTH:
                    generate_track(track_group, WIDTH, start_x=last_block.rect.right, y=530)

            for block in list(track_group):
                if block.rect.right < 0:
                    block.kill()

            obstacle_timer += dt
            portal_timer += dt
            if portal_timer >= PORTAL_INTERVAL:
                portal_timer = 0
                from bonus_portal import BonusPortal
                new_portal = BonusPortal(WIDTH + 50, 450)
                portal_group.add(new_portal)

            if pygame.sprite.spritecollide(player, portal_group, True):
                in_bonus_room = True
                bonus_timer = pygame.time.get_ticks()
                bonus_score = 0
                bonus_coins = pygame.sprite.Group()
                for i in range(20):
                    x = random.randint(100, WIDTH - 100)
                    y = random.randint(200, HEIGHT - 100)
                    coin = Coin(x, y)
                    bonus_coins.add(coin)

            if obstacle_timer >= OBSTACLE_INTERVAL:
                obstacle_timer = 0
                obst_type = random.choice(["high", "low"])
                y_pos = 450 if obst_type == "high" else 500
                new_obstacle = Obstacle(WIDTH + 50, y_pos, obst_type)
                obstacle_group.add(new_obstacle)

            health_timer += dt
            if health_timer >= HEALTH_INTERVAL:
               health_timer = 0
               new_health = HealthItem(WIDTH + 50, 500)
               health_group.add(new_health)


            coin_timer += dt
            if coin_timer >= COIN_INTERVAL:
                coin_timer = 0
                num_coins = random.randint(3, 5)
                start_x = WIDTH + 50
                coin_y = 490
                for i in range(num_coins):
                    new_coin = Coin(start_x + i * 40, coin_y)
                    coin_group.add(new_coin)

            bomb_timer += dt
            if bomb_timer >= BOMB_INTERVAL:
                bomb_timer = 0
                new_bomb = Bomb(WIDTH + 50, 500)
                bomb_group.add(new_bomb)

            door_timer += dt
            if door_timer >= DOOR_INTERVAL:
                door_timer = 0
                door = DoorPortal(WIDTH + 50, 500)
                door_group.add(door)

            power_timer += dt
            if power_timer >= POWER_INTERVAL:
                power_timer = 0
                new_power = PowerItem(WIDTH + 50, 490)

                power_group.add(new_power)


            explosion_timer += dt
            if explosion_timer >= EXPLOSION_INTERVAL:
                explosion_timer = 0
                new_exp = ExplosionObstacle(WIDTH + 50, 530)
                explosion_group.add(new_exp)

            if not in_bonus_room and pygame.sprite.spritecollide(player, obstacle_group, False):
                 
                 player.take_damage()

            if not in_bonus_room and pygame.sprite.spritecollide(player, bomb_group, True):
                player.take_damage()

           

            for exp in explosion_group:
                if not exp.exploding and exp.rect.colliderect(player.rect) and not in_bonus_room:
                    exp.exploding = True
                    player.take_damage()

            coins_hit = pygame.sprite.spritecollide(player, coin_group, True)
            if coins_hit:
                coin_sound.play()
            score += len(coins_hit) * 10

            powers_hit = pygame.sprite.spritecollide(player, power_group, True)
            if powers_hit:
                   coin_sound.play()  # Aynı coin sesi
                   score += len(powers_hit) * 20 

            health_hit = pygame.sprite.spritecollide(player, health_group, True)
            if health_hit and player.health < 3:
               player.health += 1


            if player.dead and player.death_animation_finished:
                game_over = True

        track_group.draw(screen)
        if not in_bonus_room:
            obstacle_group.draw(screen)
            bomb_group.draw(screen)
            explosion_group.draw(screen)
        
        coin_group.draw(screen)
        bomb_group.draw(screen)
        explosion_group.draw(screen)
        player_group.draw(screen)
        health_group.update(scroll_speed)
        health_group.draw(screen)
        portal_group.update(scroll_speed)
        portal_group.draw(screen)
        door_group.update(scroll_speed)
        door_group.draw(screen)
        power_group.update(scroll_speed)
        power_group.draw(screen)


        if pygame.sprite.spritecollide(player, door_group, False):
            pygame.quit()
            subprocess.run(["python", "oyun2.py"])
            sys.exit()
        



        draw_music_button()
        draw_health(player.health)

        score_text = small_font.render(f"Skor: {score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        
        if in_bonus_room:
            now = pygame.time.get_ticks()
            if now - bonus_timer <= bonus_duration:
                screen.fill((255, 255, 150))  # Sarı arka plan
                # Bonus zemin (sabit)
                pygame.draw.rect(screen, (100, 100, 100), (0, 530, WIDTH, 70))
                track_group = pygame.sprite.Group()
                track_group = pygame.sprite.Group()
                for i in range(9):  # 9 tane zemin döşeyelim, ekranı tamamen kaplasın
                    block = TrackSegment(i * 100, 530)
                    track_group.add(block)


                # Oyuncu hareketleri aktif
                keys = pygame.key.get_pressed()
                player_group.update(keys, track_group)
                # Sağ-sol hareket (bonus odada karakterin kendisi ilerler)
                if keys[pygame.K_RIGHT]:
                    player.rect.x += 5
                if keys[pygame.K_LEFT]:
                    player.rect.x -= 5    
                player_group.draw(screen)
                bonus_coins.update(0)
                bonus_coins.draw(screen)
                coins_hit = pygame.sprite.spritecollide(player, bonus_coins, True)
                if coins_hit:
                    coin_sound.play()
                    score += len(coins_hit) * 10


                powers_hit = pygame.sprite.spritecollide(player, power_group, True)
                if powers_hit:
                   coin_sound.play()  # Aynı coin sesi
                   score += len(powers_hit) * 20 
                    
                draw_music_button()
                draw_health(player.health)
                score_text = small_font.render(f"Skor: {score}", True, (0, 0, 0))
                screen.blit(score_text, (10, 10))
                bonus_text = small_font.render(f"Bonus Oda!", True, (0, 0, 0))
                screen.blit(bonus_text, (WIDTH//2 - 50, 10))
                pygame.display.flip()
                continue
            else:
                in_bonus_room = False

        if game_over:
            draw_outline_text("GAME", big_font, WIDTH//2 - 150, HEIGHT//2 - 100, (255, 255, 255))
            draw_outline_text("OVER", big_font, WIDTH//2 - 130, HEIGHT//2 - 20, (255, 0, 0))
            restart_text = small_font.render("Press SPACE to restart", True, (255, 255, 255))
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 80))

    
    pygame.display.flip()
  
pygame.quit()
sys.exit()


import pygame
import random
import math
from pygame import mixer
import savefile
import config
import os

pygame.init()

# Percorsi alle risorse
BASE_DIR  = os.path.dirname(os.path.realpath(__file__))
IMG_DIR   = os.path.join(BASE_DIR, "resours", "img")
FONT_DIR  = os.path.join(BASE_DIR, "resours", "font")
SOUND_DIR = os.path.join(BASE_DIR, "resours", "sound")

def main(screen_width: int = 800, screen_height: int = 600) -> None:
    # Setup iniziale
    fps    = 60
    clock  = pygame.time.Clock()
    bullet_speed = 800

    # Stati di gioco
    state             = 'playing'   # playing | paused | game_over
    game_over_played  = False

    # Finestra e sfondo
    screen = pygame.display.set_mode((screen_width, screen_height))
    bg = pygame.image.load(os.path.join(IMG_DIR, 'background.png')).convert()
    background = pygame.transform.scale(bg, (screen_width, screen_height))
    pygame.display.set_caption("Space Invaders")
    pygame.display.set_icon(pygame.image.load(os.path.join(IMG_DIR, 'ufo.png')))

    # Musica e suoni
    try:
        mixer.music.load(os.path.join(SOUND_DIR, 'background.mp3'))
        mixer.music.play(-1)
        over_sound = mixer.Sound(os.path.join(SOUND_DIR, 'no.wav'))
    except pygame.error:
        print(f"{pygame.get_error()}")
        print("ciao")
    
    

    # Giocatore
    playerImg      = pygame.image.load(os.path.join(IMG_DIR, 'player.png'))
    pw, ph         = playerImg.get_width(), playerImg.get_height()
    playerX        = screen_width//2 - pw//2
    playerY        = screen_height - ph - 20
    playerX_change = 0

    # Nemici
    enemyImg      = []
    enemyX        = []
    enemyY        = []
    enemyX_change = []
    enemyY_change = []
    num_en        = 6

    for i in range(num_en):
        img = pygame.image.load(os.path.join(IMG_DIR, 'enemy.png'))
        w, h = img.get_width(), img.get_height()
        enemyImg.append(img)
        # spawn evitando esattamente i bordi
        enemyX.append(random.randint(1, screen_width - w - 1))
        enemyY.append(random.randint(int(0.05*screen_height), int(0.20*screen_height)))
        enemyX_change.append(2)
        enemyY_change.append(20)

    # Proiettile
    bulletImg    = pygame.image.load(os.path.join(IMG_DIR, 'bullet.png'))
    bw, bh       = bulletImg.get_width(), bulletImg.get_height()
    bulletX      = 0
    bulletY      = screen_height - ph - bh - 10
    bullet_state = "ready"

    # Font
    font_score = pygame.font.Font(os.path.join(FONT_DIR, 'Pixeled.ttf'), 32)
    over_font  = pygame.font.Font(os.path.join(FONT_DIR, 'Pixeled.ttf'), 52)
    textX, textY = 10, 10
    score_value  = 0

    def show_score(x, y):
        surf = font_score.render(f"Score : {score_value}", True, (255,255,255))
        screen.blit(surf, (x, y))

    def game_over_text():
        go_surf = over_font.render("GAME OVER", True, (255,255,255))
        go_rect = go_surf.get_rect(center=(screen_width//2, screen_height//2 - 60))
        screen.blit(go_surf, go_rect)

    def fire_bullet(x, y):
        nonlocal bullet_state
        bullet_state = "fire"
        screen.blit(bulletImg, (x + pw//2 - bw//2, y))

    def is_collision(ex, ey, bx, by):
        return math.hypot(ex - bx, ey - by) < 27

    running = True
    while running:
        dt = clock.tick(fps) / 1000.0
        screen.blit(background, (0, 0))

        # 1) Event handling
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False

            if ev.type == pygame.KEYDOWN:
                # Pausa / Riprendi
                if ev.key == pygame.K_p:
                    if state == 'playing':
                        state = 'paused'
                    elif state == 'paused':
                        state = 'playing'

                # Sparo solo in playing
                if ev.key == pygame.K_SPACE and state == 'playing' and bullet_state == "ready":
                    try: 
                        mixer.Sound(os.path.join(SOUND_DIR, 'laser.wav')).play()
                    except:
                        pass
                    bulletX = playerX
                    fire_bullet(bulletX, bulletY)

                # Restart solo in game_over
                if ev.key == pygame.K_r and state == 'game_over':
                    return restart_game(screen_width, screen_height)

            if ev.type == pygame.KEYUP and ev.key in (pygame.K_LEFT, pygame.K_RIGHT):
                playerX_change = 0

        # 2) Logica e disegno in base allo stato
        if state == 'playing':
            # Muovi giocatore
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                playerX_change = -3
            if keys[pygame.K_RIGHT]:
                playerX_change = 3

            playerX = max(0, min(playerX + playerX_change, screen_width - pw))
            screen.blit(playerImg, (playerX, playerY))

            # Proiettile
            if bullet_state == "fire":
                fire_bullet(bulletX, bulletY)
                bulletY -= bullet_speed * dt
                if bulletY <= 0:
                    bulletY = screen_height - ph - bh - 10
                    bullet_state = "ready"

            # Nemici
            for i in range(num_en):
                # Rimbalzo + discesa
                if enemyX[i] <= 0 or enemyX[i] >= screen_width - enemyImg[i].get_width():
                    enemyX_change[i] *= -1
                    enemyY[i] += enemyY_change[i]

                # Collisione
                if bullet_state == "fire" and is_collision(enemyX[i], enemyY[i], bulletX, bulletY):
                    try: 
                        mixer.Sound(os.path.join(SOUND_DIR, 'explosion.wa')).play()
                    except:
                        pass
                    score_value += 1
                    bullet_state = "ready"
                    bulletY      = screen_height - ph - bh - 10
                    # respawn nemico
                    w, h = enemyImg[i].get_width(), enemyImg[i].get_height()
                    enemyX[i] = random.randint(1, screen_width - w - 1)
                    enemyY[i] = random.randint(int(0.05*screen_height), int(0.20*screen_height))
                    continue

                # Game Over quando raggiunge quota giocatore
                if enemyY[i] + enemyImg[i].get_height() >= playerY:
                    state = 'game_over'
                    break

                # Sposta e disegna
                enemyX[i] += enemyX_change[i]
                screen.blit(enemyImg[i], (enemyX[i], enemyY[i]))

            show_score(textX, textY)

        elif state == 'paused':
            pause_surf = over_font.render("PAUSA - premi P per riprendere", True, (255,255,255))
            pause_rect = pause_surf.get_rect(
                center = (screen_width // 2, screen_height // 2- 20)
            )
            screen.blit(pause_surf, pause_rect)

        else:  # state == 'game_over'
            # Sposta i nemici fuori schermo
            for j in range(num_en):
                enemyY[j] = screen_height + 100

            # Game over display + suono + salvataggio
            game_over_text()
            if not game_over_played:
                over_sound.play()
                if config.PLAYER_ID is not None:
                    savefile.update_score(config.PLAYER_ID, score_value)
                game_over_played = True

            # Prompt per restart
            prompt_surf = font_score.render("Premi R per riavviare", True, (255,255,255))
            prompt_rect = prompt_surf.get_rect(center=(screen_width//2, screen_height//2+20))
            screen.blit(prompt_surf, prompt_rect)

        pygame.display.update()

    pygame.quit()

def restart_game(width: int = 800, height: int = 600):
    main(width, height)

if __name__ == "__main__":
    main()
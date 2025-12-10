import pygame
import sys
import os
import random

# Inicialização
pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pinguim a Salvo")

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
DARK_BLUE = (25, 25, 112)
GREEN = (0, 200, 0)
GOLD = (255, 215, 0)
LIGHT_BLUE = (173, 216, 230)

# Fontes
title_font = pygame.font.Font(None, 72)
menu_font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 36)

# Caminhos
ASSETS_DIR = "assets"
PENGUIN_IMAGE_PATH = os.path.join(ASSETS_DIR, "penguin.png")
BOAT_IMAGE_PATH = os.path.join(ASSETS_DIR, "boat.png")
SHARK_IMAGE_PATH = os.path.join(ASSETS_DIR, "tubarão.png")
BACKGROUND_IMAGE_PATH = os.path.join(ASSETS_DIR, "istockphoto-1810832730-612x612.jpg")
OCEAN_BACKGROUND_PATH = os.path.join(ASSETS_DIR, "mar.jpg")
LEVEL3_BACKGROUND_PATH = os.path.join(ASSETS_DIR, "uma-pintura-de-um-mar-com-nuvens-e-o-oceano-ao-fundo_384401-4657.jpg")  # ← Nova imagem!

# Função segura para carregar imagens
def load_image(path, size=None, use_alpha=True):
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha() if use_alpha else img.convert()
        if size:
            img = pygame.transform.scale(img, size)
        return img
    except pygame.error:
        surf = pygame.Surface(size or (50, 50), pygame.SRCALPHA)
        color = RED if "shark" in path else (50, 150, 255)
        pygame.draw.ellipse(surf, color, surf.get_rect())
        return surf

# Carregar ativos
background_image = load_image(BACKGROUND_IMAGE_PATH, (SCREEN_WIDTH, SCREEN_HEIGHT), False)
ocean_background = load_image(OCEAN_BACKGROUND_PATH, (SCREEN_WIDTH, SCREEN_HEIGHT), False)
level3_background = load_image(LEVEL3_BACKGROUND_PATH, (SCREEN_WIDTH, SCREEN_HEIGHT), False)  # ← Novo fundo!
penguin_image = load_image(PENGUIN_IMAGE_PATH, (100, 100))
boat_image = load_image(BOAT_IMAGE_PATH, (100, 100), True)
shark_image = load_image(SHARK_IMAGE_PATH, (100, 60), True)

# Partículas douradas (efeito especial)
particles = []

# Estados
STATE_MENU = 0
STATE_LEVEL1 = 1
STATE_LEVEL2 = 2
STATE_LEVEL3 = 3
STATE_TRANSITION = 4
STATE_VICTORY = 5
STATE_GAME_OVER = 6
game_state = STATE_MENU

# Variáveis globais
current_level = 1
score = 0
lives = 3

# Nível 1
boat_rect = boat_image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
falling_penguins = []
level1_target = 5
level1_saved = 0

# Nível 2
player_penguin_rect = None
sharks = []
level2_time_target = 10
level2_start_time = 0

# Nível 3
level3_penguins = []
level3_saved = 0
level3_target = 3
sharks_level3 = []
level3_start_time = 0

# Timers
spawn_timer = 0
shark_spawn_timer = 0

# Botões
class Button:
    def __init__(self, text, x, y, w, h, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect, border_radius=10)
        pygame.draw.rect(surf, WHITE, self.rect, 2, border_radius=10)
        txt = menu_font.render(self.text, True, WHITE)
        surf.blit(txt, txt.get_rect(center=self.rect.center))
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

play_button = Button("JOGAR", 300, 350, 200, 60, DARK_BLUE)
restart_button = Button("REINICIAR", 275, 350, 250, 60, GREEN)

# Reiniciar jogo
def reset_game():
    global game_state, current_level, score, lives
    global falling_penguins, sharks, level1_saved, level3_penguins, level3_saved
    global player_penguin_rect, sharks_level3, particles
    global boat_rect, spawn_timer, shark_spawn_timer

    game_state = STATE_LEVEL1
    current_level = 1
    score = 0
    lives = 3
    level1_saved = 0
    level3_saved = 0
    falling_penguins = []
    level3_penguins = []
    sharks = []
    sharks_level3 = []
    player_penguin_rect = None
    particles = []  # Limpar partículas
    boat_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)
    spawn_timer = 0
    shark_spawn_timer = 0

def spawn_falling_penguin():
    x = random.randint(50, SCREEN_WIDTH - 50)
    y = -100
    rect = penguin_image.get_rect(center=(x, y))
    return rect

def spawn_shark(level=2):
    side = random.choice(['top', 'bottom', 'left', 'right'])
    speed = 1.8 if level == 2 else 3.0
    if side == 'top':
        x = random.randint(0, SCREEN_WIDTH)
        y = -60
        dx = random.uniform(-0.8, 0.8)
        dy = random.uniform(1.0, 1.5) * speed / 2
    elif side == 'bottom':
        x = random.randint(0, SCREEN_WIDTH)
        y = SCREEN_HEIGHT + 60
        dx = random.uniform(-0.8, 0.8)
        dy = -random.uniform(1.0, 1.5) * speed / 2
    elif side == 'left':
        x = -60
        y = random.randint(0, SCREEN_HEIGHT)
        dx = random.uniform(1.0, 1.5) * speed / 2
        dy = random.uniform(-0.8, 0.8)
    else:
        x = SCREEN_WIDTH + 60
        y = random.randint(0, SCREEN_HEIGHT)
        dx = -random.uniform(1.0, 1.5) * speed / 2
        dy = random.uniform(-0.8, 0.8)
    rect = shark_image.get_rect(center=(x, y))
    return {"rect": rect, "dx": dx, "dy": dy}

def create_particles(pos):
    for _ in range(20):
        angle = random.uniform(0, 360)
        speed = random.uniform(1, 3)
        vx = speed * pygame.math.Vector2(1, 0).rotate(angle).x
        vy = speed * pygame.math.Vector2(1, 0).rotate(angle).y
        particles.append({"pos": list(pos), "vel": [vx, vy], "life": 40})

# Loop principal
def game_loop():
    global game_state, current_level, score, lives
    global falling_penguins, sharks, level1_saved, level3_penguins, level3_saved
    global player_penguin_rect, sharks_level3, level2_start_time, level3_start_time
    global spawn_timer, shark_spawn_timer, particles

    clock = pygame.time.Clock()
    running = True
    transition_timer = 0
    transition_text = ""

    while running:
        current_time = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game_state == STATE_MENU and play_button.is_clicked(mouse_pos):
                    reset_game()
                if game_state in [STATE_GAME_OVER, STATE_VICTORY] and restart_button.is_clicked(mouse_pos):
                    reset_game()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and game_state == STATE_MENU:
                    reset_game()
                if event.key == pygame.K_SPACE and game_state in [STATE_GAME_OVER, STATE_VICTORY]:
                    reset_game()

        # Atualizar partículas
        for p in particles[:]:
            p["pos"][0] += p["vel"][0]
            p["pos"][1] += p["vel"][1]
            p["life"] -= 1
            if p["life"] <= 0:
                particles.remove(p)

        # --- NÍVEL 1 ---
        if game_state == STATE_LEVEL1:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]: boat_rect.x -= 5
            if keys[pygame.K_RIGHT]: boat_rect.x += 5
            if keys[pygame.K_UP]: boat_rect.y -= 5
            if keys[pygame.K_DOWN]: boat_rect.y += 5
            boat_rect.clamp_ip(screen.get_rect())

            if len(falling_penguins) < 2 and current_time - spawn_timer > 2000:
                falling_penguins.append(spawn_falling_penguin())
                spawn_timer = current_time

            for p in falling_penguins[:]:
                p.y += 2
                if boat_rect.colliderect(p):
                    falling_penguins.remove(p)
                    level1_saved += 1
                    score += 10
                    if level1_saved >= level1_target:
                        current_level = 2
                        game_state = STATE_TRANSITION
                        transition_text = "NÍVEL 2: SOBREVIVA!"
                        transition_timer = current_time
                    continue
                if p.top > SCREEN_HEIGHT:
                    falling_penguins.remove(p)
                    lives -= 1
                    if lives <= 0:
                        game_state = STATE_GAME_OVER

        # --- NÍVEL 2 ---
        elif game_state == STATE_LEVEL2:
            if player_penguin_rect is None:
                player_penguin_rect = penguin_image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                level2_start_time = current_time

            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]: player_penguin_rect.x -= 6
            if keys[pygame.K_RIGHT]: player_penguin_rect.x += 6
            if keys[pygame.K_UP]: player_penguin_rect.y -= 6
            if keys[pygame.K_DOWN]: player_penguin_rect.y += 6
            player_penguin_rect.clamp_ip(screen.get_rect())

            elapsed = (current_time - level2_start_time) // 1000
            if elapsed >= level2_time_target:
                current_level = 3
                game_state = STATE_TRANSITION
                transition_text = "NÍVEL 3: RESGATE SOB ATAQUE!"
                transition_timer = current_time

            if current_time - shark_spawn_timer > 1800:
                sharks.append(spawn_shark(level=2))
                shark_spawn_timer = current_time

            for shark in sharks[:]:
                shark["rect"].x += shark["dx"]
                shark["rect"].y += shark["dy"]
                if player_penguin_rect and player_penguin_rect.colliderect(shark["rect"]):
                    lives -= 1
                    sharks.remove(shark)
                    if lives <= 0:
                        game_state = STATE_GAME_OVER

        # --- NÍVEL 3 ---
        elif game_state == STATE_LEVEL3:
            if player_penguin_rect is None:
                player_penguin_rect = penguin_image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                level3_start_time = current_time

            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]: player_penguin_rect.x -= 6
            if keys[pygame.K_RIGHT]: player_penguin_rect.x += 6
            if keys[pygame.K_UP]: player_penguin_rect.y -= 6
            if keys[pygame.K_DOWN]: player_penguin_rect.y += 6
            player_penguin_rect.clamp_ip(screen.get_rect())

            # Spawnar pinguins
            if len(level3_penguins) < 2 and current_time - spawn_timer > 2500:
                level3_penguins.append(spawn_falling_penguin())
                spawn_timer = current_time

            # Spawnar tubarões rápidos
            if current_time - shark_spawn_timer > 1000:
                sharks_level3.append(spawn_shark(level=3))
                shark_spawn_timer = current_time

            # Atualizar pinguins
            for p in level3_penguins[:]:
                p.y += 3
                if player_penguin_rect.colliderect(p):
                    level3_penguins.remove(p)
                    level3_saved += 1
                    score += 20
                    create_particles(p.center)  # ✨ Efeito especial: partículas douradas
                    if level3_saved >= level3_target:
                        game_state = STATE_VICTORY
                    continue
                if p.top > SCREEN_HEIGHT:
                    level3_penguins.remove(p)

            # Atualizar tubarões
            for shark in sharks_level3[:]:
                shark["rect"].x += shark["dx"]
                shark["rect"].y += shark["dy"]
                if player_penguin_rect and player_penguin_rect.colliderect(shark["rect"]):
                    lives -= 1
                    sharks_level3.remove(shark)
                    if lives <= 0:
                        game_state = STATE_GAME_OVER

        # --- Transição ---
        elif game_state == STATE_TRANSITION:
            if current_time - transition_timer > 2000:
                if current_level == 2:
                    game_state = STATE_LEVEL2
                    player_penguin_rect = None
                elif current_level == 3:
                    game_state = STATE_LEVEL3
                    player_penguin_rect = None
                    level3_penguins = []

        # --- DESENHO ---
        if game_state == STATE_LEVEL3:
            screen.blit(level3_background, (0, 0)) if level3_background else screen.fill((0, 105, 148))
        elif game_state == STATE_LEVEL2:
            screen.blit(ocean_background, (0, 0)) if ocean_background else screen.fill((0, 105, 148))
        else:
            screen.blit(background_image, (0, 0)) if background_image else screen.fill(LIGHT_BLUE)

        if game_state == STATE_MENU:
            title = title_font.render("Pinguim a Salvo", True, WHITE)
            screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 200)))
            play_button.draw(screen)

        elif game_state == STATE_LEVEL1:
            for p in falling_penguins:
                screen.blit(penguin_image, p)
            screen.blit(boat_image, boat_rect)
            screen.blit(small_font.render(f"Salvos: {level1_saved}/{level1_target}", True, WHITE), (10, 10))
            screen.blit(small_font.render(f"Vidas: {lives}", True, WHITE), (10, 50))

        elif game_state == STATE_LEVEL2:
            for shark in sharks:
                screen.blit(shark_image, shark["rect"])
            if player_penguin_rect:
                screen.blit(penguin_image, player_penguin_rect)
            elapsed = (current_time - level2_start_time) // 1000
            screen.blit(small_font.render(f"Tempo: {elapsed}/{level2_time_target}s", True, WHITE), (10, 10))
            screen.blit(small_font.render(f"Vidas: {lives}", True, WHITE), (10, 50))

        elif game_state == STATE_LEVEL3:
            for p in level3_penguins:
                screen.blit(penguin_image, p)
            for shark in sharks_level3:
                screen.blit(shark_image, shark["rect"])
            if player_penguin_rect:
                screen.blit(penguin_image, player_penguin_rect)
            screen.blit(small_font.render(f"Resgatados: {level3_saved}/{level3_target}", True, WHITE), (10, 10))
            screen.blit(small_font.render(f"Vidas: {lives}", True, WHITE), (10, 50))
            # Desenhar partículas douradas
            for p in particles:
                pygame.draw.circle(screen, GOLD, p["pos"], 4)

        elif game_state == STATE_TRANSITION:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            msg = title_font.render(transition_text, True, GOLD)
            screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

        elif game_state == STATE_VICTORY:
            screen.blit(level3_background, (0, 0)) if level3_background else screen.fill((0, 105, 148))
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            screen.blit(title_font.render("VITÓRIA!", True, GOLD), (SCREEN_WIDTH // 2 - 150, 180))
            screen.blit(small_font.render(f"Pontuação total: {score}", True, WHITE), (SCREEN_WIDTH // 2 - 120, 260))
            screen.blit(small_font.render("Você salvou todos os pinguins! 🐧", True, WHITE), (SCREEN_WIDTH // 2 - 200, 300))
            restart_button.draw(screen)

        elif game_state == STATE_GAME_OVER:
            bg = level3_background if current_level == 3 else (ocean_background if current_level > 1 else background_image)
            if bg:
                screen.blit(bg, (0, 0))
            else:
                screen.fill((0, 105, 148) if current_level > 1 else LIGHT_BLUE)
            # Efeito de pulsação vermelha suave
            pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 0, 0, int(40 * pulse)))
            screen.blit(overlay, (0, 0))
            screen.blit(title_font.render("FIM DE JOGO", True, WHITE), (SCREEN_WIDTH // 2 - 200, 200))
            screen.blit(small_font.render(f"Pontuação: {score}", True, WHITE), (SCREEN_WIDTH // 2 - 120, 280))
            restart_button.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    game_loop()
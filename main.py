import asyncio
import pygame
import time
import random

# --- Setup ---
pygame.init()

WIDTH, HEIGHT = 800, 600
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cool Game")

PLAYER_VELOCITY = 10
JUMP_HEIGHT = 20
GRAVITY = 1

# --- Load background & font ---
BG = pygame.image.load("Background.png").convert()
BG = pygame.transform.scale(BG, (WIDTH, HEIGHT))

FONT = pygame.font.SysFont("timesnewroman", 30)

# --- Load player image ---
player_img = pygame.image.load("Cat drawing .png").convert_alpha()
PLAYER_WIDTH, PLAYER_HEIGHT = 200, 120
player_img = pygame.transform.scale(player_img, (PLAYER_WIDTH, PLAYER_HEIGHT))

# --- Load grass ---
grass_img = pygame.image.load("grassy.png").convert_alpha()
GRASS_HEIGHT = 100  # height of your grass image
grass_img = pygame.transform.scale(grass_img, (WIDTH, GRASS_HEIGHT))
GRASS_TOP = HEIGHT - GRASS_HEIGHT  # Y coordinate of the top of the grass


# --- Player Sprite Class ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = GRASS_TOP  # stand on top of grass

        # Jumping attributes
        self.jumping = False
        self.velocity_y = 0

    def update(self, keys):
        # Horizontal movement
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= PLAYER_VELOCITY
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += PLAYER_VELOCITY


        # Start jump
        if not self.jumping and keys[pygame.K_SPACE]:
            self.jumping = True
            self.velocity_y = -JUMP_HEIGHT  # negative because top-left is 0,0

        # Apply jump & gravity
        if self.jumping:
            self.rect.y += self.velocity_y
            self.velocity_y += GRAVITY

            # Land on grass
            if self.rect.bottom >= GRASS_TOP:
                self.rect.bottom = GRASS_TOP
                self.jumping = False
                self.velocity_y = 0


# --- Projectile Sprite Class ---
class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, velocity=5):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill((255, 0, 0))  #
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.velocity = velocity

    def update(self):
        self.rect.x += self.velocity
        # Remove if it goes off screen
        if self.rect.left > WIDTH:
            self.kill()


# --- Draw Function ---
def draw(bg, player_group, projectile_group, elapsed_time):
    WINDOW.blit(bg, (0, 0))
    # Draw grass
    WINDOW.blit(grass_img, (0, GRASS_TOP))
    # Draw timer
    time_text = FONT.render(f"Time: {round(elapsed_time)}s", True, "pink")
    WINDOW.blit(time_text, (10, 10))
    # Draw sprites
    projectile_group.draw(WINDOW)
    player_group.draw(WINDOW)
    pygame.display.update()


# --- Main Loop ---
async def main():
    clock = pygame.time.Clock()
    run = True
    hit = False

    player = Player()
    all_sprites = pygame.sprite.Group(player)
    projectiles = pygame.sprite.Group()

    start_time = time.time()
    spawn_timer = 0

    while run:
        clock.tick(60)  # 60 FPS
        elapsed_time = time.time() - start_time

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        keys = pygame.key.get_pressed()
        player.update(keys)

        # --- Spawn Projectiles ---
        spawn_timer += 1
        if spawn_timer >= 90:  # spawn roughly every 1.5 seconds at 60 FPS
            spawn_timer = 0
            y_pos = random.randint(GRASS_TOP - 150, GRASS_TOP - 30)  # spawn above grass
            projectile = Projectile(x=-30, y=y_pos, velocity=5)
            projectiles.add(projectile)

        # --- Update Projectiles ---
        projectiles.update()

        # --- Collision ---
        if pygame.sprite.spritecollideany(player, projectiles):
            projectiles.remove(projectile)
            hit = True

        if hit:
            lost_text = FONT.render("YOU WON!!!", 1, "yellow")
            WINDOW.blit(lost_text, (WIDTH/2 - lost_text.get_width()/2, HEIGHT/2 - lost_text.get_height()/2))
            pygame.display.update()
            pygame.time.delay(5000)
            break


        draw(BG, all_sprites, projectiles, elapsed_time)

    pygame.quit()


# --- Run game in browser ---
if __name__ == "__main__":
    asyncio.run(main())
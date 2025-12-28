import pygame
import sys
import math

# Инициализация
pygame.init()
screen = pygame.display.set_mode((800, 400))
pygame.display.set_caption("Mario - Simple Version")
clock = pygame.time.Clock()

# Цвета
SKY_BLUE = (113, 197, 207)
GROUND_COLOR = (111, 196, 69)
PLAYER_COLOR = (255, 100, 100)
COIN_COLOR = (255, 215, 0)
ENEMY_COLOR = (220, 20, 60)

# Камера
camera_x = 0
LEVEL_WIDTH = 2000

# Игрок
player = pygame.Rect(100, 250, 30, 50)
player_vel_y = 0
player_vel_x = 0
on_ground = False
score = 0
alive = True
facing_right = True

# Физика
GRAVITY = 0.8
JUMP_FORCE = -15
MAX_FALL_SPEED = 20
PLAYER_SPEED = 5

# Платформы
platforms = [
    pygame.Rect(0, 300, LEVEL_WIDTH, 100),  # Основная земля
    pygame.Rect(200, 220, 100, 20),
    pygame.Rect(400, 180, 100, 20),
    pygame.Rect(600, 140, 100, 20),
    pygame.Rect(800, 200, 100, 20),
    pygame.Rect(1000, 160, 100, 20),
    pygame.Rect(1200, 220, 100, 20),
    pygame.Rect(1400, 180, 100, 20),
    pygame.Rect(1600, 140, 100, 20),
    pygame.Rect(1800, 200, 100, 20),
]

# Монеты
coins = []
coin_animation = 0
for x in range(200, 1900, 200):
    coins.append(pygame.Rect(x, 100 if x % 400 == 0 else 150, 15, 15))

# Враги
enemies = []
enemy_id_counter = 1
for x, y in [(300, 270), (550, 230), (800, 190),
             (1050, 270), (1300, 230), (1550, 190), (1800, 270)]:
    enemies.append({
        'id': enemy_id_counter,
        'rect': pygame.Rect(x, y, 30, 30),
        'direction': 1 if enemy_id_counter % 2 == 0 else -1,
        'original_x': x,
        'move_range': 100
    })
    enemy_id_counter += 1

# Шрифт
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)

# Часы для анимации
animation_timer = 0


# Функция для проверки коллизий (ИСПРАВЛЕННАЯ)
def check_collision(player_rect, platforms_list, current_vel_x, current_vel_y):
    """Проверяет коллизии игрока с платформами"""
    on_ground_flag = False

    # Проверяем вертикальные коллизии
    player_rect.y += current_vel_y
    for platform in platforms_list:
        if player_rect.colliderect(platform):
            # Падает вниз
            if current_vel_y > 0:
                player_rect.bottom = platform.top
                on_ground_flag = True
                current_vel_y = 0
            # Летит вверх
            elif current_vel_y < 0:
                player_rect.top = platform.bottom
                current_vel_y = 0
            break

    # Проверяем горизонтальные коллизии
    player_rect.x += current_vel_x
    for platform in platforms_list:
        if player_rect.colliderect(platform):
            # Двигается вправо
            if current_vel_x > 0:
                player_rect.right = platform.left
                current_vel_x = 0
            # Двигается влево
            elif current_vel_x < 0:
                player_rect.left = platform.right
                current_vel_x = 0
            break

    return player_rect, current_vel_x, current_vel_y, on_ground_flag


# Основной цикл
while True:
    delta_time = clock.get_time() / 16.0
    animation_timer += 0.1

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # Прыжок
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and on_ground:
                player_vel_y = JUMP_FORCE
                on_ground = False
            # Перезапуск игры
            if event.key == pygame.K_r:
                player = pygame.Rect(100, 250, 30, 50)
                player_vel_y = 0
                player_vel_x = 0
                camera_x = 0
                score = 0
                alive = True
                # Восстанавливаем врагов
                enemies.clear()
                enemy_id_counter = 1
                for x, y in [(300, 270), (550, 230), (800, 190),
                             (1050, 270), (1300, 230), (1550, 190), (1800, 270)]:
                    enemies.append({
                        'id': enemy_id_counter,
                        'rect': pygame.Rect(x, y, 30, 30),
                        'direction': 1 if enemy_id_counter % 2 == 0 else -1,
                        'original_x': x,
                        'move_range': 100
                    })
                    enemy_id_counter += 1

    # Управление
    keys = pygame.key.get_pressed()
    target_vel_x = 0

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        target_vel_x = -PLAYER_SPEED
        facing_right = False
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        target_vel_x = PLAYER_SPEED
        facing_right = True

    # Плавное изменение скорости
    if target_vel_x == 0:
        player_vel_x *= 0.8  # Торможение
    else:
        player_vel_x = target_vel_x

    # Гравитация
    player_vel_y += GRAVITY
    player_vel_y = min(player_vel_y, MAX_FALL_SPEED)

    # Сохраняем позицию игрока перед проверкой коллизий
    old_player_rect = player.copy()

    # Проверка коллизий с платформами
    player, player_vel_x, player_vel_y, on_ground = check_collision(
        player, platforms, player_vel_x, player_vel_y
    )

    # Границы уровня
    if player.left < 0:
        player.left = 0
        player_vel_x = 0
    if player.right > LEVEL_WIDTH:
        player.right = LEVEL_WIDTH
        player_vel_x = 0

    # Падение вниз
    if player.top > 400:
        # Респавним игрока на безопасной позиции
        player.x = max(100, min(player.x, LEVEL_WIDTH - 50))
        player.y = 250
        player_vel_y = 0
        player_vel_x = 0
        score = max(0, score - 1)
        on_ground = True

    # Обновление камеры
    target_camera_x = player.centerx - 400
    camera_x += (target_camera_x - camera_x) * 0.1
    camera_x = max(0, min(camera_x, LEVEL_WIDTH - 800))

    # Анимация монет
    coin_bounce = math.sin(animation_timer) * 3

    # Сбор монет
    coins_to_remove = []
    for coin in coins:
        if player.colliderect(coin):
            coins_to_remove.append(coin)
            score += 1

    for coin in coins_to_remove:
        coins.remove(coin)

    # Движение врагов
    for enemy in enemies:
        # Простое патрулирование
        enemy['rect'].x = enemy['original_x'] + math.sin(animation_timer * 0.5 + enemy['id']) * enemy['move_range']

        # Проверяем, стоит ли враг на платформе
        enemy_on_ground = False
        temp_rect = enemy['rect'].copy()
        temp_rect.y += 2

        for platform in platforms:
            if temp_rect.colliderect(platform):
                enemy_on_ground = True
                enemy['rect'].bottom = platform.top
                break

        # Если враг не на платформе, возвращаем его на исходную высоту
        if not enemy_on_ground:
            for platform in platforms:
                if enemy['rect'].colliderect(pygame.Rect(platform.x, platform.y - 30, platform.width, 30)):
                    enemy['rect'].bottom = platform.top
                    break

    # Столкновение с врагами
    enemies_to_remove = []
    player_hit = False

    for enemy in enemies:
        if player.colliderect(enemy['rect']):
            # Если игрок прыгает на врага сверху
            if player_vel_y > 0 and player.bottom <= enemy['rect'].top + 10:
                enemies_to_remove.append(enemy)
                player_vel_y = -12
                score += 2
                on_ground = False
            else:
                player_hit = True

    # Удаляем побеждённых врагов
    for enemy in enemies_to_remove:
        enemies.remove(enemy)

    # Если игрок умер
    if player_hit:
        player.x = max(100, player.x - 200)
        player.y = 250
        player_vel_y = 0
        player_vel_x = 0
        score = max(0, score - 3)
        on_ground = True

    # Отрисовка
    screen.fill(SKY_BLUE)

    # Рисуем платформы
    for platform in platforms:
        platform_rect = pygame.Rect(
            platform.x - camera_x,
            platform.y,
            platform.width,
            platform.height
        )
        pygame.draw.rect(screen, GROUND_COLOR, platform_rect)
        pygame.draw.rect(screen, (94, 176, 59),
                         (platform_rect.x, platform_rect.y, platform_rect.width, 5))
        pygame.draw.rect(screen, (0, 0, 0), platform_rect, 1)

    # Рисуем монеты
    for coin in coins:
        coin_y = coin.y + coin_bounce if coin.y < 200 else coin.y
        coin_rect = pygame.Rect(
            coin.x - camera_x,
            coin_y,
            coin.width,
            coin.height
        )
        pygame.draw.circle(screen, COIN_COLOR, coin_rect.center, 8)
        pygame.draw.circle(screen, (255, 255, 200),
                           (coin_rect.centerx - 3, coin_rect.centery - 3), 3)

    # Рисуем врагов
    for enemy in enemies:
        enemy_rect = pygame.Rect(
            enemy['rect'].x - camera_x,
            enemy['rect'].y,
            enemy['rect'].width,
            enemy['rect'].height
        )

        # Тело
        pygame.draw.rect(screen, ENEMY_COLOR, enemy_rect, 0, 5)

        # Глаза
        eye_offset = 5 if math.sin(animation_timer * 0.5 + enemy['id']) > 0 else -5
        pygame.draw.circle(screen, (255, 255, 255),
                           (enemy_rect.x + 15 + eye_offset, enemy_rect.y + 10), 4)
        pygame.draw.circle(screen, (0, 0, 0),
                           (enemy_rect.x + 15 + eye_offset, enemy_rect.y + 10), 2)

        # Номер врага
        enemy_text = small_font.render(f"#{enemy['id']}", True, (255, 255, 255))
        screen.blit(enemy_text, (enemy_rect.x + 10, enemy_rect.y - 15))

    # Рисуем игрока
    player_rect = pygame.Rect(
        player.x - camera_x,
        player.y,
        player.width,
        player.height
    )

    # Тело
    pygame.draw.rect(screen, PLAYER_COLOR, player_rect, 0, 3)

    # Голова
    head_y_offset = math.sin(animation_timer * 2) * 2 if on_ground else 0
    head_center = (player_rect.x + 15, player_rect.y - 6 + head_y_offset)
    pygame.draw.circle(screen, (255, 220, 180), head_center, 12)

    # Глаза
    eye_offset = 3 if facing_right else -3
    pygame.draw.circle(screen, (50, 50, 150),
                       (head_center[0] + eye_offset, head_center[1] - 2), 4)
    pygame.draw.circle(screen, (0, 0, 0),
                       (head_center[0] + eye_offset, head_center[1] - 2), 2)

    # Интерфейс
    pygame.draw.rect(screen, (0, 0, 0, 128), (5, 5, 250, 160), 0, 10)
    pygame.draw.rect(screen, (255, 255, 255), (5, 5, 250, 160), 2, 10)

    score_text = font.render(f"Счёт: {score}", True, (255, 255, 255))
    screen.blit(score_text, (15, 15))

    coins_text = font.render(f"Монеты: {len(coins)}", True, (255, 255, 255))
    screen.blit(coins_text, (15, 50))

    enemies_text = font.render(f"Враги: {len(enemies)}", True, (255, 255, 255))
    screen.blit(enemies_text, (15, 85))

    progress = min(100, int(player.x / LEVEL_WIDTH * 100))
    pygame.draw.rect(screen, (100, 100, 100), (15, 120, 200, 15), 0, 7)
    pygame.draw.rect(screen, (0, 255, 0), (15, 120, progress * 2, 15), 0, 7)
    pygame.draw.rect(screen, (255, 255, 255), (15, 120, 200, 15), 1, 7)

    progress_text = small_font.render(f"Прогресс: {progress}%", True, (255, 255, 255))
    screen.blit(progress_text, (15, 140))

    # Статус игрока
    status = "В воздухе" if not on_ground else "На земле"
    status_text = small_font.render(f"Статус: {status}", True, (255, 255, 255))
    screen.blit(status_text, (15, 165))

    # Управление
    controls = [
        "Управление:",
        "← → / A D - Движение",
        "ПРОБЕЛ - Прыжок",
        "R - Перезапуск"
    ]

    for i, text in enumerate(controls):
        control_text = small_font.render(text, True, (255, 255, 255))
        screen.blit(control_text, (600, 10 + i * 25))

    pygame.display.flip()
    clock.tick(60)
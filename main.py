import pygame
import sys
import random
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
PADDLE_WIDTH, PADDLE_HEIGHT = 15, 100
BALL_SIZE = 15
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Пинг-понг")
clock = pygame.time.Clock()

# Звуковые эффекты
try:
    # Звук отскока от стенки
    wall_hit_sound = pygame.mixer.Sound(pygame.mixer.Sound(buffer=bytes([128]*44100)))
    wall_hit_sound.set_volume(0.3)
    
    # Звук отскока от ракетки
    paddle_hit_sound = pygame.mixer.Sound(pygame.mixer.Sound(buffer=bytes([128]*44100)))
    paddle_hit_sound.set_volume(0.5)
    
    # Звук забития гола
    goal_sound = pygame.mixer.Sound(pygame.mixer.Sound(buffer=bytes([128]*44100)))
    goal_sound.set_volume(0.7)
    
    print("Звуки загружены успешно!")
except:
    print("Ошибка загрузки звуков. Игра будет работать без звука.")
    wall_hit_sound = None
    paddle_hit_sound = None
    goal_sound = None

# Ракетки
left_paddle = pygame.Rect(20, HEIGHT // 2 - PADDLE_HEIGHT // 2, PADDLE_WIDTH, PADDLE_HEIGHT)
right_paddle = pygame.Rect(WIDTH - 20 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2, PADDLE_WIDTH, PADDLE_HEIGHT)

# Мяч
ball = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2, BALL_SIZE, BALL_SIZE)
ball_speed_x = 7 * random.choice((1, -1))
ball_speed_y = 7 * random.choice((1, -1))

# Счет
left_score = 0
right_score = 0
font = pygame.font.Font(None, 36)

def reset_ball():
    """Сброс мяча в центр"""
    ball.center = (WIDTH // 2, HEIGHT // 2)
    return 7 * random.choice((1, -1)), 7 * random.choice((1, -1))

def draw_objects():
    """Отрисовка всех объектов"""
    screen.fill(BLACK)
    
    # Рисуем разделительную линию
    pygame.draw.aaline(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT))
    
    # Рисуем ракетки
    pygame.draw.rect(screen, BLUE, left_paddle)
    pygame.draw.rect(screen, RED, right_paddle)
    
    # Рисуем мяч
    pygame.draw.ellipse(screen, WHITE, ball)
    
    # Рисуем счет
    left_text = font.render(str(left_score), True, WHITE)
    right_text = font.render(str(right_score), True, WHITE)
    screen.blit(left_text, (WIDTH // 4, 20))
    screen.blit(right_text, (3 * WIDTH // 4, 20))

def move_paddles():
    """Движение ракеток"""
    keys = pygame.key.get_pressed()
    
    # Левая ракетка (W/S)
    if keys[pygame.K_w] and left_paddle.top > 0:
        left_paddle.y -= 7
    if keys[pygame.K_s] and left_paddle.bottom < HEIGHT:
        left_paddle.y += 7
    
    # Правая ракетка (Up/Down)
    if keys[pygame.K_UP] and right_paddle.top > 0:
        right_paddle.y -= 7
    if keys[pygame.K_DOWN] and right_paddle.bottom < HEIGHT:
        right_paddle.y += 7

def move_ball():
    """Движение мяча и обработка столкновений"""
    global ball_speed_x, ball_speed_y, left_score, right_score
    
    ball.x += ball_speed_x
    ball.y += ball_speed_y
    
    # Столкновение с верхней и нижней стенкой
    if ball.top <= 0 or ball.bottom >= HEIGHT:
        ball_speed_y *= -1
        if wall_hit_sound:
            wall_hit_sound.play()
    
    # Столкновение с ракетками
    if ball.colliderect(left_paddle) and ball_speed_x < 0:
        if abs(ball.left - left_paddle.right) < 10:
            ball_speed_x *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
        elif abs(ball.bottom - left_paddle.top) < 10 and ball_speed_y > 0:
            ball_speed_y *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
        elif abs(ball.top - left_paddle.bottom) < 10 and ball_speed_y < 0:
            ball_speed_y *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
    
    if ball.colliderect(right_paddle) and ball_speed_x > 0:
        if abs(ball.right - right_paddle.left) < 10:
            ball_speed_x *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
        elif abs(ball.bottom - right_paddle.top) < 10 and ball_speed_y > 0:
            ball_speed_y *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
        elif abs(ball.top - right_paddle.bottom) < 10 and ball_speed_y < 0:
            ball_speed_y *= -1
            if paddle_hit_sound:
                paddle_hit_sound.play()
    
    # Забитие гола
    if ball.left <= 0:
        right_score += 1
        if goal_sound:
            goal_sound.play()
        ball_speed_x, ball_speed_y = reset_ball()
    
    if ball.right >= WIDTH:
        left_score += 1
        if goal_sound:
            goal_sound.play()
        ball_speed_x, ball_speed_y = reset_ball()

# Главный игровой цикл
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Пауза при нажатии пробела
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                pause = True
                pause_text = font.render("ПАУЗА - Нажмите SPACE для продолжения", True, WHITE)
                screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2))
                pygame.display.flip()
                
                while pause:
                    for e in pygame.event.get():
                        if e.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        elif e.type == pygame.KEYDOWN:
                            if e.key == pygame.K_SPACE:
                                pause = False
    
    move_paddles()
    move_ball()
    draw_objects()
    
    pygame.display.flip()
    clock.tick(FPS)
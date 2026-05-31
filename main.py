import pygame
import random
import sys

# Инициализация Pygame
pygame.init()

# Константы
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 20
CELL_WIDTH = WINDOW_WIDTH // CELL_SIZE
CELL_HEIGHT = WINDOW_HEIGHT // CELL_SIZE
FPS = 10

# Цвета (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 150, 0)
GRAY = (128, 128, 128)

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    """Класс змейки"""

    def __init__(self):
        # Начальная позиция: центр экрана
        start_x = CELL_WIDTH // 2
        start_y = CELL_HEIGHT // 2
        self.body = [(start_x, start_y)]
        self.direction = RIGHT
        self.grow_flag = False

    def move(self):
        """Движение змейки"""
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        self.body.insert(0, new_head)

        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self):
        """Увеличение длины змейки"""
        self.grow_flag = True

    def check_collision(self):
        """Проверка столкновения со стенами или самим собой"""
        head = self.body[0]

        # Столкновение со стенами
        if (head[0] < 0 or head[0] >= CELL_WIDTH or
                head[1] < 0 or head[1] >= CELL_HEIGHT):
            return True

        # Столкновение с самим собой
        if head in self.body[1:]:
            return True

        return False

    def change_direction(self, new_direction):
        """Изменение направления (нельзя развернуться на 180 градусов)"""
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction

    def draw(self, screen):
        """Отрисовка змейки"""
        for i, segment in enumerate(self.body):
            rect = pygame.Rect(
                segment[0] * CELL_SIZE,
                segment[1] * CELL_SIZE,
                CELL_SIZE - 1,
                CELL_SIZE - 1
            )
            # Голова зелёная, тело светлее
            if i == 0:
                pygame.draw.rect(screen, DARK_GREEN, rect)
            else:
                pygame.draw.rect(screen, GREEN, rect)


class Food:
    """Класс еды"""

    def __init__(self, snake_body):
        self.position = (0, 0)
        self.randomize_position(snake_body)

    def randomize_position(self, snake_body):
        """Генерация случайной позиции, не занятой змейкой"""
        while True:
            pos = (random.randint(0, CELL_WIDTH - 1),
                   random.randint(0, CELL_HEIGHT - 1))
            if pos not in snake_body:
                self.position = pos
                break

    def draw(self, screen):
        """Отрисовка еды"""
        rect = pygame.Rect(
            self.position[0] * CELL_SIZE,
            self.position[1] * CELL_SIZE,
            CELL_SIZE - 1,
            CELL_SIZE - 1
        )
        pygame.draw.rect(screen, RED, rect)


class Game:
    """Основной класс игры"""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Змейка")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.reset_game()

    def reset_game(self):
        """Сброс игры до начального состояния"""
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False
        self.fps = FPS

    def handle_events(self):
        """Обработка событий клавиатуры"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        return False

                elif self.paused:
                    if event.key == pygame.K_p:
                        self.paused = False
                    elif event.key == pygame.K_ESCAPE:
                        return False

                else:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(RIGHT)
                    elif event.key == pygame.K_p:
                        self.paused = True
                    elif event.key == pygame.K_ESCAPE:
                        return False

        return True

    def update(self):
        """Обновление игровой логики"""
        if self.game_over or self.paused:
            return

        self.snake.move()

        # Проверка столкновения
        if self.snake.check_collision():
            self.game_over = True
            return

        # Проверка поедания еды
        if self.snake.body[0] == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.randomize_position(self.snake.body)
            # Увеличение скорости каждые 50 очков
            new_fps = FPS + (self.score // 50)
            self.fps = min(new_fps, 20)  # Максимум 20 FPS

    def draw_grid(self):
        """Отрисовка сетки (опционально)"""
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y), 1)

    def draw_score(self):
        """Отрисовка счёта"""
        score_text = self.font.render(f"Счёт: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

    def draw_game_over(self):
        """Отрисовка экрана Game Over"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        game_over_text = self.font.render("GAME OVER", True, RED)
        score_text = self.font.render(f"Финальный счёт: {self.score}", True, WHITE)
        restart_text = self.small_font.render("Нажмите ПРОБЕЛ для новой игры или ESC для выхода", True, WHITE)

        text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))

        self.screen.blit(game_over_text, text_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)

    def draw_pause(self):
        """Отрисовка экрана паузы"""
        pause_text = self.font.render("ПАУЗА", True, WHITE)
        continue_text = self.small_font.render("Нажмите P для продолжения или ESC для выхода", True, WHITE)

        text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20))
        continue_rect = continue_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))

        self.screen.blit(pause_text, text_rect)
        self.screen.blit(continue_text, continue_rect)

    def draw(self):
        """Отрисовка всего на экране"""
        self.screen.fill(BLACK)
        self.draw_grid()
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        self.draw_score()

        if self.game_over:
            self.draw_game_over()
        elif self.paused:
            self.draw_pause()

        pygame.display.flip()

    def run(self):
        """Главный игровой цикл"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)

        pygame.quit()
        sys.exit()


def main():
    """Точка входа в программу"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
import pygame
import math
import random

# SETTINGS
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LEFT_PADDLE_X = 50
RIGHT_PADDLE_X = SCREEN_WIDTH - 70
SCORE_OFFSET = 20
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
TEXT_SPACING = 30

# INIT
pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.NOFRAME)

clock = pygame.time.Clock()

pygame.mouse.set_visible(False)

pygame.display.set_caption("PONG2026")

# CLASSES
class Ball:
    def __init__(self):
        self.size = 10
        self.speed = 700

        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2

        self.dx = 0
        self.dy = 0

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            WHITE,
            (self.x, self.y, self.size, self.size)
        )

class Paddle:

    def __init__(self, x, controls):
        self.width = 20
        self.height = 100

        self.x = x
        self.y = SCREEN_HEIGHT // 2 - self.height // 2

        self.speed = 800
        self.dy = 0

        self.controls = controls

    def handle_input(self):
        keys = pygame.key.get_pressed()

        if self.controls == "WASD":
            if keys[pygame.K_w] or keys[pygame.K_z]:
                self.dy = -1
            elif keys[pygame.K_s]:
                self.dy = 1
            else:
                self.dy = 0

        elif self.controls == "ARROWS":
            if keys[pygame.K_UP]:
                self.dy = -1
            elif keys[pygame.K_DOWN]:
                self.dy = 1
            else:
                self.dy = 0

    def move(self, dt):
        self.y += self.dy * self.speed * dt

    def check_bounds(self):
        if self.y < 0:
            self.y = 0
        if self.y > SCREEN_HEIGHT - self.height:
            self.y = SCREEN_HEIGHT - self.height

    def update(self, dt):
        self.handle_input()
        self.move(dt)
        self.check_bounds()

    def draw(self,screen):
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height))

class Game:
    def __init__(self):
        self.left_score = 0
        self.right_score = 0
        self.left_paddle = Paddle(LEFT_PADDLE_X, "WASD")
        self.right_paddle = Paddle(RIGHT_PADDLE_X, "ARROWS")
        self.ball = Ball()
        Physics.reset_ball(self.ball)
        self.state = MENU
        self.winner = None
        self.win_score = 5

    def check_score(self):
        if self.ball.x + self.ball.size < 0:
            return "right_score"
        
        if self.ball.x + self.ball.size > SCREEN_WIDTH:
            return "left_score"
        
        return None
    
    def update(self, dt):
        if self.state == MENU:
            self.update_menu()
        elif self.state == PLAYING:
            self.update_playing(dt)
        elif self.state == GAME_OVER:
            self.update_game_over()

    def update_playing(self, dt):
        self.left_paddle.update(dt)
        self.right_paddle.update(dt)

        Physics.update(
            self.ball,
            [self.left_paddle, self.right_paddle],
            dt
        )

        event = self.check_score()

        if event == "left_score":
            self.left_score += 1
            Physics.reset_ball(self.ball, direction=-1)

        elif event == "right_score":
            self.right_score += 1
            Physics.reset_ball(self.ball, direction=1)

        self.check_winner()

    def check_winner(self):
        if self.left_score >= self.win_score:
            self.state = GAME_OVER
            self.winner = "LEFT"

        elif self.right_score >= self.win_score:
            self.state = GAME_OVER
            self.winner = "RIGHT"

    def update_menu(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_SPACE]:
            self.state = PLAYING
            Physics.reset_ball(self.ball)

    def update_game_over(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_r]:
            self.left_score = 0
            self.right_score = 0
            self.winner = None
            self.state = MENU

    def draw(self, screen):
        if self.state == MENU:
            self.draw_menu(screen)
        elif self.state == PLAYING:
            self.draw_playing(screen)
        elif self.state == GAME_OVER:
            self.draw_game_over(screen)

    def draw_playing(self, screen):
        x = SCREEN_WIDTH // 2

        for y in range(0, SCREEN_HEIGHT, 30):
            pygame.draw.line(
                screen,
                WHITE,
                (x, y),
                (x, y + 15),
                10
            )

        self.ball.draw(screen)
        self.left_paddle.draw(screen)
        self.right_paddle.draw(screen)

        font = pygame.font.SysFont(None, 200)
        score_text = font.render(
            f"{self.left_score}    {self.right_score}",
            True,
            WHITE
        )
        screen.blit(score_text, score_text.get_rect(midtop=(SCREEN_WIDTH // 2, SCORE_OFFSET)))

    def draw_menu(self, screen):
        font = pygame.font.SysFont(None, 60)
        text = font.render("PONG 2026 - PRESS SPACE", True, WHITE)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

    def draw_game_over(self, screen):
        font = pygame.font.SysFont(None, 60)

        text = font.render(f"{self.winner} WINS!", True, WHITE)
        restart = pygame.font.SysFont(None, 40).render("Press R to restart", True, WHITE)

        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - TEXT_SPACING)))
        screen.blit(restart, restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + TEXT_SPACING)))

class Physics:
    @staticmethod
    def move_ball(ball, dt):
        ball.x += ball.dx * ball.speed * dt
        ball.y += ball.dy * ball.speed * dt

    @staticmethod
    def bounce_walls(ball):
        if ball.y < 0:
            ball.y = 0
            ball.dy *= -1
        elif ball.y > SCREEN_HEIGHT - ball.size:
            ball.y = SCREEN_HEIGHT - ball.size
            ball.dy *= -1
    
    @staticmethod
    def paddle_collision(ball, paddle):
        if (
            ball.x < paddle.x + paddle.width and
            ball.x + ball.size > paddle.x and
            ball.y < paddle.y + paddle.height and
            ball.y + ball.size > paddle.y
        ):
            moving_right = ball.dx > 0

            ball.dx *= -1

            if moving_right:
                ball.x = paddle.x - ball.size
            else:
                ball.x = paddle.x + paddle.width

            hit = (ball.y + ball.size/2) - (paddle.y + paddle.height/2)
            hit /= (paddle.height/2)

            ball.dy = hit
            Physics.normalize(ball)

            return True

        return False
    
    @staticmethod
    def normalize(ball):
        length = math.sqrt(ball.dx**2 + ball.dy**2)

        if length != 0:
            ball.dx /= length
            ball.dy /= length


    @staticmethod
    def update(ball, paddles, dt):
        Physics.move_ball(ball, dt)
        Physics.bounce_walls(ball)

        for p in paddles:
            if Physics.paddle_collision(ball, p):
                break

    @staticmethod
    def reset_ball(ball, direction=None):
        ball.x = SCREEN_WIDTH // 2
        ball.y = SCREEN_HEIGHT // 2

        if direction is None:
            ball.dx = random.choice([-1, 1])
        else:
            ball.dx = direction

        ball.dy = random.uniform(-0.7, 0.7)

        Physics.normalize(ball)            

# INIT GAME STATE
game = Game()

running = True

# MAIN LOOP
while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    dt = clock.tick(60) / 1000

    game.update(dt)

    screen.fill(BLACK)
    game.draw(screen)
    
    pygame.display.flip()

# SHUTDOWN
pygame.quit()

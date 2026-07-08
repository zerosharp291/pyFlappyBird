import random
import os
import sys
import pygame


def resource_path(relative):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(relative)


WIDTH = 600
HEIGHT = 600

clock = pygame.time.Clock()
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

levels = {
    1: resource_path("back.jpg"),
    2: resource_path("back2.jpg"),
    3: resource_path("back3.jpg")
}

current_level = 1

bg = pygame.image.load(levels[current_level])
bg = pygame.transform.scale(bg, (1200, HEIGHT))
ground = pygame.image.load(resource_path("ground.png"))
ground = pygame.transform.scale(ground, (WIDTH + 200, 100))

start_menu = pygame.image.load(resource_path("start_menu.png"))
start_menu = pygame.transform.scale(start_menu, (WIDTH, HEIGHT))

flying = False
game_over = False
playing = False

pipe_gap = 200
pipe_frequence = 1500
last_pipe = pygame.time.get_ticks() - pipe_frequence


def reset_game():
    global score
    pipe_group.empty()
    bird.rect.x = 100
    bird.rect.y = HEIGHT // 2
    score = 0


class Button():
    def __init__(self, x, y, image):
        pygame.sprite.Sprite.__init__(self)
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))

    def draw(self):
        action = False
        mouse_position = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_position):
            if pygame.mouse.get_pressed()[0] == 1:
                action = True
        screen.blit(self.image, self.rect)
        return action


# Кнопка с текстом вместо картинки restart.png
class TextButton():
    def __init__(self, x, y, text, width=200, height=60):
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.text = text
        self.font = pygame.font.Font(None, 36)

    def draw(self):
        action = False
        mouse_position = pygame.mouse.get_pos()

        if self.rect.collidepoint(mouse_position):
            color = (100, 200, 100)
            if pygame.mouse.get_pressed()[0] == 1:
                action = True
        else:
            color = (50, 150, 50)

        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255),
                         self.rect, 3, border_radius=10)

        text_surface = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

        return action


# Труба рисуется программно вместо загрузки pipe.png
class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, position):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((100, 400), pygame.SRCALPHA)

        pipe_color = (76, 175, 80)
        dark_color = (46, 125, 50)
        light_color = (129, 199, 132)

        self.image.fill(pipe_color)
        pygame.draw.rect(self.image, dark_color, (0, 0, 100, 400), 4)
        pygame.draw.line(self.image, light_color, (15, 0), (15, 400), 3)
        # Ободок трубы
        pygame.draw.rect(self.image, dark_color, (0, 0, 100, 30), 4)
        pygame.draw.rect(self.image, pipe_color, (4, 4, 92, 22))

        if position == "top":
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect = self.image.get_rect(bottomleft=(x, y - pipe_gap // 2))
        elif position == "bottom":
            self.rect = self.image.get_rect(topleft=(x, y + pipe_gap // 2))

    def update(self):
        self.rect.x -= scroll_speed
        if self.rect.right < 0:
            self.kill()


class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1, 13):
            img = pygame.image.load(resource_path(
                os.path.join("bird", "%s.png" % num)))
            self.images.append(img)
        self.index = 0
        self.counter = 0
        self.image = self.images[self.index]
        self.image = pygame.transform.scale(self.image, (50, 50))
        self.image = pygame.transform.flip(self.image, True, False)
        self.rect = self.image.get_rect(center=(x, y))
        self.velocity = 0
        self.clicked = False

    def update(self):
        global last_pipe
        if flying == True:
            self.velocity += 1
            if self.rect.bottom < 568:
                self.rect.y += self.velocity
            if self.velocity > 8:
                self.velocity = 8
        if game_over == False and flying == True:
            time_now = pygame.time.get_ticks()
            if time_now - last_pipe > pipe_frequence:
                pipe_height = random.randint(-100, 100)
                bottom_pipe = Pipe(WIDTH, HEIGHT // 2 + pipe_height, "bottom")
                top_pipe = Pipe(WIDTH, HEIGHT // 2 + pipe_height, "top")
                pipe_group.add(bottom_pipe)
                pipe_group.add(top_pipe)
                last_pipe = time_now
            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                self.clicked = True
                self.velocity = -10
            if pygame.mouse.get_pressed()[0] == 0:
                self.clicked = False
            self.counter += 1
            flap_cooldown = 5
            if self.counter > flap_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(self.images):
                    self.index = 0
            self.image = self.images[self.index]
            self.image = pygame.transform.rotate(
                self.images[self.index], self.velocity * 3)
            self.image = pygame.transform.scale(self.image, (50, 50))
            self.image = pygame.transform.flip(self.image, True, False)


ground_scroll = 0
scroll_speed = 3
score = 0
pass_pipe = False

bird = Bird(100, HEIGHT // 2)
bird_group = pygame.sprite.Group()
bird_group.add(bird)
pipe_group = pygame.sprite.Group()

# Кнопка рестарта теперь рисуется программно
restart_button = TextButton(WIDTH // 2, HEIGHT // 2 + 50, "RESTART", 200, 60)

start_button_img = pygame.image.load(resource_path("start.png"))
start_button_img = pygame.transform.scale(start_button_img, (200, 100))
start_button = Button(WIDTH // 2, HEIGHT // 2, start_button_img)

running = True


def change_level():
    global current_level, bg
    current_level += 1
    bg = pygame.image.load(levels[current_level])
    bg = pygame.transform.scale(bg, (1200, HEIGHT))


def show_text(label, x, y):
    f1 = pygame.font.Font(None, 36)
    text = f1.render(label, True, (180, 0, 0))
    screen.blit(text, (x, y))


while running:
    if playing == False:
        screen.blit(start_menu, (0, 0))
        if start_button.draw() == True:
            playing = True
            flying = False
            game_over = False
            reset_game()
    else:
        screen.blit(bg, (0, 0))
        pipe_group.draw(screen)
        screen.blit(ground, (ground_scroll, 500))
        bird_group.draw(screen)
        bird_group.update()

        if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or bird.rect.top < 0:
            game_over = True
        if len(pipe_group) > 0:
            if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.left:
                if bird_group.sprites()[0].rect.right < pipe_group.sprites()[0].rect.right:
                    if pass_pipe == False:
                        pass_pipe = True
            if pass_pipe == True:
                if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.right:
                    score += 1
                    pass_pipe = False
        show_text("Очки: %s" % score, 500, 10)

        if bird.rect.bottom > 568:
            game_over = True
            flying = False
        if game_over == False:
            ground_scroll -= scroll_speed
            if abs(ground_scroll) > 46:
                ground_scroll = 0
            pipe_group.update()

        if game_over == True:
            try:
                with open("highscore.txt", "r") as highscore_file:
                    highscore = int(highscore_file.read())
            except FileNotFoundError:
                highscore = 0

            show_text("Лучший результат: %s очков" % highscore, 100, 100)

            if score > highscore:
                with open("highscore.txt", "w") as highscore_file:
                    highscore_file.write(str(score))

            if restart_button.draw() == True:
                game_over = False
                reset_game()

        if score == 2 and current_level == 1:
            change_level()
        elif score == 5 and current_level == 2:
            change_level()

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and flying == False and game_over == False:
            flying = True
    clock.tick(FPS)

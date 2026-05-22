import pygame as pg
import sys
import mew
import pipe
import time

pg.init()
pg.mixer.init()


class Game:

    def __init__(self):

        self.width = 600
        self.height = 768
        self.scale_factor = 1.5

        self.win = pg.display.set_mode((self.width, self.height))
        pg.display.set_caption("Flappy Mew")

        self.clock = pg.time.Clock()

        # ================= STATES =================
        self.state = "menu"   # menu / play / gameover / win

        # ================= GAME CONTROL =================
        self.last_flap_time = 0
        self.pause_delay = 1.2

        # ================= GAME DATA =================
        self.move_speed = 200
        self.pipe_timer = 0
        self.pipes = []
        self.score = 0
        self.win_score = 20

        self.collision_done = False

        # font
        self.font = pg.font.SysFont("arialblack", 50, bold=True)
        self.small_font = pg.font.SysFont("arialblack", 20, bold=True)

        # music
        self.start_music = "assets/start.mp3"
        self.hit_music = "assets/hit.mp3"

        # player
        self.mew = mew.Mew(self.scale_factor)
        self.mew.rect.center = (-200, -200)

        # button
        self.restart_button = pg.Rect(
            self.width // 2 - 100,
            self.height // 2 + 40,
            200,
            60
        )

        self.setupbgandground()
        self.gameLoop()

    
    def setupbgandground(self):

        self.bg_img = pg.image.load("assets/bg.png").convert()
        self.bg_img = pg.transform.scale(self.bg_img, (self.width, self.height))

        ground = pg.image.load("assets/ground.png").convert_alpha()

        self.ground_height = 120
        ground = pg.transform.scale(ground, (self.width, self.ground_height))

        self.ground_img = ground
        self.ground_x = 0
        self.ground_y = self.height - self.ground_height
        self.ground_width = self.ground_img.get_width()

    
    def resetGame(self):

        self.state = "play"

        self.score = 0
        self.pipes.clear()
        self.pipe_timer = 0

        self.collision_done = False

        self.mew.rect.center = (self.width // 3, self.height // 2)
        self.mew.y_velocity = 0
        self.mew.gravity_on = True

        self.last_flap_time = time.time()

        pg.mixer.music.stop()

        try:
            pg.mixer.music.load(self.start_music)
            pg.mixer.music.play(-1)
        except:
            print("start music missing")

    
    def gameLoop(self):

        while True:

            dt = self.clock.tick(60) / 1000

            for event in pg.event.get():

                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()

                if event.type == pg.KEYDOWN:

                    # START GAME
                    if event.key == pg.K_RETURN:
                        if self.state == "menu":
                            self.resetGame()

                    # JUMP
                    if event.key == pg.K_SPACE:
                        if self.state == "play":
                            self.mew.y_velocity = self.mew.flap_power
                            self.last_flap_time = time.time()

                # RESTART BUTTON
                if event.type == pg.MOUSEBUTTONDOWN:
                    if self.state in ["gameover", "win"]:
                        if self.restart_button.collidepoint(pg.mouse.get_pos()):
                            self.state = "menu"

            if self.state == "play":
                self.update(dt)

            self.draw()

    
    def update(self, dt):

        # AUTO PAUSE IF NO SPACE
        if time.time() - self.last_flap_time > self.pause_delay:
            return

        # GROUND
        self.ground_x -= self.move_speed * dt
        if self.ground_x <= -self.ground_width:
            self.ground_x = 0

        # PIPES
        self.pipe_timer += 1
        if self.pipe_timer > 70:
            self.pipes.append(pipe.Pipe(self.scale_factor, self.move_speed))
            self.pipe_timer = 0

        for p in self.pipes:
            p.update(dt)

        self.pipes = [p for p in self.pipes if p.pipe_top_rect.right > 0]

        # PLAYER
        self.mew.update(dt)

        # COLLISION
        if self.state == "play":

            for p in self.pipes:

                if self.mew.rect.colliderect(p.pipe_top_rect) or \
                   self.mew.rect.colliderect(p.pipe_bottom_rect):

                    self.state = "gameover"

                    if not self.collision_done:
                        self.collision_done = True

                        pg.mixer.music.stop()

                        try:
                            hit = pg.mixer.Sound(self.hit_music)
                            hit.play()
                        except:
                            pass

        # SCORE
        self.check_score()

        # WIN
        if self.score >= self.win_score:
            self.state = "win"
            pg.mixer.music.stop()

        # GROUND COLLISION
        if self.mew.rect.bottom >= self.ground_y:
            self.mew.rect.bottom = self.ground_y
            self.mew.y_velocity = 0
            self.mew.gravity_on = False


    def check_score(self):

        for p in self.pipes:

            if not hasattr(p, "passed"):
                p.passed = False

            if p.pipe_top_rect.right < self.mew.rect.left and not p.passed:
                p.passed = True
                self.score += 1

    
    def draw(self):

        self.win.blit(self.bg_img, (0, 0))

        # MENU SCREEN
        if self.state == "menu":

            overlay = pg.Surface((self.width, self.height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.win.blit(overlay, (0, 0))

            title = self.font.render("FLYING GAME", True, (0, 255, 0))
            self.win.blit(title, (140, 250))

            text = self.small_font.render("PRESS ENTER", True, (255, 255, 255))
            self.win.blit(text, (200, 350))

        # GAME PLAY
        elif self.state in ["play", "gameover", "win"]:

            for p in self.pipes:
                p.drawPipe(self.win)

            self.win.blit(self.ground_img, (self.ground_x, self.ground_y))
            self.win.blit(self.ground_img, (self.ground_x + self.ground_width, self.ground_y))

            self.win.blit(self.mew.image, self.mew.rect)

            score_text = self.font.render(f"SCORE: {self.score}", True, (255, 255, 255))
            self.win.blit(score_text, (20, 20))

        # GAME OVER
        if self.state == "gameover":

            over = self.font.render("GAME OVER", True, (255, 80, 80))
            self.win.blit(over, (180, 220))

            score_small = self.small_font.render(
                f"TOTAL SCORE: {self.score}",
                True,
                (255, 255, 255)
            )
            self.win.blit(score_small, (200, 290))

        # WIN
        if self.state == "win":

            win = self.font.render("YOU WIN!", True, (0, 255, 0))
            self.win.blit(win, (200, 220))

            score_small = self.small_font.render(
                f"FINAL SCORE: {self.score}",
                True,
                (255, 255, 255)
            )
            self.win.blit(score_small, (200, 290))

        # RESTART BUTTON
        if self.state in ["gameover", "win"]:

            pg.draw.rect(self.win, (255, 220, 0), self.restart_button, border_radius=20)

            r = self.small_font.render("RESTART", True, (0, 0, 0))
            self.win.blit(r, (self.restart_button.x + 25, self.restart_button.y + 10))

        pg.display.update()


Game()
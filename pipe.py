import pygame as pg
import random

class Pipe:
    def __init__(self, scale_factor, move_speed):
        self.move_speed = move_speed
        
        
        self.pipe_top_img = pg.transform.scale_by(pg.image.load("assets/pipe-redup.png").convert_alpha(), scale_factor)
        self.pipe_bottom_img = pg.transform.scale_by(pg.image.load("assets/pipe-red.png").convert_alpha(), scale_factor)
        
        self.pipe_top_rect = self.pipe_top_img.get_rect()
        self.pipe_bottom_rect = self.pipe_bottom_img.get_rect()
        
        
        self.pipe_gap = 300
        random_center = random.randint(200, 500)
        
        
        self.pipe_top_rect.x = 650
        self.pipe_top_rect.bottom = random_center - int(self.pipe_gap / 2)
        
        self.pipe_bottom_rect.x = 650
        self.pipe_bottom_rect.top = random_center + int(self.pipe_gap / 2)

    def update(self, dt):
        # Move them to the left over time smoothly
        self.pipe_top_rect.x -= int(self.move_speed * dt)
        self.pipe_bottom_rect.x -= int(self.move_speed * dt)

    def drawPipe(self, win):
        win.blit(self.pipe_top_img, self.pipe_top_rect)
        win.blit(self.pipe_bottom_img, self.pipe_bottom_rect)
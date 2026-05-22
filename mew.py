import pygame as pg

class Mew:

    def __init__(self, scale_factor):

        # LOAD BOTH IMAGES
        self.image_up = pg.transform.scale_by(
            pg.image.load("assets/mew.png").convert_alpha(),
            scale_factor
        )

        self.image_down = pg.transform.scale_by(
            pg.image.load("assets/mewdown.png").convert_alpha(),
            scale_factor
        )

        # START IMAGE
        self.image = self.image_up

        self.rect = self.image.get_rect()

        self.rect.x = 100
        self.rect.y = 350

        # PHYSICS
        self.y_velocity = 0
        self.gravity = 950
        self.flap_power = -360

        self.gravity_on = True

    def flap(self):
        self.y_velocity = self.flap_power

    def update(self, dt):

        if self.gravity_on:
            self.y_velocity += self.gravity * dt

        self.rect.y += int(self.y_velocity * dt)

        # LIMIT TOP
        if self.rect.y < 0:
            self.rect.y = 0
            self.y_velocity = 0

        

        if self.y_velocity < 0:
            self.image = self.image_up
        else:
            self.image = self.image_down
# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: barrage.py
# Bytecode version: 3.12.0rc2 (3531)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import pygame
import math
import random
import img
import var
import effect
import barrage_bonus
basic_pos_data = [(421, 140), (449, 145), (477, 155), (502, 170), (524, 189), (542, 212), (556, 238), (565, 266), (568, 294), (568, 322), (565, 350), (556, 378), (543, 404), (525, 428), (504, 448), (480, 463), (452, 474), (424, 480), (396, 481), (368, 480), (340, 474), (312, 463), (288, 447), (267, 427), (250, 403), (237, 376), (229, 348), (226, 320), (226, 292), (229, 264), (238, 236), (252, 210)]

class Barrage(pygame.sprite.Sprite):
    def __init__(self, barrage_id, pos, vx, vy):
        pygame.sprite.Sprite.__init__(self, self.containers)
        self.barrage_id = barrage_id
        self.images = (img.load('barrage_0'), img.load('barrage_1'), img.load('barrage_2'), img.load('barrage_3'))
        self.image = self.images[random.randint(0, 3)]
        self.rect = self.image.get_rect()
        self.rect.center = pos
        self.vx = vx
        self.vy = vy
        self.speed_x = 0
        self.speed_y = 0
        self.move_tick = 0
        self.move_state = 0
        self.wait_tick = 0

    def update(self):
        if var.game_all_sprite_kill or var.game_enemy_barrage_kill or (not var.game_play_player_miss):
            self.move_tick += 1
            self.rect.move_ip(self.speed_x, self.speed_y)
            if self.barrage_id == 0 or self.barrage_id == 1:
                if self.move_state == 0:
                    self.speed_x += self.vx / 10
                    self.speed_y += self.vy / 10
                    if self.move_tick >= 60:
                        self.move_state = 1
                else:  # inserted
                    if self.move_state == 1:
                        if self.barrage_id == 0:
                            self.speed_x -= self.vx / 6
                            self.speed_y -= self.vy / 6
                        if self.barrage_id == 1:
                            SLOW_DOWN_SPEED = 0.3
                            if self.speed_x > 0:
                                self.speed_x -= SLOW_DOWN_SPEED
                                if self.speed_x < 0:
                                    self.speed_x = 0
                            if self.speed_x < 0:
                                self.speed_x += SLOW_DOWN_SPEED
                                if self.speed_x > 0:
                                    self.speed_x = 0
                            if self.speed_y > 0:
                                self.speed_y -= SLOW_DOWN_SPEED
                                if self.speed_y < 0:
                                    self.speed_y = 0
                            if self.speed_y < 0:
                                self.speed_y += SLOW_DOWN_SPEED
                                if self.speed_y > 0:
                                    self.speed_y = 0
                            if self.speed_x == 0 and self.speed_y == 0:
                                self.move_state = 2
                    else:  # inserted
                        if self.move_state == 2 and self.barrage_id == 1:
                            start = self.rect.center
                            target = (var.game_player_posx, var.game_player_posy)
                            direction = math.atan2(target[1] - start[1], target[0] - start[0])
                            self.speed_x = math.cos(direction) * 6
                            self.speed_y = math.sin(direction) * 6
                            self.move_state = 3
            else:  # inserted
                if self.barrage_id == 2:
                    self.speed_x, self.speed_y = (self.vx, self.vy)
            if self.rect.left >= 800 or self.rect.right <= 0 or self.rect.top >= 600 or (self.rect.bottom <= 0):
                self.kill()
        else:  # inserted
            if var.game_enemy_barrage_kill:
                effect.Explosion(10, self.rect.center)
                barrage_bonus.Barrage_bonus(self.rect.center)
            self.kill()

class Barrage_tester(pygame.sprite.Sprite):
    def __init__(self, pos):
        pygame.sprite.Sprite.__init__(self, self.containers)
        self.image = img.load('barrage_0')
        self.rect = self.image.get_rect()
        self.rect.center = pos
        self.tick = 0
        self.speed = 8
        self.arc = 24
        self.stop_tick = 150
        self.vx = 0
        self.vy = 0

    def update(self):
        self.tick += 1
        if self.tick % 4 == 0:
            basic_pos_data.append(self.rect.center)
        if self.tick == self.stop_tick:
            basic_pos_data.append(self.rect.center)
            print(basic_pos_data)
            self.kill()
        self.vx = self.speed * math.cos(self.tick / self.arc)
        self.vy = self.speed * math.sin(self.tick / self.arc)
        self.rect.move_ip(self.vx, self.vy)
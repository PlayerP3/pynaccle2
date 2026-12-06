import pygame,os,re,math,random,string,sys
import numpy as np
import json
import moderngl
from pygame.math import Vector2
from pyglm import glm
from .globs import delta
# from .timer import Timer
from .screen import gameScreen
from .pens import *
from .animatedsprite import AnimatedSprite,GameSprites

class SDF(AnimatedSprite):
    
    def __init__(self):
        
        
        super().__init__()
        
    

    # reinit the sprite and rect 
    def init_sprite(self):

        # set sprite and texture
        self.texture = self.write_empty_texture(self.sizeVector)
        # self.write_noise_texture()
        # self.texture = self.noiseTexture 

    def update_sprite(self,SpriteCache:dict=GameSprites):
        
        # resize or rotate the sprite
        self.init_sprite()

        # # play animation
        self.animationPlayer.run_timer()
        
                
    @property
    def sizeVector(self):
        self._sizeVector = glm.vec2(self.spriteWidth,self.spriteHeight)
        return self._sizeVector
 
        


    def set_default_uniforms(self):
        
        self.update_matrices()
  
        gameScreen.shaderPrograms[self.shader]['viewportSize'] = glm.vec2(gameScreen.windows[self.surface_to_draw_on].win_width,gameScreen.windows[self.surface_to_draw_on].win_height)
        gameScreen.shaderPrograms[self.shader]['modelMatrix'].write(self.modelMatrix)
        gameScreen.shaderPrograms[self.shader]['viewMatrix'].write(self.viewMatrix)
        gameScreen.shaderPrograms[self.shader]['orthographicMatrix'].write(self.orthographicMatrix)
    


    # add shader dependent uniforms
    def set_shader_dependent_uniforms(self):

        if self.shader == 'dissolve':

            self.dissolveTimer.start_timer()
            self.dissolveTimer.run_timer()

            # add uniforms
            gameScreen.shaderPrograms[self.shader]['dissolveValue'] = self.dissolveTimer.elapsed_time
            self.noiseTexture.use(1)
            gameScreen.shaderPrograms[self.shader]['dissolveTexture'] = 1

        elif self.shader == 'liquidfill':

            self.dissolveTimer.start_timer()
            self.dissolveTimer.run_timer()

            # add uniforms
            gameScreen.shaderPrograms[self.shader]['fV'] = 0.3
            gameScreen.shaderPrograms[self.shader]['TIME'] = self.dissolveTimer.elapsed_time


class LineSegment(SDF):
    
    def __init__(self):
        
        self.lineStartWorldPos = (0,0)
        self.lineEndWorldPos = (0,0)
                
        super().__init__()
            
    def set_default_uniforms(self):
            
        self.update_matrices()

        gameScreen.shaderPrograms[self.shader]['lineStartWorldPos'] = self.lineStartWorldPos
        gameScreen.shaderPrograms[self.shader]['lineEndWorldPos'] = self.lineEndWorldPos
        gameScreen.shaderPrograms[self.shader]['viewportSize'] = glm.vec2(gameScreen.windows[self.surface_to_draw_on].win_width,gameScreen.windows[self.surface_to_draw_on].win_height)
        gameScreen.shaderPrograms[self.shader]['modelMatrix'].write(self.modelMatrix)
        gameScreen.shaderPrograms[self.shader]['viewMatrix'].write(self.viewMatrix)
        gameScreen.shaderPrograms[self.shader]['orthographicMatrix'].write(self.orthographicMatrix)
            
        super().set_default_uniforms()
    
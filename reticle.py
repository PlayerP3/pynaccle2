import pygame,os,re,sys
from pygame.math import Vector2
from .raycast import Raycast
from .animatedsprite import AnimatedSprite
from .globs import delta
from .screen import gameScreen
from .configs import configData
from .moveableobject import Moveable_Object
from pyglm import glm
from .utils import *
from .hitbox import *
import random
import math
import json
import string
import copy
import numpy as np

class Reticle(Moveable_Object):
    
    def __init__(self):
        
        self.parentNode = None
        
        super().__init__()
        
    def init(self):
        
        set_attributes(game_object=self,attributes=configData.loadedConfigs['reticles'][self.parentNode.reticleChoice])
        super().init()
        store_original_vars(game_object=self)
        
        pygame.mouse.set_visible(False)
        
        self.spawn(pygame.mouse.get_pos(),vertice='center')
        
    def ndc_to_gameworld_pos(self):
                    
        pass
    
    @property
    def ndcMousePos(self):
        return pygame.mouse.get_pos()
    
    @property
    def gameworldMousePos(self):
        
        # given screen width, and screen height express mouse pos on a scale of -1 to 1
        ndcX = (self.ndcMousePos[0]/gameScreen.fullscreen_width - 0.5) * 2 
        ndcY = (self.ndcMousePos[1]/gameScreen.fullscreen_height - 0.5) * -2 
        
        # add offset, dont need it now, but when we add camera offset back it will be adjusting this view matrix
        viewMatrix = glm.mat4(1.0)
        viewMatrix = glm.translate(viewMatrix,glm.vec3(gameScreen.windows[self.surface_to_draw_on].bg_offset_x,-gameScreen.windows[self.surface_to_draw_on].bg_offset_y,0))
        
        ### ORTHOGRAPHIC MATRIX ###
        orthographicMatrix = glm.ortho((-gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(-gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,0,100)
        # orthographicMatrix = glm.ortho((-gameScreen.fullscreen_width/2)/gameScreen.zoom,(gameScreen.fullscreen_width/2)/gameScreen.zoom,(-gameScreen.fullscreen_height/2)/gameScreen.zoom,(gameScreen.fullscreen_height/2)/gameScreen.zoom,0,100)
        # orthographicMatrix = glm.ortho(((-gameScreen.fullscreen_width)/2)/gameScreen.zoom,(gameScreen.fullscreen_width/2)/gameScreen.zoom,(-gameScreen.fullscreen_height/2)/gameScreen.zoom,(gameScreen.fullscreen_height/2)/gameScreen.zoom,0,100)

        # get combined inverse matric
        inverseMatrix = glm.inverse(orthographicMatrix*viewMatrix)
        
        # get mouse x and y by taking inverse
        newMousePos = inverseMatrix * glm.vec4(ndcX,ndcY,0,1)
        
        return (newMousePos.x,-newMousePos.y)
    
    def update(self):
        self.move_to(self.gameworldMousePos,vertice='center')
        self.submit_to_render()
        


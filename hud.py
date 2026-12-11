import pygame,random,os,string,numpy,math,sys
from .animatedsprite import AnimatedSprite,GameSprites
from .screen import gameScreen
from .configs import configData
from .sdf import SDF
from .timer import Timer
from pyglm import glm

class HUD_element(AnimatedSprite):

    def __init__(self,win_pos:tuple=(0,0),winPosWidthRatio:float=0,winPosHeightRatio:float=0,winPosWidthOffsetRatio:float=0,winPosHeightOffsetRatio:float=0):

        # AnimatedSprite.__init__(self)
        super().__init__()

        # you can give a set of sprite objects to the hud element, and give a zlayer as well, and then it handles how it is drawn by the hud
        # the position is always 
        self.display = True

        # linked var or object that helps control what is displayed and how
        self.linked_obj = None
        self.linked_var = None

        self.win_pos = win_pos
        self.winPosWidthRatio = winPosWidthRatio
        self.winPosHeightRatio = winPosHeightRatio

        self.winPosWidthOffsetRatio = winPosWidthOffsetRatio
        self.winPosHeightOffsetRatio = winPosHeightOffsetRatio

        

        

        # list of functions we will execute
        self.extraProcessing = []

    # reinit
    def init(self,attributes:dict={}):

        for att,val in attributes.items():

            setattr(self,att,val)
        
        # init sprite variables
        self.init_sprite(SpriteCache=GameSprites)

        self.hurtbox.width = self.hurtbox_width
        self.hurtbox.height = self.hurtbox_height

        # calculate win pos based on xpercentage and ypercentage on screen, subtract 
        # # so now width ratio and hgeight ratio ranges from -1 to 1 because it assumes (0,0) as the starting point
        # x = ((- gameScreen.windows[self.surface_to_draw_on].win_width//2) + (gameScreen.windows[self.surface_to_draw_on].win_width * self.winPosWidthRatio))/gameScreen.windows[self.surface_to_draw_on].zoom
        # y = ((- gameScreen.windows[self.surface_to_draw_on].win_height//2) + (gameScreen.windows[self.surface_to_draw_on].win_height * self.winPosHeightRatio))/gameScreen.windows[self.surface_to_draw_on].zoom
        
        #
        x = (gameScreen.windows[self.surface_to_draw_on].win_width/2) * self.winPosWidthRatio
        y = (gameScreen.windows[self.surface_to_draw_on].win_height/2) * self.winPosHeightRatio

        self.win_pos = (x,y)

        self.move_to((x,y))

        self.original_vars = {k:v for k,v in self.__dict__.items()}
        
    # move/teleport function
    def move_to(self,pos:tuple,vertice:str="center"):

        if vertice == "center":
            self.hurtbox.center = (pos[0]+self.spawnOffsetX,pos[1]-self.spawnOffsetY)
        
        elif vertice == "topleft":
            
            posAdjustemntX = 0
            posAdjustemntY = 0
            
            # if hurtbox size is bigger (or smaller) than the tile size of the game then we want to adjust the position so the sprite and everything still sits in the center
            
            # x adjust
            if self.hurtbox.size[0] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntX = self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            elif self.hurtbox.size[0] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntX = (self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
                
            # y adjust
            if self.hurtbox.size[1] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntY = self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            if self.hurtbox.size[1] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntY = (self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
            
            self.hurtbox.topleft = (pos[0]+self.spawnOffsetX-posAdjustemntX,pos[1]+self.spawnOffsetY-posAdjustemntY)

    # function to update some preoprty about the hud
    def update(self):

        if self.extraProcessing:

            for f in self.extraProcessing:

                f(self)

        # draw
        self.submit_to_render()
        
    def update_matrices(self):
            
        ### SIZE VECTOR ###
        # define size vector
        
        
        ### MODEL MATRIX ###
        
        # reset model matrix
        self.modelMatrix = glm.mat4(1.0)
        
        # order is scale -> rotate -> translate
    #     model = glm::translate(model, glm::vec3(0.5f * size.x, 0.5f * size.y, 0.0f)); 
    # model = glm::rotate(model, glm::radians(rotate), glm::vec3(0.0f, 0.0f, 1.0f)); 
    # model = glm::translate(model, glm::vec3(-0.5f * size.x, -0.5f * size.y, 0.0f));
        # scale
        # translate, y is negative because of pygame, we stop nmegating hurtbox here because the projection amtrix handles the convbersion from pygame to regular rendering
        self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(self.hurtbox.centerx + self.sprite_offsetx,-self.hurtbox.centery - self.sprite_offsety,0))
        
        # top left origin adjustments
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(0.5*self.sizeVector.x,0.5*self.sizeVector.y,0))
        
        # rotate, vec3 is axis we want to rotate on
        self.modelMatrix = glm.rotate(self.modelMatrix,glm.radians(float(-self.currentAngle)),glm.vec3(0,0,1))
        
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(-0.5*self.sizeVector.x,-0.5*self.sizeVector.y,0))
        
        # scale x and y by zoom
        self.modelMatrix = glm.scale(self.modelMatrix,glm.vec3(self.zoom*self.sizeVector.x*0.5,self.zoom*self.sizeVector.y*0.5,0))
        
        ### VIEW MATRIX ###
        
        # reset matrix
        self.viewMatrix = glm.mat4(1.0)
        
        
        ### ORTHOGRAPHIC MATRIX ###
        self.orthographicMatrix = glm.ortho((-gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(-gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,0,100)
    
    
    
    def set_default_uniforms(self):
        
        self.update_matrices()

        gameScreen.shaderPrograms[self.shader]['memSlot'] = 0
        gameScreen.shaderPrograms[self.shader]['currentFrameNumber'] = self.animationPlayer.currentFrameNumber
        gameScreen.shaderPrograms[self.shader]['totalFrameNumber'] = self.animationPlayer.totalFrames
        gameScreen.shaderPrograms[self.shader]['alpha'] = self.alpha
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
    

class HUD_Element_SDF(SDF):

    def __init__(self,win_pos:tuple=(0,0),winPosWidthRatio:float=0,winPosHeightRatio:float=0,winPosWidthOffsetRatio:float=0,winPosHeightOffsetRatio:float=0):

        # AnimatedSprite.__init__(self)
        super().__init__()

        # you can give a set of sprite objects to the hud element, and give a zlayer as well, and then it handles how it is drawn by the hud
        # the position is always 
        self.display = True

        # linked var or object that helps control what is displayed and how
        self.linked_obj = None
        self.linked_var = None

        self.win_pos = win_pos
        self.winPosWidthRatio = winPosWidthRatio
        self.winPosHeightRatio = winPosHeightRatio

        self.winPosWidthOffsetRatio = winPosWidthOffsetRatio
        self.winPosHeightOffsetRatio = winPosHeightOffsetRatio

        

        

        # list of functions we will execute
        self.extraProcessing = []

    # reinit
    def init(self,attributes:dict={}):

        for att,val in attributes.items():

            setattr(self,att,val)
        
        # init sprite variables
        self.init_sprite()

        self.hurtbox.width = self.hurtbox_width
        self.hurtbox.height = self.hurtbox_height

        # calculate win pos based on xpercentage and ypercentage on screen, subtract 
        # # so now width ratio and hgeight ratio ranges from -1 to 1 because it assumes (0,0) as the starting point
        # x = ((- gameScreen.windows[self.surface_to_draw_on].win_width//2) + (gameScreen.windows[self.surface_to_draw_on].win_width * self.winPosWidthRatio))/gameScreen.windows[self.surface_to_draw_on].zoom
        # y = ((- gameScreen.windows[self.surface_to_draw_on].win_height//2) + (gameScreen.windows[self.surface_to_draw_on].win_height * self.winPosHeightRatio))/gameScreen.windows[self.surface_to_draw_on].zoom
        
        #
        x = (gameScreen.windows[self.surface_to_draw_on].win_width/2) * self.winPosWidthRatio
        y = (gameScreen.windows[self.surface_to_draw_on].win_height/2) * self.winPosHeightRatio

        self.win_pos = (x,y)

        self.move_to((x,y))
        
        self.xTimer = Timer(timer_limit=2,timer_replay=True,timer_speed=1)

  

        self.original_vars = {k:v for k,v in self.__dict__.items()}
        
        
        
    # move/teleport function
    def move_to(self,pos:tuple,vertice:str="center"):

        if vertice == "center":
            self.hurtbox.center = (pos[0]+self.spawnOffsetX,pos[1]-self.spawnOffsetY)
        
        elif vertice == "topleft":
            
            posAdjustemntX = 0
            posAdjustemntY = 0
            
            # if hurtbox size is bigger (or smaller) than the tile size of the game then we want to adjust the position so the sprite and everything still sits in the center
            
            # x adjust
            if self.hurtbox.size[0] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntX = self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            elif self.hurtbox.size[0] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntX = (self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
                
            # y adjust
            if self.hurtbox.size[1] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntY = self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            if self.hurtbox.size[1] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntY = (self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
            
            self.hurtbox.topleft = (pos[0]+self.spawnOffsetX-posAdjustemntX,pos[1]+self.spawnOffsetY-posAdjustemntY)

    # function to update some preoprty about the hud
    def update(self):

        if self.extraProcessing:

            for f in self.extraProcessing:

                f(self)

        # draw
        self.submit_to_render()
        
    def update_matrices(self):
            
        ### SIZE VECTOR ###
        # define size vector
        
        
        ### MODEL MATRIX ###
        
        # reset model matrix
        self.modelMatrix = glm.mat4(1.0)
        
        # order is scale -> rotate -> translate
    #     model = glm::translate(model, glm::vec3(0.5f * size.x, 0.5f * size.y, 0.0f)); 
    # model = glm::rotate(model, glm::radians(rotate), glm::vec3(0.0f, 0.0f, 1.0f)); 
    # model = glm::translate(model, glm::vec3(-0.5f * size.x, -0.5f * size.y, 0.0f));
        # scale
        # translate, y is negative because of pygame, we stop nmegating hurtbox here because the projection amtrix handles the convbersion from pygame to regular rendering
        self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(self.hurtbox.centerx + self.sprite_offsetx,-self.hurtbox.centery - self.sprite_offsety,0))
        
        # top left origin adjustments
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(0.5*self.sizeVector.x,0.5*self.sizeVector.y,0))
        
        # rotate, vec3 is axis we want to rotate on
        self.modelMatrix = glm.rotate(self.modelMatrix,glm.radians(float(-self.currentAngle)),glm.vec3(0,0,1))
        
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(-0.5*self.sizeVector.x,-0.5*self.sizeVector.y,0))
        
        # scale x and y by zoom
        self.modelMatrix = glm.scale(self.modelMatrix,glm.vec3(self.zoom*self.sizeVector.x*0.5,self.zoom*self.sizeVector.y*0.5,0))
        
        ### VIEW MATRIX ###
        
        # reset matrix
        self.viewMatrix = glm.mat4(1.0)
                        
        ### ORTHOGRAPHIC MATRIX ###
        self.orthographicMatrix = glm.ortho((-gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(-gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,0,100)
    
    
        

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

        
    def set_default_uniforms(self):
            
        self.update_matrices()
        
        # run timer
        self.xTimer.start_timer()
        self.xTimer.run_timer()

        gameScreen.shaderPrograms[self.shader]['timeX'] = self.xTimer.elapsed_time
        # gameScreen.shaderPrograms[self.shader]['waveSpeed'] = self.xTimer.timer_speed
        gameScreen.shaderPrograms[self.shader]['modelMatrix'].write(self.modelMatrix)
        gameScreen.shaderPrograms[self.shader]['viewMatrix'].write(self.viewMatrix)
        gameScreen.shaderPrograms[self.shader]['orthographicMatrix'].write(self.orthographicMatrix)
        
class HUD():

    def __init__(self):

        self.hud_elements = {}
        self.active_elements = []


    def add_element(self,group:str,hud_element:HUD_element):

        if not group in self.hud_elements:

            self.hud_elements[group] = [hud_element]

        elif group in self.hud_elements:

            self.hud_elements[group].append(hud_element)
        

    def display_hud(self):

        # get active elemnets
        self.active_elements = []

        for group in self.hud_elements:

            for hud_element in self.hud_elements[group]:

                if hud_element.display:

                    hud_element.update()
                    # self.parent_node.submit_to_render()
                    # hud_element.draw_surface(position=hud_element.hurtbox.center)

                    # draw rect for debugging 
                    # hud_element.draw_rect()

                    self.active_elements.append(hud_element)

    # give list of hud element groups and they will be turned off
    def deactivate_hud_elements(self,groupNames:list):

        for group in groupNames:

            for hudElement in self.hud_elements[group]:

                hudElement.display = False


    # give list of hud element groups and they will be turned off
    def activate_hud_elements(self,groupNames:list):

        for group in groupNames:

            for hudElement in self.hud_elements[group]:

                hudElement.display = True

class HeartBeatMonitor(SDF):

    def __init__(self,win_pos:tuple=(0,0),winPosWidthRatio:float=0,winPosHeightRatio:float=0,winPosWidthOffsetRatio:float=0,winPosHeightOffsetRatio:float=0):

        # AnimatedSprite.__init__(self)
        super().__init__()

        # you can give a set of sprite objects to the hud element, and give a zlayer as well, and then it handles how it is drawn by the hud
        # the position is always 
        self.display = True

        # linked var or object that helps control what is displayed and how
        self.linked_obj = None
        self.linked_var = None

        self.win_pos = win_pos
        self.winPosWidthRatio = winPosWidthRatio
        self.winPosHeightRatio = winPosHeightRatio

        self.winPosWidthOffsetRatio = winPosWidthOffsetRatio
        self.winPosHeightOffsetRatio = winPosHeightOffsetRatio
        

        # list of functions we will execute
        self.extraProcessing = []

    # reinit
    def init(self,attributes:dict={}):

        for att,val in attributes.items():

            setattr(self,att,val)
        
        # init sprite variables
        self.init_sprite()

        self.hurtbox.width = self.hurtbox_width
        self.hurtbox.height = self.hurtbox_height
        #
        x = (gameScreen.windows[self.surface_to_draw_on].win_width/2) * self.winPosWidthRatio
        y = (gameScreen.windows[self.surface_to_draw_on].win_height/2) * self.winPosHeightRatio

        self.win_pos = (x,y)

        self.move_to((x,y))
        
        self.xTimer = Timer(timer_limit=2,timer_replay=True,timer_speed=1)

  

        self.original_vars = {k:v for k,v in self.__dict__.items()}
        
        
        
    # move/teleport function
    def move_to(self,pos:tuple,vertice:str="center"):

        if vertice == "center":
            self.hurtbox.center = (pos[0]+self.spawnOffsetX,pos[1]-self.spawnOffsetY)
        
        elif vertice == "topleft":
            
            posAdjustemntX = 0
            posAdjustemntY = 0
            
            # if hurtbox size is bigger (or smaller) than the tile size of the game then we want to adjust the position so the sprite and everything still sits in the center
            
            # x adjust
            if self.hurtbox.size[0] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntX = self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            elif self.hurtbox.size[0] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntX = (self.hurtbox.size[0]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
                
            # y adjust
            if self.hurtbox.size[1] > configData.loadedConfigs['params']['tileSize']:
                
                posAdjustemntY = self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2
                
            if self.hurtbox.size[1] < configData.loadedConfigs['params']['tileSize']:
                            
                posAdjustemntY = (self.hurtbox.size[1]/2 - configData.loadedConfigs['params']['tileSize']/2) * -1
            
            self.hurtbox.topleft = (pos[0]+self.spawnOffsetX-posAdjustemntX,pos[1]+self.spawnOffsetY-posAdjustemntY)

    # function to update some preoprty about the hud
    def update(self):

        if self.extraProcessing:

            for f in self.extraProcessing:

                f(self)

        # draw
        self.submit_to_render()
        
    def update_matrices(self):
            
        ### SIZE VECTOR ###
        # define size vector
        
        
        ### MODEL MATRIX ###
        
        # reset model matrix
        self.modelMatrix = glm.mat4(1.0)
        
        # order is scale -> rotate -> translate
    #     model = glm::translate(model, glm::vec3(0.5f * size.x, 0.5f * size.y, 0.0f)); 
    # model = glm::rotate(model, glm::radians(rotate), glm::vec3(0.0f, 0.0f, 1.0f)); 
    # model = glm::translate(model, glm::vec3(-0.5f * size.x, -0.5f * size.y, 0.0f));
        # scale
        # translate, y is negative because of pygame, we stop nmegating hurtbox here because the projection amtrix handles the convbersion from pygame to regular rendering
        self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(self.hurtbox.centerx + self.sprite_offsetx,-self.hurtbox.centery - self.sprite_offsety,0))
        
        # top left origin adjustments
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(0.5*self.sizeVector.x,0.5*self.sizeVector.y,0))
        
        # rotate, vec3 is axis we want to rotate on
        self.modelMatrix = glm.rotate(self.modelMatrix,glm.radians(float(-self.currentAngle)),glm.vec3(0,0,1))
        
        # self.modelMatrix = glm.translate(self.modelMatrix,glm.vec3(-0.5*self.sizeVector.x,-0.5*self.sizeVector.y,0))
        
        # scale x and y by zoom
        self.modelMatrix = glm.scale(self.modelMatrix,glm.vec3(self.zoom*self.sizeVector.x*0.5,self.zoom*self.sizeVector.y*0.5,0))
        
        ### VIEW MATRIX ###
        
        # reset matrix
        self.viewMatrix = glm.mat4(1.0)
                        
        ### ORTHOGRAPHIC MATRIX ###
        self.orthographicMatrix = glm.ortho((-gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_width/2)/gameScreen.zoom,(-gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,(gameScreen.windows[self.surface_to_draw_on].win_height/2)/gameScreen.zoom,0,100)
    
    
        
    def set_default_uniforms(self):
            
        self.update_matrices()
        
        # run timer
        self.xTimer.start_timer()
        self.xTimer.run_timer()

        gameScreen.shaderPrograms[self.shader]['timeX'] = self.xTimer.elapsed_time
        gameScreen.shaderPrograms[self.shader]['modelMatrix'].write(self.modelMatrix)
        gameScreen.shaderPrograms[self.shader]['viewMatrix'].write(self.viewMatrix)
        gameScreen.shaderPrograms[self.shader]['orthographicMatrix'].write(self.orthographicMatrix)
        
class HUD():

    def __init__(self):

        self.hud_elements = {}
        self.active_elements = []


    def add_element(self,group:str,hud_element:HUD_element):

        if not group in self.hud_elements:

            self.hud_elements[group] = [hud_element]

        elif group in self.hud_elements:

            self.hud_elements[group].append(hud_element)
        

    def display_hud(self):

        # get active elemnets
        self.active_elements = []

        for group in self.hud_elements:

            for hud_element in self.hud_elements[group]:

                if hud_element.display:

                    hud_element.update()
                    # self.parent_node.submit_to_render()
                    # hud_element.draw_surface(position=hud_element.hurtbox.center)

                    # draw rect for debugging 
                    # hud_element.draw_rect()

                    self.active_elements.append(hud_element)

    # give list of hud element groups and they will be turned off
    def deactivate_hud_elements(self,groupNames:list):

        for group in groupNames:

            for hudElement in self.hud_elements[group]:

                hudElement.display = False


    # give list of hud element groups and they will be turned off
    def activate_hud_elements(self,groupNames:list):

        for group in groupNames:

            for hudElement in self.hud_elements[group]:

                hudElement.display = True




  


# set hud
overlay = HUD()
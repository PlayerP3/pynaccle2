import random,math,string
from pygame.math import Vector2
from .objectsystem import objectManager
from .utils import *
from .screen import gameScreen
from .sdf import SDF
from pyglm import glm


class Raycast(SDF):

    def __init__(self,raycastNumber:int=2,raycastDepth:int=96,raycastWidth:int=40,raycastOffset:float=0,raycastType:int=1,starting_position:tuple=(0,0),target_position:tuple=(0,0),drawRaycast:bool = False,spriteWidth:int=320,spriteHeight:int=320):

        super().__init__()
        
        self.shader = 'raycast'
        self.display = False
        self.raycastNumber = raycastNumber
        self.raycastDepth = raycastDepth
        self.drawRaycast = drawRaycast
        self.raycastWidth = raycastWidth
        self.raycastType = raycastType
        self.raycastOffset = raycastOffset
        self.starting_position = starting_position
        self.target_position = target_position
        self.zlayer_drawing = 2
        self.objects_colliding_with_raycast = {} # stores the ray number and the objects e.g 0 : [wall,player]
        self.raynumber_ray = {}

        # this is a hard coded and makes the size of the texture we use to draw the raycast on
        self.spriteWidth = spriteWidth
        self.spriteHeight = spriteHeight
        
    # reinit
    def init(self,attributes:dict={}):

        for att,val in attributes.items():

            setattr(self,att,val)
            
        super().init_sprite()
        
    def set_default_uniforms(self):
                
        self.update_matrices()

        
        gameScreen.shaderPrograms[self.shader]['lineStartWorldPos'] = Vector2(self.starting_position)
        gameScreen.shaderPrograms[self.shader]['lineEndWorldPos'] = Vector2(self.target_position)
        gameScreen.shaderPrograms[self.shader]['raycastWidth'] = self.raycastWidth
        gameScreen.shaderPrograms[self.shader]['raycastDepth'] = self.raycastDepth
        gameScreen.shaderPrograms[self.shader]['raycastType'] = self.raycastType
        gameScreen.shaderPrograms[self.shader]['raycastNumber'] = self.raycastNumber
        gameScreen.shaderPrograms[self.shader]['viewportSize'] = glm.vec2(gameScreen.windows[self.surface_to_draw_on].win_width,gameScreen.windows[self.surface_to_draw_on].win_height)
        gameScreen.shaderPrograms[self.shader]['modelMatrix'].write(self.modelMatrix)
        gameScreen.shaderPrograms[self.shader]['viewMatrix'].write(self.viewMatrix)
        gameScreen.shaderPrograms[self.shader]['orthographicMatrix'].write(self.orthographicMatrix)

    # store the raycast which is the raynumbers and then the actual ray/line
    def update_raycast(self):

        # if target and start are the same return nothing 
        self.raynumber_ray = find_raycast(starting_point=self.starting_position,target_point_to_stop_at=self.target_position,raycastNumber=self.raycastNumber,
                      raycastDepth=self.raycastDepth,raycastWidth=self.raycastWidth,raycastOffset=self.raycastOffset)

    def get_middle_line(self):

        return [self.raynumber_ray[ind] for ind in find_median_values(array_of_values=self.raynumber_ray.keys(),number_to_return=1)]
        
    # MIGHT BE VERY COMPUTATIONALLY EXPENSIVE
    # get list of objs colliding with raycast
    def find_objects_colliding_with_raycast(self):

        # reset dict 
        self.objects_colliding_with_raycast = {}

        # go through all the rays in the raycast
        for rnum in self.raynumber_ray:

            self.objects_colliding_with_raycast[rnum] = []
        

            ray = self.raynumber_ray[rnum]
        
            # find all tiles that the line intersects
            intersected_tiles = bresenham(int(ray[0][0]),int(ray[0][1]),int(ray[1][0]),int(ray[1][1]))

            # get all objects on the intersected tiles
            for tile in list(set(intersected_tiles)):
                
                if tile in objectManager.object_positions:

                    self.objects_colliding_with_raycast[rnum].extend(objectManager.object_positions[tile])

        # filter objects colldied with
        self.filter_objects_colliding_with_raycast()

    # keep objects we are interested in detecting collisions for with raycast
    def filter_objects_colliding_with_raycast(self,filtered_obj_classes=['Wall']):

        # removing ray numbers
        rnum_to_delete = []

        # keep walls only
        for rnum,gobjs in self.objects_colliding_with_raycast.items():

            # filter gobjs to only keep walls
            gobjs = [myobj for myobj in gobjs if myobj.__class__.__name__ in filtered_obj_classes]

            # store to delete ray number entry in dict of ray number gobjs colldied with
            if not gobjs:
                rnum_to_delete.append(rnum)

            elif gobjs:
                self.objects_colliding_with_raycast[rnum] = gobjs

        # delete empty ray numbers in the collision dict
        for rnum in rnum_to_delete:
            del self.objects_colliding_with_raycast[rnum]

    # get closest object that hit the raycast
    def get_closest_object(self):

        if self.objects_colliding_with_raycast:

            collided_objects = []

            # get list of collided objects
            for rnum,gobjs in self.objects_colliding_with_raycast.items():

                collided_objects.extend(gobjs)

            return min(list(set(collided_objects)),key = lambda item:(Vector2(self.starting_position)-Vector2(item.hurtbox.center)).length())

        else:
            return None 

    
    # find objects colliding with raycast
    def detect_collision_with_raycast(self):

        # create raycast
        self.update_raycast()

        # find objects colliding with it
        self.find_objects_colliding_with_raycast()

        # draw raycast
        if self.display:
            endpoints = []

            for rnum,ray in self.raynumber_ray.items():

                endpoints.append(ray[1])

            endpoints.insert(0,self.starting_position)
            
            if len(endpoints) > 2:
            
                self.draw_polygon(zlayer=5,endpoints=endpoints)
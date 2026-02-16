import glfw
import glm

from typing import Union

from settings import *

number = Union[int, float]

class Camera:
    def __init__(
            self, window,
            position: tuple[number, number, number],
            rotation: tuple[number, number, number],
            FOV:  number = CAMERA_FOV,
            NEAR: number = CAMERA_NEAR,
            FAR:  number = CAMERA_FAR,
            moveSpeed:   number = CAMERA_MOVE_SPEED,
            lookSpeed:   number = CAMERA_LOOK_SPEED,
            sensitivity: number = CAMERA_SENSITIVITY
        ) -> None:
        
        self.position = glm.vec3(position)
        self.rotation = glm.vec3(rotation)
        
        self.window = window
        
        self.FOV  = FOV
        self.NEAR = NEAR
        self.FAR  = FAR
        
        self.moveSpeed   = moveSpeed
        self.lookSpeed   = lookSpeed
        self.sensitivity = sensitivity
        
        self.lastMouseDown = False
        
        self.updateVectors()
        
        self.PM = self.getPM()
        self.VM = self.getVM()

    def getVM(self) -> glm.mat4x4:
        return glm.lookAt(self.position, self.position + self.rotation, self.up)
    
    def getPM(self) -> glm.mat4x4:
        size = glfw.get_window_size(self.window)
        return glm.perspective(glm.radians(self.FOV), size[0] / size[1], self.NEAR, self.FAR)
    
    def update(self) -> None:
        self.updateRotation()
        self.updatePosition()
        
        self.VM = self.getVM()
    
    def updatePosition(self) -> None:
        dx = (glfw.get_key(self.window, glfw.KEY_D) == glfw.PRESS) - (glfw.get_key(self.window, glfw.KEY_A) == glfw.PRESS)
        dy = (glfw.get_key(self.window, glfw.KEY_Q) == glfw.PRESS) - (glfw.get_key(self.window, glfw.KEY_E) == glfw.PRESS)
        dz = (glfw.get_key(self.window, glfw.KEY_W) == glfw.PRESS) - (glfw.get_key(self.window, glfw.KEY_S) == glfw.PRESS)
        
        moveVector = glm.vec3(0)
        if dx == 0 and dy == 0 and dz == 0:  return
        if dx != 0:  moveVector += self.right * dx
        if dy != 0:  moveVector += self.up    * dy
        if dz != 0:  moveVector += self.front * dz
        
        self.position += glm.normalize(moveVector) * self.moveSpeed
    
    def updateRotation(self) -> None:
        pitch = (glfw.get_key(self.window, glfw.KEY_UP)    == glfw.PRESS) - (glfw.get_key(self.window, glfw.KEY_DOWN) == glfw.PRESS)
        yaw   = (glfw.get_key(self.window, glfw.KEY_RIGHT) == glfw.PRESS) - (glfw.get_key(self.window, glfw.KEY_LEFT) == glfw.PRESS)
        
        if glfw.get_mouse_button(self.window, glfw.MOUSE_BUTTON_LEFT) == glfw.PRESS:
            if self.lastMouseDown:
                position = glm.vec2(glfw.get_cursor_pos(self.window))
                dx, dy = position - glm.vec2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                
                pitch -= dy * self.sensitivity
                yaw   += dx * self.sensitivity
                
            glfw.set_cursor_pos(self.window, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
            
            glfw.set_input_mode(self.window, glfw.CURSOR, glfw.CURSOR_HIDDEN)
            self.lastMouseDown = True
        else:
            glfw.set_input_mode(self.window, glfw.CURSOR, glfw.CURSOR_NORMAL)
            self.lastMouseDown = False
        
        self.rotation.x += pitch
        self.rotation.y += yaw
        
        self.rotation.y %= 360
        self.rotation.z %= 360
        
        maxAngle = 75
        if   self.rotation.x < -maxAngle:  self.rotation.x = -maxAngle
        elif self.rotation.x >  maxAngle:  self.rotation.x =  maxAngle
        
        self.updateVectors()

    def updateVectors(self) -> None:
        pitch = glm.radians(self.rotation.x)
        yaw   = glm.radians(self.rotation.y)
        roll  = glm.radians(self.rotation.z)

        # Calculate Front Vector
        self.front = glm.vec3(
            glm.cos(pitch) * glm.cos(yaw),
            glm.sin(pitch),
            glm.cos(pitch) * glm.sin(yaw)
        )
        self.front = glm.normalize(self.front)

        # Calculate Right and Up Vectors
        self.right = glm.normalize(glm.cross(self.front, glm.vec3(0, 1, 0)))
        self.up    = glm.normalize(glm.cross(self.right, self.front))

        # Apply Roll
        rotationMatrix = glm.rotate(glm.mat4(1.0), roll, self.front) # type: ignore
        self.right = glm.vec3(rotationMatrix * glm.vec4(self.right.x, self.right.y, self.right.z, 0.0))
        self.up    = glm.vec3(rotationMatrix * glm.vec4(self.up.x,    self.up.y,    self.up.z,    0.0))

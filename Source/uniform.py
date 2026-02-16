import glm
from OpenGL.GL import *

def createUniform(program, name: str, data) -> None:
    location = glGetUniformLocation(program, name)
    
    if   isinstance(data, int):    glUniform1i(location, data)
    elif isinstance(data, float):  glUniform1f(location, data)
    elif isinstance(data, tuple):
        length = len(data)
        if isinstance(data[0], int):
            if   length == 1:  glUniform1i(location, *data)
            elif length == 2:  glUniform2i(location, *data)
            elif length == 3:  glUniform3i(location, *data)
            elif length == 4:  glUniform4i(location, *data)
        
        elif isinstance(data[0], float):
            if   length == 1:  glUniform1f(location, *data)
            elif length == 2:  glUniform2f(location, *data)
            elif length == 3:  glUniform3f(location, *data)
            elif length == 4:  glUniform4f(location, *data)
    
    elif isinstance(data, glm.vec1):  glUniform1f(location, *data.to_tuple())
    elif isinstance(data, glm.vec2):  glUniform2f(location, *data.to_tuple())      
    elif isinstance(data, glm.vec3):  glUniform3f(location, *data.to_tuple())
    elif isinstance(data, glm.vec4):  glUniform4f(location, *data.to_tuple())

from OpenGL.GL import *

def compileShader(source, shaderType):
    shader = glCreateShader(shaderType)
    
    glShaderSource(shader, source)
    glCompileShader(shader)
    
    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        error = glGetShaderInfoLog(shader).decode()
        raise RuntimeError(f"Shader compile error: {error}")
    
    return shader

def createProgram(vertexSource, fragmentSource):
    vs = compileShader(vertexSource,   GL_VERTEX_SHADER  )
    fs = compileShader(fragmentSource, GL_FRAGMENT_SHADER)
    
    program = glCreateProgram()
    
    glAttachShader(program, vs)
    glAttachShader(program, fs)
    glLinkProgram(program)
    
    if not glGetProgramiv(program, GL_LINK_STATUS):
        error = glGetProgramInfoLog(program).decode()
        raise RuntimeError(f"Program link error: {error}")
    
    glDeleteShader(vs)
    glDeleteShader(fs)
    
    return program

def createComputeProgram(source):
    shader = compileShader(source, GL_COMPUTE_SHADER)
    
    program = glCreateProgram()
    glAttachShader(program, shader)
    glLinkProgram(program)
    
    if not glGetProgramiv(program, GL_LINK_STATUS):
        error = glGetProgramInfoLog(program)
        raise RuntimeError(f"Program link failed:\n{error.decode()}")
    
    return program

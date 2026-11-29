#version 330 core


uniform mat4 modelMatrix;
uniform mat4 viewMatrix;
uniform mat4 orthographicMatrix;
uniform float currentFrameNumber;
uniform float totalFrameNumber;

in vec2 vertexPosition;
in vec2 textureCoordinate;
out vec2 uvs;   

void main() {
    
    uvs = vec2((textureCoordinate.x/totalFrameNumber) + (currentFrameNumber/totalFrameNumber) ,textureCoordinate.y);
    

    gl_Position = orthographicMatrix * viewMatrix * modelMatrix * vec4(vertexPosition, 0.0, 1.0);
}
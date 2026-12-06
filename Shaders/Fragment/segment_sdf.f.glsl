#version 330 core

uniform vec2 lineStartWorldPos;
uniform vec2 lineEndWorldPos;
uniform vec2 viewportSize;
uniform mat4 viewMatrix;
uniform mat4 orthographicMatrix;
uniform float alpha=1; // between 0 and 1

// uniform float time;
out vec4 f_color;

float sdSegment( in vec2 p, in vec2 a, in vec2 b )
{
    vec2 pa = p-a, ba = b-a;
    float h = clamp( dot(pa,ba)/dot(ba,ba), 0.0, 1.0 );
    return length( pa - ba*h );
}

void main() {

    //vec2 NDC = (2*vec2(gl_FragCoord.xy)-resolution.xy)/min(resolution.x,resolution.y);
    // we do not mul;tiply by -2 here becasue think of how clip sapce represent a coordinate system of 1 to -1, if we multuply by -2 we are inverting the y coordinate because for frag coord the origin is bottom left of the screen
    float NDCx = ((gl_FragCoord.x - 0.5)/viewportSize.x - 0.5) * 2; 
    float NDCy = ((gl_FragCoord.y - 0.5)/viewportSize.y - 0.5) * 2; 
    mat4 invMatrix = inverse(orthographicMatrix*viewMatrix);
    vec4 pointWorldPos = invMatrix * vec4(NDCx,NDCy,0,1);

    // - world pos because of python coordinate system being negative
    float d = sdSegment(vec2(pointWorldPos.x,-pointWorldPos.y),lineStartWorldPos,lineEndWorldPos);

    if ( d <= 0.3) {
        f_color = vec4(1.0, 0.0, 0.0, 1.0);
    }

    else{
        f_color = vec4(0,0,0,255);
        
    }
    
    
}

#version 330 core

uniform vec2 resolution;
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

    float d = sdSegment((2*vec2(gl_FragCoord.xy)-resolution.xy)/min(resolution.x,resolution.y),vec2(-1,1),vec2(1,-1));

    if ( d == 0) {
        f_color = vec4(255,0,0,255);
    }

    else{
        f_color = vec4(0,0,255,255);
        
    }
    
    
}

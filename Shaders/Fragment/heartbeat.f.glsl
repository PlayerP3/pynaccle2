#version 330 core

uniform float radius=0.02; // since we are using the UV then max radius is 1 because uv coors are from 0 to 1
uniform float timeX;
// uniform float timeY;
uniform float timerCorrection=-1.0; // because our timer can only go between 0 and positiive integers, we subtract every timer value by -1 so values are locked between -1 and 1
uniform float amplitude=0.47; // between 0.5 and 0, mad eit slightly less than 0.5 so it doenst clip at the top
uniform float numberOfPeaks=10; // number of peaks
uniform float speedY=0.5;
uniform float trailLength=0.5;
uniform float alpha=1; // between 0 and 1

// uniform float time;
in vec2 uvs;
out vec4 f_color;

float sdSegment( in vec2 p, in vec2 a, in vec2 b, in float r )
{
    vec2 ba = b-a;
    vec2 pa = p-a;
    float h = clamp( dot(pa,ba)/dot(ba,ba), 0.0, 1.0 );
    return length(pa-h*ba)-r;
}

// length is found relative to an origin (0,0) and in the case of the example since it is NDC the origin is the center of the screen
float sdCircle( vec2 p, float r )
{
    return length(p) - r;
}

float sdCircleNewOrigin( vec2 p,vec2 o, float r )
{
    return distance(p,o) - r;
}


void main() {

    vec2 origin = vec2(0.5,0.5);

    // max offset is 0.5 on the x axis, + is left, - goes right , i dont know why because tl tr is specified as 0 to 1
    float correctedTimeX = timeX + timerCorrection;
    float xOffset = 0.5 * (correctedTimeX*-1); // multiply by -1 because of comment above, x axis is flipped, 0.5 here is arbitrary but jus to lock us between -1 and 1

    // max offset is 0.5 on the y axis, + is up, - goes down, the time always has to start at 0; we add one to the timer correction because for the y axis we actually want the timer to start at 0 and not negative so it starts at the middle of the texture
    float correctedTimeY = timeX + timerCorrection+1;
    float yOffset = amplitude*sin(correctedTimeY*speedY*numberOfPeaks);

    // set newx and newy after adding offset
    vec2 uvsOffset = vec2(uvs.x+xOffset,uvs.y+yOffset);

    // find point that is trail length away from center of sd circle, center point of sd circle is point (our unknown X) from origin of 0.5 m given a radius of half r

    

    // here our origin is 0.5 0.5 because that is the center of the uv coors mapping
    float d = sdCircleNewOrigin(uvsOffset,origin,radius);


    if (d > 0){
        f_color = vec4(0,0,1,1);

        // find angle the circle is moving in 
        float circleMovementAngle = sin(correctedTimeY*speedY*numberOfPeaks);

    }
    else{
        f_color = vec4(0.0, 1.0, 0, 1.0);

        float x = sdCircleNewOrigin(uvsOffset,origin,0.01);

        if (x < 0){
            f_color = vec4(1.0, 0.07, 0.0, 1.0);
        }
    }

}

// create a circle
// circle moves along the x axis in a linear manner, and it clips so when it reaches the end then it just resets 
// the y axis movement is controlled by some sin/cos function to make it go up and down along the line
// make a trail behind it
// define a line, the closer the line is to the center of the circle, the higher the alpha is 
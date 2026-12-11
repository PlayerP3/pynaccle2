#version 330 core

uniform float health=0.1;
uniform float radius=0.01; // since we are using the UV then max radius is 0.5 because uv coors are from 0 to 1 so we have 0.5 on each side
uniform float timeX=1;
uniform float timerCorrection=-1.0; // because our timer can only go between 0 and positiive integers, we subtract every timer value by -1 so values are locked between -1 and 1
uniform float trailThickness=0.02;
uniform float timeToTriggerYMovement=0.3; // after this time, then we start applying y offset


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

    // set health colour and wave speed/amplitudes
    vec3 healthColour;
    int waveSpeed; // has to be int or glitches happen
    float waveAmplitude;
    float waveFrequency; // values of .5 are okay and things still end up in the middle
    float trailLength;


    if (health == 1){
        healthColour = vec3(0,1,0);
        waveSpeed = 1;
        waveAmplitude = 0.4;
        waveFrequency=1.5;
        trailLength=2.6;
    }
    else if (health > 0.75){
        healthColour = vec3(1.0, 0.57, 0.0);
        waveSpeed = 2;
        waveAmplitude = 0.35;
        waveFrequency=2;
        trailLength=3.4;
    }
    else if (health > 0.4){
        healthColour = vec3(1.0, 0.98, 0.0);
        waveSpeed = 2;
        waveAmplitude = 0.2;
        waveFrequency=2.5;
        trailLength=4.0;
    }
    else if (health > 0){
        healthColour = vec3(1.0, 0.0, 0.0);
        waveSpeed = 3;
        waveAmplitude = 0.13;
        waveFrequency=3;
        trailLength=4.9;
    }

    vec2 origin = vec2(0.5,0.5);

    // max offset is 0.5 on the x axis, + is left, - goes right , i dont know why because tl tr is specified as 0 to 1
    float correctedTimeX = (timeX*waveSpeed) + timerCorrection;
    float xOffset = 0.5 * (correctedTimeX*-1); // multiply by -1 because of comment above, x axis is flipped, 0.5 here is arbitrary but jus to lock us between -1 and 1

    // max offset is 0.5 on the y axis, + is up, - goes down, the time always has to start at 0; we add one to the timer correction because for the y axis we actually want the timer to start at 0 and not negative so it starts at the middle of the texture
    float correctedTimeY = (timeX*waveSpeed) + timerCorrection+1;
    
    // lag before peak starts
    // if (timeX <= timeToTriggerYMovement){
    //     correctedTimeY = 0;
    // }
    // else{
    //     correctedTimeY -= timeToTriggerYMovement;
    // }
  
    // raduans 180 and 360 are pi and 2pi respectively
    float yOffset = ((2*waveAmplitude)/radians(180.0))*asin(sin(radians(360.0)*correctedTimeY*waveFrequency));
   
    // set newx and newy after adding offset
    vec2 uvsOffset = vec2(uvs.x+xOffset,uvs.y+yOffset);

    // here our origin is 0.5 0.5 because that is the center of the uv coors mapping
    float distToCircle = sdCircleNewOrigin(uvsOffset,origin,radius);

    // sample curve using uv coordinate as x, dont know why we divide by 0.5 here
    float trailY = ((2*waveAmplitude)/radians(180.0))*asin(sin(radians(360.0)*(uvs.x/0.5)*waveFrequency));

    float distanceFromUVToTrail = abs(uvs.y+trailY-0.5);    

    // draw the line
    if (distanceFromUVToTrail < trailThickness){

        // find distance between uv offset which is the leading circle, and the current x in the uvs, i dont know why we divide by 0.5
        float distanceFromTrailToLeadingCircle = fract(((timeX*waveSpeed)*0.5)-uvs.x);
        
        // calculate alpha of the trail
        float alpha = pow(1-distanceFromTrailToLeadingCircle,10/trailLength);
        
        f_color = vec4(healthColour, alpha);
    }

    // if outside the defined circle
    if (distToCircle < 0){
        f_color = vec4(healthColour, 1.0);
    }
       
    }
   



// create a circle
// circle moves along the x axis in a linear manner, and it clips so when it reaches the end then it just resets 
// the y axis movement is controlled by some sin/cos function to make it go up and down along the line
// make a trail behind it
// define a line, the closer the line is to the center of the circle, the higher the alpha is 
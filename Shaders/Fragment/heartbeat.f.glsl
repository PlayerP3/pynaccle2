#version 330 core

uniform float health=1;
uniform float radius=0.025; // since we are using the UV then max radius is 0.5 because uv coors are from 0 to 1 so we have 0.5 on each side
uniform float timeX=1;
uniform float timerCorrection=-1.0; // because our timer can only go between 0 and positiive integers, we subtract every timer value by -1 so values are locked between -1 and 1
uniform float amplitude=0.47; // between 0.5 and 0, mad eit slightly less than 0.5 so it doenst clip at the top
uniform float numberOfPeaks=5; // number of peaks
uniform float speedY=0.25;
uniform float trailLength=0.9;
uniform float trailThickness=0.02;
uniform float timeToTriggerYMovement=0.3; // after this time, then we start applying y offset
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

    // set health colour 
    vec3 healthColour;

    if (health == 1){
        healthColour = vec3(0,1,0);
    }
    else if (health > 0.75){
        healthColour = vec3(1.0, 0.57, 0.0);
    }
    else if (health > 0.4){
        healthColour = vec3(1.0, 0.98, 0.0);
    }
    else if (health > 0){
        healthColour = vec3(1.0, 0.0, 0.0);
    }


    vec2 origin = vec2(0.5,0.5);

    // max offset is 0.5 on the x axis, + is left, - goes right , i dont know why because tl tr is specified as 0 to 1
    float correctedTimeX = timeX + timerCorrection;
    float xOffset = 0.5 * (correctedTimeX*-1); // multiply by -1 because of comment above, x axis is flipped, 0.5 here is arbitrary but jus to lock us between -1 and 1

    // max offset is 0.5 on the y axis, + is up, - goes down, the time always has to start at 0; we add one to the timer correction because for the y axis we actually want the timer to start at 0 and not negative so it starts at the middle of the texture
    float correctedTimeY = timeX + timerCorrection+1;
    
    // lag before peak starts
    // if (timeX <= timeToTriggerYMovement){
    //     correctedTimeY = 0;
    // }
    // else{
    //     correctedTimeY -= timeToTriggerYMovement;
    // }
  
    // raduans 180 and 360 are pi and 2pi respectively
    float yOffset = ((2*amplitude)/radians(180.0))*asin(sin(radians(360.0)*correctedTimeY*speedY*numberOfPeaks));
   
    // set newx and newy after adding offset
    vec2 uvsOffset = vec2(uvs.x+xOffset,uvs.y+yOffset);

    // here our origin is 0.5 0.5 because that is the center of the uv coors mapping
    float distToCircle = sdCircleNewOrigin(uvsOffset,origin,radius);

    // sample curve using uv coordinate as x
    float trailY = ((2*amplitude)/radians(180.0))*asin(sin(radians(360.0)*uvs.x*speedY*numberOfPeaks));

    float distanceFromUVToTrail = abs(uvs.y+trailY-0.5);

    // have different ds for the real ball, and the also create a slightly smaller one that we sample past positions to get the line. Our issue is right niow
    // when we change angle we are still getting dist between the current ball and the old pos at the curve

    // set default black colour
    f_color = vec4(0,0,0,1);

    // if outside the defined circle
    if (distToCircle < 0){
        f_color = vec4(healthColour, 1.0);
    }
    if (distanceFromUVToTrail < trailThickness){

        // find distance between uv offset which is the leading circle, and the current x in the 
        float distanceFromTrailToLeadingCircle = abs(uvsOffset.x-uvs.x);

        if (distanceFromTrailToLeadingCircle < trailLength){
        
            f_color = vec4(healthColour, 1.0);

        }

       
    }
   

}

// create a circle
// circle moves along the x axis in a linear manner, and it clips so when it reaches the end then it just resets 
// the y axis movement is controlled by some sin/cos function to make it go up and down along the line
// make a trail behind it
// define a line, the closer the line is to the center of the circle, the higher the alpha is 
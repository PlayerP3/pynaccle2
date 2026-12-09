#version 330 core

uniform float radius=0.025; // since we are using the UV then max radius is 0.5 because uv coors are from 0 to 1 so we have 0.5 on each side
uniform float timeX;
uniform float timerCorrection=-1.0; // because our timer can only go between 0 and positiive integers, we subtract every timer value by -1 so values are locked between -1 and 1
uniform float amplitude=0.47; // between 0.5 and 0, mad eit slightly less than 0.5 so it doenst clip at the top
uniform float numberOfPeaks=25; // number of peaks
uniform float speedY=0.25;
uniform float trailLength=0.6;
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

    vec2 origin = vec2(0.5,0.5);

    // max offset is 0.5 on the x axis, + is left, - goes right , i dont know why because tl tr is specified as 0 to 1
    float correctedTimeX = timeX + timerCorrection;
    float xOffset = 0.5 * (correctedTimeX*-1); // multiply by -1 because of comment above, x axis is flipped, 0.5 here is arbitrary but jus to lock us between -1 and 1


    // max offset is 0.5 on the y axis, + is up, - goes down, the time always has to start at 0; we add one to the timer correction because for the y axis we actually want the timer to start at 0 and not negative so it starts at the middle of the texture
    float correctedTimeY = timeX + timerCorrection+1;
    
    // // lag before peak starts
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
    float d = sdCircleNewOrigin(uvsOffset,origin,radius);

    // have different ds for the real ball, and the also create a slightly smaller one that we sample past positions to get the line. Our issue is right niow
    // when we change angle we are still getting dist between the current ball and the old pos at the curve

    // if outside the defined circle
    if (d > 0){
        f_color = vec4(0,0,0,1);

        // sample previous positions of the circle, and make a smaller one that we colour so we technically make a trail from that
        for (float distFromBall=0; distFromBall<trailLength; distFromBall+=0.001){

            // simulate old circle positions, if current d - new d is a certain value then set colour to green and reduce alpha by trail length
            float correctedTimeX = timeX - distFromBall + timerCorrection;
            float xOffset = 0.5 * (correctedTimeX*-1); // multiply by -1 because of comment above, x axis is flipped, 0.5 here is arbitrary but jus to lock us between -1 and 1

            // max offset is 0.5 on the y axis, + is up, - goes down, the time always has to start at 0; we add one to the timer correction because for the y axis we actually want the timer to start at 0 and not negative so it starts at the middle of the texture
            float correctedTimeY = timeX - distFromBall + timerCorrection+1;

            // if (timeX <= timeToTriggerYMovement){
            //     correctedTimeY = 0;
            // }
            // else{
            //     correctedTimeY -= timeToTriggerYMovement;
            // }

            // raduans 180 and 360 are pi and 2pi respectively
            float yOffset = ((2*amplitude)/radians(180.0))*asin(sin(radians(360.0)*correctedTimeY*speedY*numberOfPeaks));

            
            // set newx and newy after adding offset
            vec2 oldCirclePosition = vec2(uvs.x+xOffset,uvs.y+yOffset);

            float newD = sdCircleNewOrigin(oldCirclePosition,origin,0.001);
            
            if (newD < 0.01 ){
                
                f_color = vec4(0.0, smoothstep(1,0,distFromBall/trailLength), 0, smoothstep(1,0,distFromBall/trailLength));
                }}
    }
    else{
        f_color = vec4(0.0, 1.0, 0, 1.0);

    }

}

// create a circle
// circle moves along the x axis in a linear manner, and it clips so when it reaches the end then it just resets 
// the y axis movement is controlled by some sin/cos function to make it go up and down along the line
// make a trail behind it
// define a line, the closer the line is to the center of the circle, the higher the alpha is 
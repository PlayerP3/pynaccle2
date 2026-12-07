#version 330 core

uniform vec2 lineStartWorldPos;
uniform vec2 lineEndWorldPos;
uniform float raycastWidth;
uniform int raycastType;
uniform int raycastDepth;
uniform int raycastNumber;
uniform float newPosDistanceFromOriginalPos=-10; // how far back we want to travel along the center line; positvie values are futher 'down' and negative values are further 'up';
uniform float cutoffDistanceToNewPos=20; // anything that is x pixels close to the new pos gets cut off
uniform float radius=0;
// uniform float raycastOffset;
uniform vec2 viewportSize;
uniform mat4 viewMatrix;
uniform mat4 orthographicMatrix;
uniform float alpha=1; // between 0 and 1

// uniform float time;
out vec4 f_color;

float sdSegment( in vec2 p, in vec2 a, in vec2 b, in float r )
{
    vec2 ba = b-a;
    vec2 pa = p-a;
    float h = clamp( dot(pa,ba)/dot(ba,ba), 0.0, 1.0 );
    return length(pa-h*ba)-r;
}


void main() {

    if (raycastType == 0){

        // set default f color
        f_color = vec4(0,0,0,0);

        // find distance between points
        float depth = length(lineStartWorldPos-lineEndWorldPos);

        // find direction vector 
        vec2 directionVector = lineEndWorldPos - lineStartWorldPos;

        // find center line angle
        float centerAngle = atan(directionVector.y,directionVector.x);

        //  get startting and ending angle
        float startingAngle = centerAngle + radians(raycastWidth);
        float endingAngle = centerAngle - radians(raycastWidth);

        // float step angle 
        float stepAngle = radians(0.0);

        // if multiple raycasts then find new step angle
        if (raycastNumber > 1){
            stepAngle = (startingAngle - endingAngle)/(raycastNumber - 1);
        }
        // otherwise if we have one line then set starting angle to the center one
        else{
            startingAngle = centerAngle;
        }

        // # set a MAX depth
        // # if it is higher than the max depth then set the end point to the max depth
        // # if max_depth >= DEPTH:

        // find angle between end pos and start pos
        // loop through some angles
        // for (float i = startingAngle; i <= endingAngle-0.1; i -= stepAngle) {
        for (int i = 0; i < raycastNumber; i ++) {
        
            // rotate line end pos
            float endPosX = lineStartWorldPos.x + (cos(startingAngle)*raycastDepth);
            float endPosY = lineStartWorldPos.y + (sin(startingAngle)*raycastDepth);
            
            // subtract step
            startingAngle -= stepAngle;

            // we do not mul;tiply by -2 here becasue think of how clip sapce represent a coordinate system of 1 to -1, if we multuply by -2 we are inverting the y coordinate because for frag coord the origin is bottom left of the screen
            float NDCx = ((gl_FragCoord.x-0.5)/viewportSize.x - 0.5) * 2; 
            float NDCy = ((gl_FragCoord.y-0.5)/viewportSize.y - 0.5) * 2; 
            mat4 invMatrix = inverse(orthographicMatrix*viewMatrix);
            vec4 pointWorldPos = invMatrix * vec4(NDCx,NDCy,0,1);
            float px = 2.0/720;

            // - world pos because of python coordinate system being negative
            float d = sdSegment(vec2(pointWorldPos.x,-pointWorldPos.y),lineStartWorldPos,vec2(endPosX,endPosY),radius);

            if ( d <= 0.6) {
                vec3 col = vec3(0.65,0.85,1.0);
                // col *= 1.0 - exp2(-12.0*abs(d));
                // col *= 0.8 + 0.2*cos(120.0*d);
                // col = mix( col, vec3(1.0), smoothstep(1.5*px,0.0,abs(d)-0.002) );
                f_color = vec4(col,1.0);
            }
        }
    }
    else{
        // set default f color
        f_color = vec4(0,0,0,0);

        // find distance between points
        float depthToInitialStartPos = length(lineStartWorldPos-lineEndWorldPos);

        // find direction vector 
        vec2 directionVector = lineEndWorldPos - lineStartWorldPos;

        // find center line angle
        float centerAngle = atan(directionVector.y,directionVector.x);

        //  get startting and ending angle
        float startingAngle = centerAngle + radians(raycastWidth/2);
        float endingAngle = centerAngle - radians(raycastWidth/2);

        // float step angle 
        float stepAngle = radians(0.0);

        // if multiple raycasts then find new step angle
        if (raycastNumber > 1){
            stepAngle = (startingAngle - endingAngle)/(raycastNumber - 1);
        }
        // otherwise if we have one line then set starting angle to the center one
        else{
            startingAngle = centerAngle;
        }

        // find new pos that is farther than current one but on the same angle
        vec2 newStartPos = vec2(lineStartWorldPos.x - (cos(centerAngle)*newPosDistanceFromOriginalPos),lineStartWorldPos.y - (sin(centerAngle)*newPosDistanceFromOriginalPos));

        for (int i = 0; i < raycastNumber; i ++) {
        
            // rotate line end pos
            float endPosX = lineStartWorldPos.x + (cos(startingAngle)*raycastDepth);
            float endPosY = lineStartWorldPos.y + (sin(startingAngle)*raycastDepth);
            
            // subtract step
            startingAngle -= stepAngle;

            // we do not mul;tiply by -2 here becasue think of how clip sapce represent a coordinate system of 1 to -1, if we multuply by -2 we are inverting the y coordinate because for frag coord the origin is bottom left of the screen
            float NDCx = ((gl_FragCoord.x-0.5)/viewportSize.x - 0.5) * 2; 
            float NDCy = ((gl_FragCoord.y-0.5)/viewportSize.y - 0.5) * 2; 
            mat4 invMatrix = inverse(orthographicMatrix*viewMatrix);
            vec4 pointWorldPos = invMatrix * vec4(NDCx,NDCy,0,1);
            float px = 2.0/720;

            // - world pos because of python coordinate system being negative
            float d = sdSegment(vec2(pointWorldPos.x,-pointWorldPos.y),newStartPos,vec2(endPosX,endPosY),radius);

            // distance from the pixel pos to the line between new start pos and old start pos
            float distBetweenOldAndNewStartPos = sdSegment(vec2(pointWorldPos.x,-pointWorldPos.y),newStartPos,lineStartWorldPos,radius);

            if ( d <= 0.6 && distBetweenOldAndNewStartPos > cutoffDistanceToNewPos) {
                vec3 col = vec3(1,1,1.0);
                // col *= 1.0 - exp2(-12.0*abs(d));
                // col *= 0.8 + 0.2*cos(120.0*d);
                // col = mix( col, vec3(1.0), smoothstep(1.5*px,0.0,abs(d)-0.002) );
                f_color = vec4(col,1.0);
            }
            }
        
    }
    
    
    
}

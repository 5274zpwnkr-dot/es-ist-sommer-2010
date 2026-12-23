#version 330
uniform mat4 vp;
uniform vec3 move;
uniform float signY;
uniform float spin;
uniform float yaw;
in vec3 pos;
in vec3 norm;
in vec3 rgb;
in float kind;
in vec3 hub;
in vec3 uv;
out vec3 UV;
out vec3 P,N,C;
flat out float K;
void main(){
    UV=uv; P=pos; N=norm; C=rgb; K=kind;
    if (hub.z>0.) {
        mat2 r=mat2(cos(spin),sin(spin),-sin(spin),cos(spin));
        P.yz=hub.yz+r*(P.yz-hub.yz);
        N.yz=r*N.yz;
    }
    P.xy*=signY; N.xy*=signY;
    mat2 turn=mat2(cos(yaw),sin(yaw),-sin(yaw),cos(yaw));
    P.xy=turn*P.xy; N.xy=turn*N.xy;
    P+=move;
    gl_Position=vp*vec4(P,1);
}

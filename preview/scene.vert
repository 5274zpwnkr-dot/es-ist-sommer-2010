#version 330
uniform mat4 vp;
uniform vec3 move;
uniform float signY;
uniform float spin;
uniform float yaw;
uniform float clock;
uniform float blink, chew, mouth;
uniform vec3 oma, opa, son, daughter;   // nod, tilt and turn of the heads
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
    if (kind>25.5) {
        vec3 a=kind<26.5?oma:kind<27.5?opa:kind<28.5?son:daughter;
        mat3 nod=mat3(1.,0.,0., 0.,cos(a.x),sin(a.x), 0.,-sin(a.x),cos(a.x));
        mat3 tilt=mat3(cos(a.y),0.,-sin(a.y), 0.,1.,0., sin(a.y),0.,cos(a.y));
        mat3 turn=mat3(cos(a.z),sin(a.z),0., -sin(a.z),cos(a.z),0., 0.,0.,1.);
        mat3 all=turn*tilt*nod;
        if (kind<26.5||(kind>27.5&&kind<28.5)) {      // the jaw works from the mouth down to the chin
            vec3 q=P-hub;
            float jaw=(1.-smoothstep(.112,.146,q.z))*smoothstep(.035,.075,q.z)*smoothstep(.04,.11,-q.y);
            float open=kind<26.5?chew:mouth;
            P+=jaw*vec3(.35*open,0.,-open);
        }
        P=hub+all*(P-hub);
        N=all*N;
        if (kind<26.5) UV.z+=blink;
        K=24.;
    } else if (hub.z>0.) {
        mat2 r=mat2(cos(spin),sin(spin),-sin(spin),cos(spin));
        P.yz=hub.yz+r*(P.yz-hub.yz);
        N.yz=r*N.yz;
    }
    if (kind==20.) {
        // A tail in the slipstream: a travelling wave that grows towards the tip.
        float w=hub.x*hub.x*.9+hub.x*.12;
        P.x+=w*(.17*sin(clock*17.-hub.x*4.6)+.07*sin(clock*29.-hub.x*7.));
        P.z+=w*(.10*sin(clock*21.-hub.x*5.2+1.)-.10);
    }
    P.xy*=signY; N.xy*=signY;
    mat2 turn=mat2(cos(yaw),sin(yaw),-sin(yaw),cos(yaw));
    P.xy=turn*P.xy; N.xy=turn*N.xy;
    P+=move;
    gl_Position=vp*vec4(P,1);
}

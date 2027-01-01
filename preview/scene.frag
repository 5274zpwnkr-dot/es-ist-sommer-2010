#version 330
uniform vec3 eye, paint;
uniform vec3 cars[16];
uniform sampler2D grain;
uniform sampler2DArray maps;
uniform float travel, clock, detail, alarm, rest, alps;
uniform int silhouette;
in vec3 P,N,C,UV;
flat in float K;
out vec4 frag;
const vec3 sun=vec3(-.48,.48,.735);
const vec3 haze=vec3(.887,.924,.97);
float noise2(vec2 uv){return texture(grain,uv).r;}
vec3 sky(vec3 d){
    float z=clamp(d.z,0.,1.);
    vec3 blue=mix(haze,vec3(.18,.51,.93),1.-exp(-3.9*z));
    vec2 uv=d.xy/(z+.05)*.028;
    float cloud=noise2(uv*.2)*.6+noise2(uv*.6)*.27+noise2(uv*1.7)*.13;
    if(alps>0.){                                // a snowy range ahead and behind
        float a=atan(d.x,abs(d.y));
        float ridge=.02+alps*(.055+.50*(noise2(vec2(a*.013+.31,.37))-.36)+.16*(noise2(vec2(a*.05,.71))-.5)+.035*(noise2(vec2(a*.17,.13))-.5));
        float e=ridge-d.z;
        if(e>0.){
            float rock=noise2(vec2(a*.11+d.z*.09,d.z*.21)), shade=noise2(vec2(a*.16-d.z*.14,.53));
            float snow=smoothstep(.10,.16,d.z+.10*(rock-.5));
            vec3 stone=mix(vec3(.36,.45,.56),vec3(.50,.58,.68),shade);
            blue=mix(mix(stone,vec3(.93,.96,1.)*(.80+.28*shade),snow),haze,.38*exp(-d.z*9.));
        }
    }
    return blue+vec3(.26,.22,.16)*pow(max(dot(d,sun),0.),15.)
          +smoothstep(.59,.86,cloud)*.22*smoothstep(.03,.24,z);
}
float stripe(float a,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(a));}
void main(){
    vec3 view=P-eye;
    vec3 d=normalize(view), n=normalize(N);
    vec3 col=C;
    float dist=length(view);
    if(K==10.) {
        frag=vec4(sky(d),1);return;
    }
    bool bay=rest>0.&&P.x>14.6&&P.x<26.5;      // a lay-by behind the crash barrier
    if(rest>0.&&(K==12.&&P.x>13.4||K==13.&&P.x>6.)&&P.x<(rest>1.5?46.:33.)&&abs(P.y)<75.) discard;
    if(K==11.) {
        float x=abs(P.x+4.0)-4.0;
        float y=P.y+travel;
        vec2 uv=vec2(x,y);
        float rough=noise2(uv*vec2(.085,.012));
        float patch=noise2(uv*.0035);
        float aa=clamp(fwidth(x)*.63,.012,.22);
        if((x< -2.35 || x>12.2) && !bay){
            col=mix(vec3(.33,.48,.17),vec3(.76,.79,.33),patch*.68+rough*.25);
            if(x>15.)col*=.72+.24*noise2(uv*.001);
            col*=1.+detail*exp(-dist*.02)*(.5*(noise2(uv*vec2(.21,.05))-.5));
        } else {
            if(bay) uv=vec2(x*1.7,y*.9);            // standing still: no streaks
            if(bay) rough=noise2(uv*.055);
            float line=max(stripe(x+1.85,.106,aa),stripe(x-9.25,.106,aa));
            float dash=abs(mod(y,18.)-9.);
            float fade=clamp(fwidth(y),.09,2.);
            line=max(line,max(stripe(x-1.85,.09,aa),stripe(x-5.55,.09,aa))*stripe(dash,3.,fade));
            if(bay&&rest>1.5) line=0.;              // the forecourt of a filling station
            else if(bay) line=max(stripe(P.x-18.7,.07,aa),stripe(mod(P.y+3.1,6.2)-3.1,.07,clamp(fwidth(y),.02,.5))*step(18.7,P.x)*step(P.x,21.4));
            float track=abs(abs(mod(x+1.85,3.7)-1.85)-.77);
            float asphalt=.29+.12*rough+.065*patch-.028*exp(-track*track*6.);
            asphalt+=.16*pow(1.-abs(d.z),8.);
            // Finer surface from the holiday episode on: chippings, mended seams, oil in the middle of the lane.
            float close=detail*exp(-dist*.055);
            asphalt+=close*(.075*(noise2(uv*(bay?vec2(.31,.29):vec2(.31,.045)))-.5)+.05*(noise2(uv*(bay?vec2(.9,.85):vec2(.9,.12)))-.5));
            asphalt-=detail*(.03*exp(-pow((mod(x+1.85,3.7)-1.85)*2.6,2.))+.05*stripe(mod(x+1.62,3.7),.012,aa)*exp(-dist*.02));
            col=mix(vec3(asphalt)*vec3(.94,.965,1.),vec3(.99,.985,.939),line);
            float shadow=1.;
            for(int i=0;i<16;i++){
                vec2 q=P.xy-cars[i].xy;
                if(abs(q.y)<3.5 && abs(q.x)<2.7){
                    vec2 a=max(abs(q-vec2(.48,-.48))-vec2(.71,1.77),vec2(0));
                    vec2 b=max(abs(q)-vec2(.69,1.72),vec2(0));
                    shadow=min(shadow,(.56+.44*smoothstep(.18,.48,length(a)))*(.36+.64*smoothstep(.05,.65,length(b))));
                }
            }
            col*=shadow;
        }
    } else if(K==12.){
        col*=.78+.32*max(0.,dot(n,sun))+.1*max(0.,n.z);
    } else if(K==13.){
        vec2 p=vec2(P.x+P.y+travel,P.z);
        col*=.64+.44*max(0.,dot(n,sun))+.26*noise2(p*.019);
        // Leaves: a finer pattern, darker towards the trunk and warm where the sun comes through.
        float leaf=noise2(p*.061)*.6+noise2(p*.15+.3)*.4-.5;
        col*=1.+detail*(.62*leaf*exp(-dist*.012)+.10*smoothstep(1.,9.,P.z)-.07);
        col+=detail*vec3(.045,.05,.0)*smoothstep(.1,.35,leaf)*max(0.,dot(n,sun));
    } else {
        vec3 refl=reflect(d,n);
        float facing=clamp(-dot(d,n),0.,1.);
        float fres=pow(1.-facing,3.);
        vec3 env=mix(vec3(.27,.29,.32),sky(refl),smoothstep(-.02,.08,refl.z));
        float h=.17+.06*sin(refl.y*42.+P.y+clock*5.)+.025*sin(refl.y*130.);
        env=mix(env,vec3(.12,.2,.16),smoothstep(.0,.04,refl.z)*(1.-smoothstep(h,h+.025,refl.z))*abs(refl.x));
        if(UV.z>=0.){
            vec4 tex=texture(maps,UV);
            if(tex.a<.32)discard;
            col=tex.rgb;
        }
        float gloss=pow(max(0.,dot(refl,sun)),100.);
        float diffuse=.57+.21*n.z+.38*max(0.,dot(n,sun));
        if(K==2.) col=paint;
        col*=vec3(.88,.947,1.)*diffuse+vec3(.14,.08,.025)*max(0.,dot(n,sun));
        if(K==2.)col=col*.93+env*(.15+.18*fres)+.52*gloss;
        if(K==3.)col=vec3(.028,.052,.084)+env*(.36+.44*fres)+.64*gloss;
        if(K==4.)col=vec3(.68,.015,.037)*(.67+.34*n.z)+env*.14+gloss;
        if(K==5.)col=env*.83+C*.32+gloss;
        if(K==8.)col=col*.95+env*(.13+.2*fres)+.55*gloss;
        if(K==9.)col=col*.7+env*.36+.6*gloss;
        if(K==6.)col=col*.86+env*.21+gloss;
        if(K>13.5){
            // Second-generation materials: clear coat, smoked glass, lamps behind clear covers, alloy, lit signs.
            vec3 base=UV.z>=0.?texture(maps,UV).rgb:C;
            float edge=pow(1.-facing,5.), lit=max(0.,dot(n,sun));
            float skyward=smoothstep(-.35,.9,n.z);
            float spot=pow(max(0.,dot(refl,sun)),420.), bloom=pow(max(0.,dot(refl,sun)),26.);
            if(K==19.)base*=paint/.93;
            if(K==14.||K==19.){
                vec3 deep=base*mix(1.06,.62,pow(1.-facing,2.));
                deep=mix(deep*deep*1.15,deep,.42+.58*skyward);
                col=deep*(.44+.3*skyward+.46*lit)+env*(.085+.62*edge)+vec3(1.,.95,.86)*(1.5*spot+.17*bloom);
            }
            if(K==15.)col=vec3(.012,.018,.024)+env*vec3(.86,.93,1.)*(.17+.7*edge)+1.3*spot+.12*bloom;
            if(K==16.){
                vec3 cup=mix(base*base,base,.45);
                col=cup*(.42+.3*skyward+.3*lit)+env*(.1+.55*edge)+.9*spot+.22*bloom;
            }
            if(K==17.)col=base*base*(.4+.25*skyward+.45*lit)+env*(.16+.4*edge)+.8*spot+.2*bloom;
            if(K==18.)col=base*(.86+.14*lit);
            if(K==21.)col=base*vec3(.60,.66,.72)+env*(.10+.5*edge)+.5*spot;
            if(K>21.5&&K<23.5){
                if(alarm<.5)discard;
                if(K==22.)col=base*mix(.5,1.35,step(.16,fract(clock*1.35)))+env*.03;
                else col=mix(base*.35+env*.2,vec3(.35,.62,1.35),step(.5,fract(clock*2.6))*step(.3,C.b));
            }
            if(K==24.)col=base*(.60+.24*skyward+.42*max(0.,dot(n,normalize(vec3(-.35,-.7,.62)))));
            if(K==20.)col=base*(.5+.28*skyward+.5*lit)+vec3(.05,.035,.02)*edge;
        }
        col*=.73+.27*smoothstep(.02,.42,P.z);
    }
    if(silhouette==1)col=vec3(.024,.037,.057)+.035*col;
    float fog=1.-exp(-.00195*max(dist-15.,0.));
    float solid=1.;
    if(K==25.){                         // clear glass: only what it reflects
        float edge=pow(1.-clamp(abs(dot(d,n)),0.,1.),4.);
        vec3 r=reflect(d,n);
        col=mix(vec3(.10,.13,.12),sky(vec3(r.xy,abs(r.z))),.45+.55*edge);
        solid=.075+.6*edge;
    }
    frag=vec4(mix(col,haze,fog),solid);
}

#include "App/Movement.hpp"
#include <cstdio>
#include <cstdlib>

using kix::Movement;
static void check(bool pass,const char* what) {
    if(!pass){std::fprintf(stderr,"Movement: %s\n",what);std::exit(1);}
}

static double trip(int hz,int direction,bool startQuick){
    Movement m;
    double path=0,prev=0;
    const double ratio=direction==1?1.:direction<0?.83:.9;
    for(int i=0;i<4*hz;i++){
        bool fast=i<hz?startQuick:i<3*hz;
        double v=m.stride(1./hz,direction,!direction,fast);
        check(v>0 && v<=Movement::jog*ratio+1e-9,"exceeded peak speed");
        if(i>0 && i<3*hz)check(v>=prev-1e-9,"acceleration dipped");
        if(i>3*hz)check(v<=prev+1e-9,"deceleration reversed");
        if(i==0)check(v<.70*ratio,"abrupt first step");
        if(!startQuick && i==hz)check(v<2.25*ratio,"abrupt Shift transition");
        if(i==2*hz)check(v>3.56*ratio,"jog did not settle");
        path+=v/hz;
        prev=v;
    }
    check(m.stride(1./hz,0,0,true)==0 && m.base==0 && m.boost==0,"drift after release");
    return path;
}
int main(){
    for(int dir:{-1,0,1})for(bool fast:{true,false}){
        double expected=trip(60,dir,fast);
        for(int hz:{30,48,50,59,72,80,90,120,144,165,240})
            check(std::abs(trip(hz,dir,fast)-expected)<1e-10,"refresh rate changed travel");
    }
    check(Movement::drag>0 && Movement::drag*500<.46 && Movement::pad*500<.42 &&
          Movement::vertical>0 && Movement::vertical<1,"camera gain");
    Movement m;
    check(m.stride(0,1,0,true)==0 && m.stride(-1,1,0,false)==0,"invalid delta moved player");
    std::puts("Movement: walk, jog, strafe and reverse agree at 12 refresh rates.");
}

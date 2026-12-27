#!/usr/bin/env python3
"""Run python3 -B Tests/Runways.py [Assets/Cooked] after cooking the scene.

Drive the application's Traffic.hpp over a whole cycle. The input is the
cooked mesh, including tyre edges. No Blender, Metal or image masks are
needed. The temporary C++20 executable also does the point-in-triangle tests.
"""
import json
import mmap
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

CHECK = r"""
#include "World/Traffic.hpp"
#include <cstdio>
#include <exception>
#include <iostream>
#include <vector>
using T = kix::Traffic;
struct Point { double x,y; };
struct Triangle {
    Point a,b,c;
    bool contains(Point p) const {
        auto cross=[p](Point v, Point w) {
            return (w.x-v.x)*(p.y-v.y)-(w.y-v.y)*(p.x-v.x);
        };
        double u=cross(a,b),v=cross(b,c),w=cross(c,a);
        return std::min({u,v,w})>=-1e-7 || std::max({u,v,w})<=1e-7;
    }
};
struct Tyre { double side,forward; size_t triangle=0; };

int main(int argc,char**) try {
    if(argc>1){
        std::printf("%.12g\n",T::ground);
        for(auto flight:T::flights)std::cout<<flight<<'\n';
        return 0;
    }
    std::vector<Triangle> deck[2];
    for(auto& strip:deck){
        size_t n;
        if(!(std::cin>>n)||!n)return 2;
        strip.resize(n);
        for(auto& t:strip)for(auto q:{&t.a,&t.b,&t.c})
            if(!(std::cin>>q->x>>q->y))return 2;
    }
    constexpr int hz=120;
    T replay;
    replay.ready=true;
    int total=0;
    for(int i=0;i<int(T::count);++i){
        auto& j=replay.jets[i];
        size_t n;
        if(!(std::cin>>j.length>>j.span>>j.main>>j.wheelbase>>j.track
                    >>j.wheel>>j.rear>>j.maxPitch>>n)||!n)return 2;
        j.maxPitch*=T::rad;
        std::vector<Tyre> tyres(n);
        for(auto& t:tyres)if(!(std::cin>>t.side>>t.forward))return 2;
        const auto& strip=deck[T::landing(i)];
        const auto flight=T::flights[i];
        int frames=0,turns=0,samples=0,parallel=0,roll=0;
        const bool arrival=T::landing(i);
        const double y=arrival?T::runwayB:T::runwayA,lane=arrival?T::parallelB:T::parallelA;
        const double link=arrival?T::linkB:T::linkA;
        double closest=1e9;
        for(int k=0;k<std::lround(T::loop*hz);++k){
            auto m=replay.sample(i,double(k)/hz);
            if(!std::isfinite(m.x+m.y+m.z+m.heading+m.pitch+m.agl+m.retract)||m.agl<0){
                std::cerr<<flight<<" invalid motion at tick "<<k<<"\n";return 1;
            }
            if(!m.visible||m.agl>1e-8)continue;
            ++frames;
            if(m.heading>.01 && m.heading<T::pi-.01)++turns;
            // A broad slab alone cannot catch a displaced centreline.
            if(m.heading<1.e-7){
                if(std::abs(m.y-y)>.0001){std::cerr<<flight<<" missed runway axis\n";return 1;}
                ++roll;
            }else if(m.heading>T::pi-1.e-7){
                if(std::abs(m.y-lane)>.0001){std::cerr<<flight<<" missed parallel axis\n";return 1;}
                ++parallel;
            }
            if(std::abs(m.y-(y+lane)*.5)<1.)closest=std::min(closest,std::abs(m.x-link));
            const double c=std::cos(m.pitch),s=std::sin(m.pitch);
            double contact=m.z-j.rear*s-j.wheel*(1.-c);
            if(std::abs(contact-T::ground)>.0003||m.retract!=0){
                std::cerr<<flight<<" invalid tyre height at tick "<<k<<": "<<contact<<"\n";return 1;
            }
            const double u=std::cos(m.heading),v=std::sin(m.heading);
            int supported=0;
            for(auto& t:tyres){
                // Nose-up rotation unloads the forward axles. The back
                // tyre stays tangent to the pavement as its centre rotates.
                if(m.pitch>0 && t.forward> -j.rear+.0001)continue;
                double f=t.forward*c-j.wheel*s;
                Point p{m.x+f*u-t.side*v,m.y+f*v+t.side*u};
                // Most contacts stay on the same large triangle for many ticks.
                if(!strip[t.triangle].contains(p)){
                    size_t a=0;
                    while(a<strip.size()&&!strip[a].contains(p))++a;
                    if(a==strip.size()){
                        std::cerr<<flight<<" off pavement at tick "<<k<<" ("
                                 <<p.x<<", "<<p.y<<"), tyre "<<t.side<<", "<<t.forward<<"\n";
                        return 1;
                    }
                    t.triangle=a;
                }
                ++supported;
            }
            if(!supported){std::cerr<<flight<<" missing rear contact at tick "<<k<<"\n";return 1;}
            samples+=supported;
        }
        if(!turns||!roll||!parallel||closest>.0001){std::cerr<<flight<<" incomplete ground path\n";return 1;}
        total+=samples;
        std::cout<<flight<<" "<<(T::landing(i)?'B':'A')<<" "<<frames
                 <<" ground frames, "<<samples<<" tyre-edge samples\n";
    }
    std::cout<<T::count<<" flights x "<<T::loop<<" seconds @ "<<hz<<" Hz, "<<total<<" checks, no misses\n";
    return 0;
} catch(const std::exception& e) {
    std::cerr<<"Runway check failed: "<<e.what()<<'\n';
    return 2;
} catch(...) {
    std::cerr<<"Runway check failed: unknown exception\n";
    return 2;
}
"""


def check(directory, exe):
    ground, *flights = subprocess.check_output([exe, '--list'], text=True).splitlines()
    ground = float(ground)
    scene = json.loads((directory / 'KIX.json').read_text())
    if sorted(flights) != sorted(scene['traffic']):
        raise ValueError('Cooked traffic differs from Traffic.hpp')
    vertex = struct.Struct('<3f12x')
    index_start = scene['vertices'] * vertex.size

    def faces(name):
        for g in scene['surfaces']:
            if g['name'] != name or g['glass']:
                continue
            start = index_start + g['first'] * 4
            for a, b, c, _ in g['instances']:
                for ids in struct.iter_unpack('<3I', mesh[start:start + g['count'] * 4]):
                    points = [vertex.unpack_from(mesh, i * vertex.size) for i in ids]
                    yield [(x + a, y + b, z + c) for x, y, z in points]

    rows = []
    with (directory / 'KIX.mesh').open('rb') as file, mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as mesh:
        if scene['version'] != 1 or len(mesh) != index_start + 4 * scene['indices']:
            raise ValueError('Unexpected KIX.mesh layout')
        for runway in 'AB':
            # The 0.3 mm height tolerance excludes paint, lights and shoulders.
            deck = []
            for triangle in faces(f'island.field.{runway}.strip'):
                if not all(abs(y - ground) < .0003 for _, y, _ in triangle):
                    continue
                (x, _, z), (u, _, v), (a, _, b) = triangle
                if abs((u-x)*(b-z) - (a-x)*(v-z)) < 1e-9:
                    raise ValueError(f'{runway} has a degenerate pavement triangle')
                deck.append([x, -z, u, -v, a, -b])
            if not deck:
                raise ValueError(f'{runway} has no pavement at {ground} m')
            rows.extend([[len(deck)], *deck])
        for flight in flights:
            spec = scene['traffic'][flight]
            contacts = []
            # Local GLB X is lateral, Z is forward. Use both edges of each
            # physical tyre, including all intermediate axles on wide-bodies.
            for leg in ('gearL', 'gearR', 'gearN'):
                pts = {(x, z) for f in faces(f'traffic.{flight}.{leg}')
                       for x, y, z in f if abs(y) < .0001}
                if not pts:
                    raise ValueError(f'{flight} missing contact mesh for {leg}')
                front = spec['wheelbase'] if leg == 'gearN' else -spec['rearAxle']
                side = {'gearL': .5, 'gearR': -.5, 'gearN': 0}[leg] * spec['track']
                xs = [x for x, _ in pts]
                if (abs(min(z for _, z in pts) - front) > .0001 or
                        abs((min(xs) + max(xs)) / 2 - side) > .0001):
                    raise ValueError(f'{flight} axle mismatch on {leg}')
                contacts.extend(sorted(pts))
            values = [spec[k] for k in ('length', 'span', 'main', 'wheelbase', 'track',
                                        'radius', 'rearAxle', 'groundPitch')]
            rows.extend([[*values, len(contacts)], *contacts])
    data = '\n'.join(' '.join(map(str, row)) for row in rows)
    return subprocess.run([exe], input=data, text=True).returncode


if __name__ == '__main__':
    cooked = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'Assets/Cooked'
    with tempfile.TemporaryDirectory(prefix='kix-runways-') as tmp:
        binary = Path(tmp) / 'check'
        subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-I', ROOT / 'Source',
                        '-x', 'c++', '-', '-o', binary], input=CHECK, text=True, check=True)
        sys.exit(check(cooked, binary))

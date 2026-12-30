// The quick drawer of lite/quick.py: one ray a pixel, a few for shade, the sheets as the game wears them. From the Ayleid kit. The Embree 4 calls it needs are
// declared here, so that the runtime alone (it comes with embreex) is enough.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <omp.h>
using std::vector;
using std::min;
using std::max;
using byte = unsigned char;
struct V {
    float x,y,z;
    V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
    V operator*(V b) const {return {x*b.x,y*b.y,z*b.z};}
    V operator*(float b) const {return {x*b,y*b,z*b};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V a){return a*(1/sqrtf(max(dot(a,a),1e-25f)));}
float sat(float a){return std::clamp(a,0.f,1.f);}
V mix(V a,V b,float t){return a+(b-a)*t;}
const V up{0,0,1},white{1,1,1};
struct alignas(16) Ray {
    V o;float near;
    V d;float time;
    float far; unsigned mask,id,flags;
    V g;float u,v;unsigned prim,geom,inst[16];
};
extern "C" {
void *rtcNewDevice(const char*);
int rtcGetDeviceError(void*);
void *rtcNewScene(void*);
void *rtcNewGeometry(void*,int);
void *rtcSetNewGeometryBuffer(void*,int,unsigned,int,size_t,size_t);
void rtcCommitGeometry(void*);
unsigned rtcAttachGeometry(void*,void*);
void rtcReleaseGeometry(void*);
void rtcReleaseScene(void*);
void rtcCommitScene(void*);
void rtcIntersect1(void*,Ray*,void*);
}
static void *device,*scene;
static byte *lut;
static float linear[256];
extern "C" void setup(int threads,byte *table){
    omp_set_num_threads(threads);
    if(device){lut=table;return;}
    char config[32];
    snprintf(config,sizeof(config),"threads=%d",threads);
    device=rtcNewDevice(config);scene=rtcNewScene(device);lut=table;
    for(int i=0;i<256;i++){
        float a=i/255.f;
        linear[i]=a<.04045f?a/12.92f:powf((a+.055f)/1.055f,2.4f);
    }
}
struct Mat {
    V color;
    float gloss,spec,power,cut,both,water,pane;
    int w,h;
    byte *diff,*norm,*glow;
    float *fire; int additive;
    bool metal;
    V low,mid,high;
    int mip,levels;
};
struct Vertex{V p,n,c; float u,v;};
struct Tri{Vertex q[3];int mat;float density;};
static float footprint;
vector<Tri> tris;
vector<Mat> mats;
vector<vector<byte>> pyramid;
extern "C" void clear(){tris.clear();mats.clear();pyramid.clear();rtcReleaseScene(scene);scene=rtcNewScene(device);}
extern "C" int material(float *p,int w,int h,byte *d,byte *n,byte *g){
    mats.push_back({{p[0],p[1],p[2]},p[3],p[4],p[5],p[6],p[7],p[8],p[9],w,h,d,n,g});
    return mats.size()-1;
}
extern "C" void mirror(int i,V *ramp){
    Mat &m=mats[i];
    m.metal=true;m.low=ramp[0];m.mid=ramp[1];m.high=ramp[2];
}
extern "C" void flame(int i,float *a,int t){mats[i].fire=a;mats[i].additive=t;}
extern "C" void mesh(Vertex *v,int n,int m){
    for(int i=0;i<n;i++,v+=3){
        V normal=cross(v[1].p-v[0].p,v[2].p-v[0].p);
        float area=sqrtf(dot(normal,normal));
        float uv=fabsf((v[1].u-v[0].u)*(v[2].v-v[0].v)-(v[1].v-v[0].v)*(v[2].u-v[0].u));
        float density=sqrtf(uv*mats[m].w*mats[m].h/max(area,1.e-16f));
        tris.push_back({v[0],v[1],v[2],m,density});
    }
}
// Alpha in the normal sheet is the specular strength, never premultiply it.
byte *reduceMap(byte *src,int w,int h){
    if(!src)return nullptr;
    pyramid.emplace_back(w*h);
    auto dest=pyramid.back().data();
    for(int y=0;y<h;y+=2)for(int x=0;x<w;x+=2){
        byte *p=src+4*(y*w+x);
        for(int k=0;k<4;k++,p++)
            *dest++=(p[0]+p[4]+p[4*w]+p[4*w+4]+2)/4;
    }
    return pyramid.back().data();
}
extern "C" int build(){
    size_t originals=mats.size();
    for(size_t i=0;i<originals;i++){
        Mat m=mats[i];
        if(!m.diff)continue;
        mats[i].mip=mats.size();
        for(int level=1;level<=5&&m.w%2==0&&m.h%2==0;level++){
            m.diff=reduceMap(m.diff,m.w,m.h);
            m.norm=reduceMap(m.norm,m.w,m.h);
            m.glow=reduceMap(m.glow,m.w,m.h);
            m.w/=2;m.h/=2;
            mats.push_back(m);
        }
        mats[i].levels=mats.size()-mats[i].mip;
    }
    void *g=rtcNewGeometry(device,0);
    size_t n=tris.size()*3;
    auto p=(V*)rtcSetNewGeometryBuffer(g,1,0,0x9003,sizeof(V),n);
    auto f=(unsigned*)rtcSetNewGeometryBuffer(g,0,0,0x5003,12,n/3);
    if(!p||!f)return -1;
    for(size_t i=0;i<n;i++){p[i]=tris[i/3].q[i%3].p;f[i]=i;}
    rtcCommitGeometry(g);rtcAttachGeometry(scene,g);rtcReleaseGeometry(g);
    rtcCommitScene(scene);return rtcGetDeviceError(device);
}
struct Tex {
    int i,j,k,l;
    float x,y;
    Tex(const Mat &m,const Ray &r){
        auto q=tris[r.prim].q;
        float a=1-r.u-r.v;
        float u=(q[0].u*a+q[1].u*r.u+q[2].u*r.v)*m.w-.5f;
        float v=(q[0].v*a+q[1].v*r.u+q[2].v*r.v)*m.h-.5f;
        int s=floorf(u),t=floorf(v); x=u-s;y=v-t;
        s=(s%m.w+m.w)%m.w;t=(t%m.h+m.h)%m.h;
        int b=(s+1)%m.w,c=(t+1)%m.h;
        i=(s+t*m.w)*4;j=(b+t*m.w)*4;k=(s+c*m.w)*4;l=(b+c*m.w)*4;
    }
    float alpha(byte *d) const {
        return ((d[i+3]*(1-x)+d[j+3]*x)*(1-y)+(d[k+3]*(1-x)+d[l+3]*x)*y)/255.f;
    }
    V sample(byte *d,bool normal=false) const {
        auto read=[=](int n)->V{
            byte *p=d+n;
            if(normal)return V{float(p[0]),float(p[1]),float(p[2])}*(2.f/255)-white;
            return {linear[p[0]],linear[p[1]],linear[p[2]]};
        };
        return mix(mix(read(i),read(j),x),mix(read(k),read(l),x),y);
    }
};
struct World{V sun,power,low,mid,high;float stop,top,inside;V ambient;float gleam;};      // inside: the sun is out and the walls shut most of the sky off. ambient: what reaches every face, unshadowed; gleam: how much of it shines on a gloss
struct Lamp{V p,c;float shadow,beam,size;V axis;float face;};                  // face: a flat light, brightest straight before it
static World sky;
static Lamp *lights;
static int count,ao;
static thread_local unsigned seed;
float randf(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed*2.3283064e-10f;}
V jitter(){return V{randf()-.5f,randf()-.5f,randf()-.5f}*2;}
V background(float z){
    return (z<sky.stop?mix(sky.low,sky.mid,sat(z/sky.stop)):
        mix(sky.mid,sky.high,sat((z-sky.stop)/max(.01f,sky.top-sky.stop))));
}
bool intersect(Ray &r,bool shadow,V *fire=nullptr){
    float limit=r.far;
    for(int iter=0;iter<64;iter++){
        r.geom=~0u;r.inst[0]=~0u;r.far=limit;
        rtcIntersect1(scene,&r,nullptr);
        if(r.geom==~0u)return false;
        auto &m=mats[tris[r.prim].mat];
        if(m.additive){
            if(fire){
                float *p=m.fire+Tex(m,r).i;
                *fire=*fire+V{p[0],p[1],p[2]}*m.power;
            }
        }else if(!(shadow&&(m.pane||m.water||m.fire))&&(m.both||dot(r.g,r.d)<0)
                 &&(!m.cut||Tex(m,r).alpha(m.diff)>(shadow?randf():.45f)))return true;
        r.near=r.far+max(.000015f,r.far*.0000004f);
        if(r.near>=limit)return false;
    }
    return false;
}
bool blocked(V p,V d,float far){
    Ray r{p,.0001f,d,0,far,~0u};
    return intersect(r,true);
}
// GGX distribution and height-correlated Smith masking. The scene supplies
// irradiance divided by pi, hence the pi cancels in this BRDF.
float fifth(float x){float a=x*x;return a*a*x;}
float ggx(V n,V v,V light,float rough,float f0,bool conductor){
    float nv=sat(dot(n,v)),nl=sat(dot(n,light));
    if(nv<=0||nl<=0)return 0;
    V h=unit(v+light);
    float nh=sat(dot(h,n)),vh=sat(dot(v,h));
    float a2=rough*rough*rough*rough;
    float k=1+(a2-1)*nh*nh;
    float mask=nl*sqrtf(nv*nv*(1-a2)+a2)+nv*sqrtf(nl*nl*(1-a2)+a2);
    float fresnel=conductor?f0:f0+(1-f0)*fifth(1-vh);
    return fresnel*a2/(2*k*k*max(mask,1.e-6f));
}
V limitEnergy(V col,float peak){
    return col*min(1.f,peak/max(.0001f,max({col.x,col.y,col.z})));
}
// A first diffuse bounce. Use the actual occluder's map, vertex tint,
// sky-facing normal and shadow. Limit outliers from small bright emitters.
V bounce(const Ray &r){
    auto &t=tris[r.prim];
    auto &m=mats[t.mat];
    if(m.water)return {};
    V g=unit(r.g);
    if(dot(g,r.d)>0)g=g*(-1);
    auto q=t.q;
    V color=q[0].c*(1-r.u-r.v)+q[1].c*r.u+q[2].c*r.v;
    V emission{};
    if(m.diff){
        Tex uv(m,r);
        color=color*uv.sample(m.diff);
        if(m.glow)emission=uv.sample(m.glow)*m.power;
    }else color=color*m.color;
    V pos=r.o+r.d*r.far+g*.0004f;
    V lit=sky.ambient*(fabsf(g.x)+fabsf(g.y)+fabsf(g.z))+background(.53f)*(sky.inside?.4f:.48f+.30f*g.z);
    float lam=sat(dot(g,sky.sun));
    if(!sky.inside&&lam>0&&!blocked(pos,sky.sun,200))lit=lit+sky.power*lam;
    // Of the lamps, the one that lights this spot most.
    float strongest=0;
    V delta{},candidate{};
    for(int i=0;i<count;i++){
        Lamp &l=lights[i];
        V d=l.p-pos;
        float r2=max(dot(d,d),l.size*l.size);
        float lam=dot(g,d)/sqrtf(r2);
        if(lam<=0||l.beam||(l.face&&dot(d,l.axis)>=0))continue;
        V c=l.c*(lam/r2);
        float power=c.x+c.y+c.z;
        if(power>strongest){strongest=power;candidate=c;delta=d;}
    }
    if(strongest>.02f&&!blocked(pos,delta,.999f))lit=lit+candidate;
    return limitEnergy(lit*color+emission,.9f);
}
struct Pixel{V direct,ambient,normal;float depth;V access,sunlight;float visible;};
Pixel trace(V eye,V d,int level){
    Ray r{eye,level?.001f:.05f,d,0,3000,~0u};
    V glow{};
    if(!intersect(r,false,&glow))return {glow+background(d.z),{},{},3000,white};
    auto &t=tris[r.prim];
    V p=eye+d*r.far,g=unit(r.g);
    // Choose the mip from projected texel area. Full source map at close range.
    const Mat &sheet=mats[t.mat];
    int mip=0;
    if(sheet.levels){
        float texels=t.density*footprint*r.far/sqrtf(max(.13f,fabsf(dot(g,d))));
        mip=std::clamp(int(log2f(max(1.f,texels))+.12f),0,sheet.levels);
    }
    const Mat &m=mip?mats[sheet.mip+mip-1]:sheet;
    bool back=dot(g,d)>0;
    if(back)g=g*(-1);
    if(m.water){
        if(level)return {{.01,.015,.012},{},g,r.far,white};
        float a=p.x*8+p.y*22+2*sinf(p.x*4-p.y*7);
        float b=p.x*11-p.y*19+3*sinf(p.y*8+p.x*2);
        V n=unit(g+V{.01f*(cosf(a)+cosf(b)),.024f*(cosf(a)-cosf(b)),0}*(sky.inside?.67f:1.f));
        V reflected=d-n*(2*dot(d,n));
        auto refl=trace(p+g*.002f,reflected,1),below=trace(p,d,1);
        float f=.0201f+.9799f*powf(1-sat(-dot(n,d)),5);
        V tint=sky.inside?V{.30,.42,.40}:V{.10,.15,.12};
        return {mix((below.direct+below.ambient*.75f)*tint,(refl.direct+refl.ambient*.8f)*.8f,f),{},g,r.far,white};
    }
    auto &a=t.q[0],&b=t.q[1],&c=t.q[2];
    auto blend=[&](V x,V y,V z){return x+(y-x)*r.u+(z-x)*r.v;};
    V n=unit(blend(a.n,b.n,c.n));
    if(back)n=n*(-1);
    if(m.cut||dot(n,n)<.5f)n=g;
    V round=n;                          // before the sheet's own relief: soft light is gathered about it, so that no facet shows
    V base=blend(a.c,b.c,c.c);
    float rough=std::clamp(1.05f-.13f*log2f(max(2.f,m.gloss)),.12f,.95f);
    float shine=.2f;
    if(m.diff){
        Tex uv(m,r);
        base=base*uv.sample(m.diff);
        if(m.glow)glow=glow+uv.sample(m.glow)*m.power;
        if(m.norm){
            V h=uv.sample(m.norm,true);
            float det=(b.u-a.u)*(c.v-a.v)-(c.u-a.u)*(b.v-a.v);
            V tangent=((b.p-a.p)*(c.v-a.v)-(c.p-a.p)*(b.v-a.v))*(det<0?-1.f:1.f);
            tangent=unit(tangent-n*dot(n,tangent));
            V bitangent=cross(n,tangent)*(det<0?-1.f:1.f);
            if(fabsf(det)>1e-10f)n=unit(n*h.z+tangent*(back?-h.x:h.x)+bitangent*h.y);
            shine=uv.alpha(m.norm);
            if(!m.cut)rough=.95f+(.75f*rough-.95f)*shine;
        }
    }else{
        base=base*m.color;
        if(m.fire){
            float *heat=m.fire+Tex(m,r).i;
            glow=glow+V{heat[0],heat[1],heat[2]}*m.power;
        }
    }
    V origin=p+g*.00035f;
    V ambient{},sunlight{};
    float visible=0;
    V view=d*(-1),reflection=d-n*(2*dot(d,n));
    float f0=.08f*m.spec;
    if(m.metal){
        // Same normal-alpha scale, gloss conversion and three-stop cubemap
        // ramp as lite.show.Stage.metal.
        rough=powf(2.f/(m.gloss+2),.25f);
        f0=shine*8*m.spec/(m.gloss+2);
        V env=reflection.z<0?mix(m.mid,m.low,-reflection.z):mix(m.mid,m.high,reflection.z);
        glow=glow+env*shine;
    }else if(!m.cut){
        float grazing=fifth(1-sat(dot(n,view)));
        base=base*(1-f0-(1-rough)*grazing*(1-f0));
    }
    V fill=sky.ambient*(fabsf(n.x)+fabsf(n.y)+fabsf(n.z));
    if(sky.gleam>0&&!m.cut)for(V axis : {V{1,0,0},V{0,1,0},up}){
        V light=dot(n,axis)<0?axis*(-1):axis;
        glow=glow+sky.ambient*(sky.gleam*dot(n,light)*min(4.f,ggx(n,view,light,rough,f0,m.metal)));
    }
    if(sky.inside)ambient=background(.5f)*.4f;
    else{
        V roof=background(.55f)*.90f+background(.25f)*.10f;
        ambient=mix(roof*.31f+sky.power*(.09f*sky.sun.z),roof,sat(.52f+.48f*n.z));
        V sun=unit(sky.sun+jitter()*.005f);
        float nd=m.cut?.5f*fabsf(dot(n,sun)):sat(dot(n,sun));
        if(nd>0&&(m.cut||dot(g,sun)>0)){
            visible=!blocked(m.cut?p+sun*.001f:origin,sun,200);
            float spec=m.cut?0:ggx(n,view,sun,rough,f0,m.metal);
            sunlight=(base+white*min(10.f,spec))*sky.power*nd;
            if(level){glow=glow+sunlight*visible;sunlight={};}
        }
    }
    if(!m.cut&&!m.metal){
        float f=f0+(max(f0,1-rough)-f0)*fifth(1-sat(dot(n,view)));
        V reflected=reflection.z>0&&!sky.inside?background(reflection.z):ambient*.4f;
        // Indoors the reflection sees the hall. Trace the sharp component
        // of a wet surface once and retain the diffuse field on dry stone.
        if(!level && rough<.43f && dot(g,reflection)>.001f){
            Pixel q=trace(origin,reflection,1);
            if(q.depth<3000){
                float sharp=sat((.43f-rough)*4);
                reflected=mix(reflected,q.direct+q.ambient*.8f,sharp);
            }
        }
        glow=glow+mix(reflected,ambient,rough*rough)*(f*(1-.55f*rough));
    }
    for(int i=0;i<count;i++){
        Lamp l=lights[i];
        V delta=l.p-p;
        float r2=dot(delta,delta);
        float flux=max({l.c.x,l.c.y,l.c.z})/(r2+.001f);
        if(flux<.001f)continue;
        V dir=unit(delta);
        // A lamp behind the geometric face cannot light the mapped front,
        // even when the crystal's tangent normal turns towards the wick.
        if(!m.cut&&dot(g,dir)<=0)continue;
        float lam=m.cut?.5f*fabsf(dot(n,dir)):sat(dot(n,dir));
        float before=-dot(dir,l.axis);
        if(l.beam)lam*=sat((before-cosf(l.beam*.5f))/(1-cosf(l.beam*.5f))*2);
        if(l.face)lam*=sat(before);
        if(lam<=0)continue;
        if(l.shadow&&blocked(m.cut?p+dir*.001f:origin,delta,.999f))continue;
        // Convolve the mapped lobe with the angular size of the lamp.
        // The same normal, roughness and Fresnel response apply to all sources.
        float spread=l.size*l.size/max(l.size*l.size,r2);
        float width=min(1.f,sqrtf(rough*rough+.5f*sqrtf(spread)));
        float spec=m.cut?0:ggx(n,view,dir,width,f0,m.metal);
        glow=glow+(base+white*min(10.f,spec))*l.c*(lam/max(l.size*l.size,r2));
    }
    V access=ambient;
    if(!level&&ao>0){
        V irradiance{};
        V right=unit(cross(round,fabsf(round.z)<.95f?up:V{1,0,0})),top=cross(round,right);
        float phase=randf()*6.283185f;
        for(int j=0;j<ao;j++){
            float x=(randf()+j)/ao;
            float angle=phase+j*2.39996f;
            V dir=round*sqrtf(x)+(right*cosf(angle)+top*sinf(angle))*sqrtf(1-x);
            float under=dot(dir,g);
            if(under<0)dir=dir-g*(2*under);
            if(m.cut&&randf()<.5f)dir=dir*(-1);
            Ray ray{m.cut?p+dir*.001f:origin,.0003f,dir,0,70.f,~0u};
            irradiance=irradiance+(intersect(ray,true)?bounce(ray)*(sky.inside?1.25f:1.f):background(dir.z));
        }
        access=mix(ambient,irradiance*(1.f/ao),sky.inside?1.f:.78f);
    }
    access=access+fill;
    if(level)base=base*ambient;
    return {glow,base,g,r.far,access,sunlight,visible};
}
void display(V v,byte *out){
    auto coord=[](float a){return std::clamp((log2f(max(1e-6f,a))+14)*(63.f/22),0.f,62.999f);};
    float x=coord(v.x),y=coord(v.y),z=coord(v.z);
    int a=x,b=y,c=z;
    byte *q=lut+3*(4096*a+64*b+c);
    x-=a;y-=b;z-=c;
    for(int k=0;k<3;k++,q++){
        auto read=[=](int n){return q[n]+z*(q[n+3]-q[n]);};
        auto row=[=](int n){return read(n)+y*(read(n+192)-read(n));};
        out[k]=row(0)*(1-x)+row(12288)*x+.5f;
    }
}
struct Camera{V eye,aim;float lens,exposure;};
extern "C" void render(Camera *cam,World *world,Lamp *lamps,int len,int w,int h,int rays,byte *out){
    lights=lamps;count=len;sky=*world;ao=rays;
    V f=unit(cam->aim-cam->eye),right=unit(cross(f,up)),top=cross(right,f);
    float scale=36.f/(max(w,h)*cam->lens);
    footprint=scale;
    vector<Pixel> buf(w*h);
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;
        seed=(i+1u)*2654435761u;
        V d=unit(f+right*((x+.5f-w*.5f)*scale)+top*((h*.5f-y-.5f)*scale));
        buf[i]=trace(cam->eye,d,0);
    }
    // Only filter diffuse irradiance and sun visibility, preserving all of the source surface detail.
    #pragma omp parallel for
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;
        auto &p=buf[i];
        V sum=p.access;float wt=1,lit=p.visible,sw=1;
        if(ao&&p.depth<3000){
            for(int j=max(0,y-4);j<=min(h-1,y+4);j++)for(int k=max(0,x-4);k<=min(w-1,x+4);k++){
                auto &b=buf[j*w+k];
                float diff=(p.depth-b.depth)/(p.depth*scale*6+.003f);
                float factor=sat(dot(p.normal,b.normal));
                float weight=factor*factor/(1+diff*diff+.10f*((k-x)*(k-x)+(j-y)*(j-y)));
                sum=sum+b.access*weight;wt+=weight;
                if(p.sunlight.x>0&&b.sunlight.x>0){
                    float t=weight*factor*factor;
                    lit+=t*b.visible;sw+=t;
                }
            }
        }
        display((p.direct+p.ambient*(sum*(1.f/wt))+p.sunlight*(lit/sw))*cam->exposure,out+i*3);
    }
}

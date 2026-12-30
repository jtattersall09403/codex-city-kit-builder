// Local design renderer. Embree 4 C API subset for systems with only the runtime installed.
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
void rtcCommitScene(void*);
void rtcIntersect1(void*,Ray*,void*);
}
static void *device,*scene;
static byte *lut;
static float linear[256];
extern "C" void setup(int threads,byte *table){
    omp_set_num_threads(threads);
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
};
struct Vertex{V p,n,c; float u,v;};
struct Tri{Vertex q[3];int mat;};
vector<Tri> tris;
vector<Mat> mats;
extern "C" int material(float *p,int w,int h,byte *d,byte *n,byte *g){
    mats.push_back({{p[0],p[1],p[2]},p[3],p[4],p[5],p[6],p[7],p[8],p[9],w,h,d,n,g});
    return mats.size()-1;
}
extern "C" void flame(int i,float *a,int t){mats[i].fire=a;mats[i].additive=t;}
extern "C" void mesh(Vertex *v,int n,int m){
    for(int i=0;i<n;i++,v+=3) tris.push_back({v[0],v[1],v[2],m});
}
extern "C" int build(){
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
struct World{V sun,power,low,mid,high;float stop,sky,inside;V ambient;};
struct Lamp{V p,c;float shadow,beam,size;};
static World sky;
static Lamp *lights;
static int count,ao;
static thread_local unsigned seed;
float randf(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed*2.3283064e-10f;}
V jitter(){return V{randf()-.5f,randf()-.5f,randf()-.5f}*2;}
V background(float z){
    if(sky.inside)return {.02f,.03f,.04f};
    return (z<sky.stop?mix(sky.low,sky.mid,sat(z/sky.stop)):
        mix(sky.mid,sky.high,sat((z-sky.stop)/(.55f-sky.stop))))*sky.sky;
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
                 &&(!m.cut||Tex(m,r).alpha(m.diff)>.45f))return true;
        r.near=r.far+max(.000015f,r.far*.0000004f);
        if(r.near>=limit)return false;
    }
    return false;
}
bool blocked(V p,V d,float far){
    Ray r{p,.0001f,d,0,far,~0u};
    return intersect(r,true);
}
struct Pixel{V direct,ambient,normal;float depth,access; V sunlight; float visible;};
Pixel trace(V eye,V d,int level){
    Ray r{eye,level?.001f:.05f,d,0,3000,~0u};
    V glow{};
    if(!intersect(r,false,&glow))return {glow+background(d.z),{},{},3000,1};
    auto &t=tris[r.prim];
    auto &m=mats[t.mat];
    V p=eye+d*r.far,g=unit(r.g);
    bool back=dot(g,d)>0;
    if(back)g=g*(-1);
    if(m.water){
        if(level)return {{.01,.015,.012},{},g,r.far,1};
        float a=p.x*8+p.y*22+2*sinf(p.x*4-p.y*7);
        float b=p.x*11-p.y*19+3*sinf(p.y*8+p.x*2);
        V n=unit(g+V{.01f*(cosf(a)+cosf(b)),.024f*(cosf(a)-cosf(b)),0}*(sky.inside?.67f:1.f));
        V reflected=d-n*(2*dot(d,n));
        auto refl=trace(p+g*.002f,reflected,1),below=trace(p,d,1);
        float f=.0201f+.9799f*powf(1-sat(-dot(n,d)),5);
        V tint=sky.inside?V{.30,.42,.40}:V{.10,.15,.12};
        return {mix((below.direct+below.ambient*.75f)*tint,(refl.direct+refl.ambient*.8f)*.8f,f),{},g,r.far,1};
    }
    auto &a=t.q[0],&b=t.q[1],&c=t.q[2];
    auto blend=[&](V x,V y,V z){return x+(y-x)*r.u+(z-x)*r.v;};
    V n=unit(blend(a.n,b.n,c.n));
    if(back)n=n*(-1);
    if(m.cut||dot(n,n)<.5f)n=g;
    V base=blend(a.c,b.c,c.c);
    float rough=std::clamp(1.05f-.13f*log2f(max(2.f,m.gloss)),.12f,.95f);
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
            if(!m.cut)rough=.95f+(.75f*rough-.95f)*uv.alpha(m.norm);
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
    if(sky.inside){
        ambient=sky.ambient*(fabsf(n.x)+fabsf(n.y)+fabsf(n.z));
    }else{
        // Hemisphere irradiance and an approximate diffuse bounce from below.
        V roof=background(.55f)*.97f+background(.2f)*.03f;
        ambient=mix(roof*.31f+sky.power*(.09f*sky.sun.z),roof,sat(.52f+.48f*n.z));
        V sun=sky.sun+jitter()*.005f;
        float nd=m.cut?.5f*fabsf(dot(n,sun)):sat(dot(n,sun));
        if(nd>0&&(m.cut||dot(g,sun)>0)){
            visible=!blocked(m.cut?p+sun*.001f:origin,sun,200);
            float spec=0;
            if(!m.cut){
                float nh=sat(dot(n,unit(sun-d)));
                float a2=rough*rough*rough*rough;
                float k=1+(a2-1)*nh*nh;
                spec=min(.8f,.02f*m.spec*a2/(k*k*max(.18f,-dot(n,d))*max(.2f,nd)));
            }
            sunlight=(base+white*spec)*sky.power*nd;
            if(level||m.cut){glow=glow+sunlight*visible;sunlight={};}
        }
    }
    for(int i=0;i<count;i++){
        Lamp l=lights[i];
        V delta=l.p-p;
        float r2=dot(delta,delta);
        float flux=max({l.c.x,l.c.y,l.c.z})/(r2+.001f);
        if(flux<.001f)continue;
        V dir=unit(delta);
        float lam=m.cut?.5f*fabsf(dot(n,dir)):sat(dot(n,dir));
        if(l.beam)lam*=sat((dir.z-cosf(l.beam*.5f))/(1-cosf(l.beam*.5f))*2);
        if(lam<=0)continue;
        if(l.shadow&&blocked(origin,delta,.999f))continue;
        glow=glow+base*l.c*(lam/max(l.size*l.size,r2));
    }
    float access=1;
    if(!level&&ao>0&&!m.cut){
        V right=unit(cross(g,fabsf(g.z)<.95f?up:V{1,0,0})),top=cross(g,right);
        float phase=randf()*6.283185f;
        for(int j=0;j<ao;j++){
            float x=(randf()+j)/ao;
            float angle=phase+j*2.39996f;
            V dir=g*sqrtf(x)+(right*cosf(angle)+top*sinf(angle))*sqrtf(1-x);
            Ray ray{origin,.0003f,dir,0,sky.inside?1.6f:8.f,~0u};
            if(intersect(ray,true))access-=.86f/(ao*(1+ray.far*(sky.inside?2.f:.38f)));
        }
    }
    return {glow,ambient*base,g,r.far,access,sunlight,visible};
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
    vector<Pixel> buf(w*h);
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;
        seed=(i+1u)*2654435761u;
        V d=unit(f+right*((x+.5f-w*.5f)*scale)+top*((h*.5f-y-.5f)*scale));
        buf[i]=trace(cam->eye,d,0);
    }
    // Only filter visibility, preserving all of the source surface detail.
    #pragma omp parallel for
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;
        auto &p=buf[i];
        float sum=p.access,wt=1,lit=p.visible,sw=1;
        if(ao&&p.depth<3000){
            for(int j=max(0,y-4);j<=min(h-1,y+4);j++)for(int k=max(0,x-4);k<=min(w-1,x+4);k++){
                auto &b=buf[j*w+k];
                float diff=(p.depth-b.depth)/(p.depth*scale*6+.003f);
                float factor=sat(dot(p.normal,b.normal));
                float weight=factor*factor/(1+diff*diff+.10f*((k-x)*(k-x)+(j-y)*(j-y)));
                sum+=weight*b.access;wt+=weight;
                if(p.sunlight.x>0&&b.sunlight.x>0){
                    float t=weight*factor*factor;
                    lit+=t*b.visible;sw+=t;
                }
            }
        }
        display((p.direct+p.ambient*(sum/wt)+p.sunlight*(lit/sw))*cam->exposure,out+i*3);
    }
}

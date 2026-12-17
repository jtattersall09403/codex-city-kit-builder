// Independently refine the BC3 specular mask and tangent normal.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
struct V {
 float x,y,z;
 V operator+(V b) const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b) const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float b) const{return {x*b,y*b,z*b};}
 float dot(V b) const{return x*b.x+y*b.y+z*b.z;}
 float length() const{return dot(*this);}
};
V from(int x,int y,int z){return V{float(x),float(y),float(z)}-V{127.5f,127.5f,127.5f};}
V decode(uint16_t a){
 return from((a>>11)*255/31,((a>>5)&63)*255/63,(a&31)*255/31);
}
int encode(V a){
 auto pack=[](float x,int n){return std::clamp(int((x+127.5f)*(n/255.f)+.5f),0,n);};
 return pack(a.x,31)*2048+pack(a.y,63)*32+pack(a.z,31);
}
// In BC3, alpha carries the Skyrim specular mask. The six-value BC3
// palette reserves its final indices for black and white. A narrow range
// of polish levels can make better use of all eight interpolated values.
// Keep the previous block unless error improves for both common decode
// conventions. The RGB tangent-normal block stays independent.
struct AlphaError {
 int sum=0, rounded=0, worst=0;
 void add(int wanted,int value,int alternate){
  int e=wanted-value, f=wanted-alternate;
  sum+=e*e;rounded+=f*f;worst=std::max({worst,std::abs(e),std::abs(f)});
 }
};
static inline void specular(int stride,const uint8_t* src,uint8_t* block){
 int v[16],lo=255,hi=0;
 for(int j=0;j<16;j++){
  v[j]=src[4*(stride*(j/4)+j%4)+3];
  lo=std::min(lo,v[j]);hi=std::max(hi,v[j]);
 }
 if(hi==lo)return;
 uint64_t code=0;
 std::memcpy(&code,block,8);
 int a=block[0],b=block[1],n=a>b?7:5;
 AlphaError best;
 for(int j=0;j<16;j++){
  int i=(code>>(16+3*j))&7;
  int t=i==0?0:i==1?n:i-1;
  int y=n==5&&i>=6?(i==6?0:255)*n:(n-t)*a+t*b;
  best.add(v[j],y/n,(y+n/2)/n);
 }
 if(!best.sum||!best.rounded)return;
 for(int pass=0;pass<3&&lo<hi;pass++){
  int aa=0,bb=0,ab=0,ay=0,by=0;
  int span=hi-lo;
  uint64_t bits=uint64_t(hi)|(uint64_t(lo)<<8);
  AlphaError error;
  for(int j=0;j<16;j++){
   // Round to the closest interpolation point. DXT5 encodes both
   // endpoints first, then the six intermediate levels in order.
   int t=std::clamp(((hi-v[j])*7+span/2)/span,0,7),u=7-t;
   int k=!t?0:t==7?1:t+1;
   bits|=uint64_t(k)<<(16+3*j);
   int y=u*hi+t*lo;
   error.add(v[j],y/7,(y+3)/7);
   aa+=u*u;ab+=u*t;bb+=t*t;ay+=7*u*v[j];by+=7*t*v[j];
  }
  if(error.sum<best.sum&&error.rounded<=best.rounded&&error.worst<=best.worst){
   best=error;std::memcpy(block,&bits,8);
  }
  // Least squares update for the current assignment. Keep the authored
  // interval and explicit zeros, including saturated wet or dry masks.
  int det=aa*bb-ab*ab;
  if(!det||!best.sum||pass==2)break;
  int x=hi==255?255:std::clamp((bb*ay-ab*by+det/2)/det,0,hi);
  int y=lo==0?0:std::clamp((aa*by-ab*ay+det/2)/det,lo,255);
  if(x==hi&&y==lo)break;
  hi=x;lo=y;
 }
}

// A nearly flat normal can lie closer to an interpolated colour than
// any RGB565 endpoint. Search the cells around neutral XY, retaining
// full blue. Score both truncating and nearest interpolation.
struct Slope {
 int x,y,u,v;
 int score(int a,int b) const {
  // The extra green bit can follow small Y changes. Give it a vote
  // when the coarser red channel would otherwise dominate the fit.
  return (x-a)*(x-a)+(u-a)*(u-a)+2*((y-b)*(y-b)+(v-b)*(v-b));
 }
};
static inline void gentle(const V *n,uint8_t* block){
 uint32_t ends,idx;
 std::memcpy(&ends,block+8,4);std::memcpy(&idx,block+12,4);
 int a[16],b[16];
 for(int k=0;k<16;k++){a[k]=int(n[k].x+127.5f);b[k]=int(n[k].y+127.5f);}
 const int inf=1<<30;
 int best=inf,lo=inf,hi=inf,worstLo=inf,worstHi=inf;
 auto offer=[&](uint32_t pair,bool original){
  auto r=[](int v){return (v<<3)|(v>>2);};
  auto g=[](int v){return (v<<2)|(v>>4);};
  int x=r((pair>>11)&31),y=g((pair>>5)&63),u=r(pair>>27),v=g((pair>>21)&63);
  Slope p[4];
  for(int j=0;j<4;j++){
   int t=j==0?0:j==1?3:j-1;
   int h=(3-t)*x+t*u,w=(3-t)*y+t*v;
   p[j]={h/3,w/3,(h+1)/3,(w+1)/3};
  }
  int cost=0,down=0,nearest=0,peak=0,roundedPeak=0;
  uint32_t bits=0;
  for(int k=0;k<16;k++){
   int j=original?(idx>>(2*k))&3:0;
   int error=p[j].score(a[k],b[k]);
   if(!original)for(int m=1;m<4;m++){
    int q=p[m].score(a[k],b[k]);
    if(q<error){error=q;j=m;}
   }
   cost+=error;
   if(cost>=best)return;
   int dx=p[j].x-a[k],dy=p[j].y-b[k],du=p[j].u-a[k],dv=p[j].v-b[k];
   int d=dx*dx+dy*dy,e=du*du+dv*dv;
   peak=std::max(peak,d);roundedPeak=std::max(roundedPeak,e);
   if(peak>worstLo||roundedPeak>worstHi)return;
   down+=d;nearest+=e;
   bits|=uint32_t(j)<<(2*k);
  }
  if(original){lo=down;hi=nearest;worstLo=peak;worstHi=roundedPeak;}
  else {
   if(down>=lo||nearest>hi)return;
   std::memcpy(block+8,&pair,4);std::memcpy(block+12,&bits,4);
  }
  best=cost;
 };
 offer(ends,true);
 // At most 30 neighbouring endpoint pairs. The intermediate colours
 // land near (128,128), with both possible signs of the green slope.
 for(int r=16;r<=17;r++)for(int s=14;s<=15;s++)if(r-s<=2)
 for(int g=30;g<=33;g++)for(int h=30;h<=33;h++){
  if(std::max(g,h)<32&&std::min(g,h)<31)continue;
  if(std::min(g,h)>31&&std::max(g,h)>32)continue;
  offer((r*2048+g*32+31)|(uint32_t(s*2048+h*32+31)<<16),false);
 }
}

extern "C" void refine(int size,const uint8_t* image,uint8_t* blocks){
 for(int y=0;y<size;y+=4) for(int x=0;x<size;x+=4,blocks+=16){
  specular(size,image+4*(y*size+x),blocks);
  V n[16],sum={};
  for(int k=0;k<16;k++){
   auto src=image+4*((y+k/4)*size+x+k%4);
   n[k]=from(src[0],src[1],src[2]);sum=sum+n[k];
  }
  // Initialise the palette along the dominant XY slope. Give flat blocks a separate search.
  V mean=sum*(1.f/16);
  float xx=0,yy=0,xy=0;
  for(auto p:n){V d=p-mean;xx+=d.x*d.x;yy+=d.y*d.y;xy+=d.x*d.y;}
  if(xx+yy<400){
   if(xx+yy>0&&mean.z==127.5f&&std::abs(mean.x)<5&&std::abs(mean.y)<5)gentle(n,blocks);
   continue;
  }
  float d=xx-yy,e=std::sqrt(d*d+4*xy*xy);
  V axis=xx>yy?V{d+e,2*xy,0}:V{2*xy,e-d,0};
  V lo=n[0],hi=n[0];
  for(auto p:n){
   if(axis.dot(p)<axis.dot(lo))lo=p;
   if(axis.dot(p)>axis.dot(hi))hi=p;
  }
  uint32_t ends,idx;
  std::memcpy(&ends,blocks+8,4);
  std::memcpy(&idx,blocks+12,4);
  float best=1e20f;
  // Pass 0 scores the original encoder. Test alternative 565 endpoints and
  // reassign texels only if the block reduces squared normal-vector error.
  for(int pass=0;pass<5;pass++){
   if(pass){
    uint32_t a=encode(lo),b=encode(hi);
    auto pair=std::max(a,b)+(std::min(a,b)<<16);
    if(pass>1&&pair==ends)break;
    ends=pair;
   }
   V a=decode(ends),b=decode(ends>>16);
   V p[4]={a,b,(a*2+b)*(1.f/3),(b*2+a)*(1.f/3)};
   float cost=0,aa=0,ab=0,bb=0;
   V sumA={},sumB={};
   uint32_t bits=0;
   for(int k=0;k<16;k++){
    int j=(idx>>(2*k))&3;
    float error=(p[j]-n[k]).length();
    if(pass)for(int t=0;t<4;t++){
     float v=(p[t]-n[k]).length();
     if(v<error){error=v;j=t;}
    }
    bits|=unsigned(j)<<(2*k);
    cost+=error;
    float f=j==0?3:j==1?0:j==2?2:1,g=3-f;
    aa+=f*f;ab+=f*g;bb+=g*g;
    sumA=sumA+n[k]*(f*3);
    sumB=sumB+n[k]*(g*3);
   }
   if(cost<best){
    best=cost;
    std::memcpy(blocks+8,&ends,4);
    std::memcpy(blocks+12,&bits,4);
   }
   if(!pass)continue;
   // Least-squares endpoint update for the current 2-bit interpolation indices.
   float det=aa*bb-ab*ab;
   if(det<.01)break;
   lo=(sumA*bb-sumB*ab)*(1/det);
   hi=(sumB*aa-sumA*ab)*(1/det);
  }
 }
}

#ifdef SPEC_AUDIT
extern "C" void specular_only(int size,const uint8_t* image,uint8_t* blocks){
 for(int y=0;y<size;y+=4)for(int x=0;x<size;x+=4,blocks+=16)specular(size,image+4*(y*size+x),blocks);
}
#endif

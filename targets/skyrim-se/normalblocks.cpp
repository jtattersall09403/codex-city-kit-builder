// Refine only BC3's colour block. The specular mask in the first 8 bytes is independent.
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
extern "C" void refine(int size,const uint8_t* image,uint8_t* blocks){
 for(int y=0;y<size;y+=4) for(int x=0;x<size;x+=4,blocks+=16){
  V n[16],sum={};
  for(int k=0;k<16;k++){
   auto src=image+4*((y+k/4)*size+x+k%4);
   n[k]=from(src[0],src[1],src[2]);sum=sum+n[k];
  }
  // Initialise the palette along the dominant XY slope. Keep mild blocks intact.
  V mean=sum*(1.f/16);
  float xx=0,yy=0,xy=0;
  for(auto p:n){V d=p-mean;xx+=d.x*d.x;yy+=d.y*d.y;xy+=d.x*d.y;}
  if(xx+yy<400)continue;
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

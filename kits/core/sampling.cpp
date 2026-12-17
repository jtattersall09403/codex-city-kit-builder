// Independently cut each original triangle into a boundary chain and inset courses.
// Shared edge samples depend only on their two endpoints and a metric interval.
// Interior strip fans use projected stations, not recursive longest-edge bisection
// (which can explode on a long thin chamfer).
#include <array>
#include <vector>
#include <algorithm>
#include <cmath>
using V=std::array<float,8>;
V mix(V a,V b,int i,int n){
 if(i==0)return a;
 if(i==n)return b;
 V p;for(int j=0;j<8;j++)p[j]=(double(a[j])*(n-i)+double(b[j])*i)/n;
 return p;
}
double len(V a,V b){
 double s=0;for(int j=0;j<3;j++){double v=double(a[j])-b[j];s+=v*v;}
 return sqrt(s);
}
extern "C" long long sample_edges(const V* input,int tris,double pitch,double face,V* dst,long long cap){
 long long size=0;
 auto emit=[&](V a,V b,V c){
  if(dst && size+3<=cap){dst[size]=a;dst[size+1]=b;dst[size+2]=c;}
  size+=3;
 };
 double lengths[3];
 for(int k=0;k<tris;k++){
  auto tri=&input[3*k];
  int l=0;
  for(int j=0;j<3;j++){
   lengths[j]=len(tri[j],tri[(j+1)%3]);
   if(lengths[j]>lengths[l])l=j;
  }
  if(lengths[l]<=pitch){emit(tri[0],tri[1],tri[2]);continue;}
  V a=tri[l],b=tri[(l+1)%3],c=tri[(l+2)%3];
  double L=lengths[l],x=lengths[(l+2)%3],y=lengths[(l+1)%3];
  double along=(L*L+x*x-y*y)/(2*L);
  double height=sqrt(std::max(0.,x*x-along*along));
  int na=ceil(L/pitch), nx=ceil(x/pitch),ny=ceil(y/pitch);

  // Project stations to the longest axis. At each event advance just one
  // boundary and insert samples along the internal chord. Both ends of
  // every shared chord have exactly the same binary representation.
  auto top=[&](int j){return j<=nx?mix(a,c,j,nx):mix(c,b,j-nx,ny);};
  auto coord=[&](int j){return j<=nx?(along*j/nx):along+(L-along)*(j-nx)/ny;};
  int i=1,j=1;
  V u=mix(a,b,i,na),v=top(j);
  int n=std::max(1,int(ceil(len(u,v)/face)));
  for(int r=0;r<n;r++)emit(a,mix(u,v,r,n),mix(u,v,r+1,n));
  while(i<na-1||j<nx+ny-1){
   bool lower=j==nx+ny-1||(i<na-1 && (2*i+1)*L/na<=coord(j)+coord(j+1));
   V w=lower?mix(a,b,++i,na):u;
   V z=lower?v:top(++j);
   int h=std::max(1,int(ceil(len(w,z)/face)));
   // Join chords, leave out the coincident endpoint.
   int r=lower?0:1,t=lower?0:1;
   if(!lower)emit(u,mix(w,z,1,h),mix(u,v,1,n));
   int rn=lower?n-1:n,tn=lower?h-1:h;
   while(r<rn||t<tn){
    if(t==tn||(r<rn && (2*r+1)*h<=(2*t+1)*n)){
     emit(mix(u,v,r,n),mix(w,z,t,h),mix(u,v,r+1,n));++r;
    }else{
     emit(mix(u,v,r,n),mix(w,z,t,h),mix(w,z,t+1,h));++t;
    }
   }
   if(lower)emit(mix(u,v,n-1,n),mix(w,z,h-1,h),v);
   n=h;u=w;v=z;
  }
  for(int r=0;r<n;r++)emit(mix(u,v,r,n),b,mix(u,v,r+1,n));
 }
 return size;
}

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

// Adaptive face sampler. True folds and exposed material boundaries get
// fine stations. Adjacent triangles share their original edge chain exactly.
// Coplanar triangles can lose the diagonal only when all corner attributes
// agree on the seam and form a convex UV patch. Each retained face stays independently bounded.
#include <unordered_map>
#include <cstdint>
#include <cstring>
#include <stdexcept>
namespace surface {
struct P {
 float x,y,z;
 bool operator<(const P&o)const{return x!=o.x ? x<o.x : y!=o.y ? y<o.y : z<o.z;}
 bool operator==(const P&o)const{return x==o.x&&y==o.y&&z==o.z;}
};
P point(const V&v){return {v[0],v[1],v[2]};}
struct Edge {
 P a,b;
 bool operator==(const Edge&o)const{return a==o.a&&b==o.b;}
};
struct Hash {
 size_t operator()(const Edge&e)const{
  uint64_t h=1469598103934665603ULL;
  for(float f:{e.a.x,e.a.y,e.a.z,e.b.x,e.b.y,e.b.z}){
   uint32_t x=0;if(f)std::memcpy(&x,&f,4);
   h=(h^x)*1099511628211ULL;
  }
  return h^(h>>25);
 }
};
struct Vec {
 double x,y,z;
 double dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
 Vec cross(Vec b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 Vec unit()const{
  double n=std::sqrt(dot(*this));if(!(n>0))throw std::runtime_error("zero normal");
  return {x/n,y/n,z/n};
 }
};
Vec delta(const V&a,const V&b){return {double(a[0])-b[0],double(a[1])-b[1],double(a[2])-b[2]};}
int next(int j){return j%3==2?j-2:j+1;}
int prev(int j){return j%3==0?j+2:j-1;}
struct Pt {
 double x,y;
 V val;
 unsigned side;
};
double area(const Pt&a,const Pt&b,const Pt&c){
 if(a.side&b.side&c.side)return 0;
 return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
}
struct Tri {int a[3],opp[3];int visit=-1;};
struct Rim {int a,b,link;};
struct Mesh {
 std::vector<Pt> pts;
 std::vector<Tri> tri;
 std::vector<int> bad,outgoing,edges;
 std::vector<Rim> rim;
 int last;
 int head(int j)const{return tri[j/3].a[j%3];}
 void pair(int j,int k){
  tri[j/3].opp[j%3]=k;
  if(k<0)outgoing[head(j)]=j;
  else tri[k/3].opp[k%3]=j;
 }
 // Strict in-circle. Coordinates are evaluated in a face-local frame
 // before rounding shared vertex positions for the packed float stream.
 bool inside(int j,const Pt&p)const{
  const auto&t=tri[j];
  auto a=pts[t.a[0]],b=pts[t.a[1]],c=pts[t.a[2]];
  double x=a.x-p.x,y=a.y-p.y,u=b.x-p.x,v=b.y-p.y,r=c.x-p.x,s=c.y-p.y;
  double qa=(x*x+y*y)*(u*s-r*v),qb=(u*u+v*v)*(r*y-s*x),qc=(r*r+s*s)*(x*v-u*y);
  return qa+qb+qc>1.e-13*(fabs(qa)+fabs(qb)+fabs(qc));
 }
 int locate(const Pt&p)const{
  int t=last;
  for(size_t k=0;k<=tri.size();k++){
   int face=t;
   for(int e=3*t;e<3*t+3;e++){
    int w=tri[t].opp[e%3];
    if(w>=0&&area(pts[head(e)],pts[head(next(e))],p)<0){face=w/3;break;}
   }
   if(face==t)return t;
   t=face;
  }
  throw std::runtime_error("location");
 }
 // Insert one face station or split a known outside edge. Flood only
 // adjacent circumcircles and relink the cavity, including hull contacts.
 void add(int i,int side=-1){
  auto &p=pts[i];
  int start=side<0?locate(p):side/3;
  bad.clear();bad.push_back(start);tri[start].visit=i;
  for(size_t h=0;h<bad.size();h++){
   int f=bad[h];
   for(int t:tri[f].opp){
    if(t<0||tri[t/3].visit==i)continue;
    if(inside(t/3,p)){
     tri[t/3].visit=i;bad.push_back(t/3);
    }
   }
  }
  rim.clear();
  for(int f:bad)for(int e=3*f;e<3*f+3;e++){
   int t=tri[f].opp[e%3];
   if(e!=side&&(t<0||tri[t/3].visit!=i))rim.push_back({head(e),head(next(e)),t});
  }
  size_t plus=side<0?2:1;
  if(rim.size()!=bad.size()+plus)throw std::runtime_error("cavity");
  for(size_t j=0;j<plus;j++){bad.push_back(tri.size());tri.emplace_back();}
  last=bad.front();
  for(size_t j=0;j<rim.size();j++){
   auto r=rim[j];int t=bad[j];
   tri[t]={{r.a,r.b,i},{-1,-1,-1}};
   pair(t*3,r.link);
   edges[r.a]=t*3+2;
  }
  for(size_t j=0;j<rim.size();j++){
   int t=bad[j]*3,b=rim[j].b;
   pair(t+1,edges[b]);
  }
  for(auto r:rim)edges[r.a]=-1;
  if(side>=0){
   for(int t:bad)if(tri[t].opp[2]<0)outgoing[i]=t*3+2;
  }
 }
 void build(int n,const int*cuts){
  tri.clear();last=0;
  outgoing.assign(pts.size(),-1);edges.assign(pts.size(),-1);
  tri.push_back({{0,1,2},{-1,-1,-1}});
  outgoing[0]=0;outgoing[1]=1;outgoing[2]=2;
  if(n==4){
   tri.push_back({{0,2,3},{-1,-1,-1}});pair(2,3);
   outgoing[2]=4;outgoing[3]=5;
   if(inside(0,pts[3])){
    tri[0]={{0,1,3},{-1,5,-1}};
    tri[1]={{1,2,3},{-1,-1,1}};
    outgoing[0]=0;outgoing[1]=3;outgoing[2]=4;outgoing[3]=2;
   }
  }
  int idx=n;
  for(int j=0;j<n;j++){
   int a=j;
   for(int z=1;z<cuts[j];z++){
    int e=outgoing[a];if(e<0)throw std::runtime_error("hull");
    add(idx,e);a=idx++;
   }
  }
  while(idx<int(pts.size()))add(idx++);
 }
};
bool compatible(const V&a,const V&b,const V&c,const V&d,bool ruled){
 // Pivot around the diagonal (a,c). Require a convex pair with the same
 // geometric plane. Accept a width change across a chamfer only if
 // its UV polygon is convex in either orientation.
 Vec ab=delta(b,a),ac=delta(c,a),ad=delta(d,a);
 Vec N=ab.cross(ac);double det=N.dot(N);
 if(det<=0)return false;
 double g=ad.cross(ac).dot(N)/det,h=ab.cross(ad).dot(N)/det;
 if(g>=-1e-7||h<=1e-7||1-g-h<=1e-7)return false;
 if(fabs(ad.dot(N))>(ruled?.00012:2.e-6)*sqrt(det))return false;
 auto uv=[](const V&v,const V&w,const V&x){
  return (double(w[6])-v[6])*(double(x[7])-v[7])-(double(w[7])-v[7])*(double(x[6])-v[6]);
 };
 double o=uv(a,b,c);
 if(!(o*uv(a,c,d)>0&&o*uv(b,c,d)>0&&o*uv(b,d,a)>0))return false;
 return true;
}
int divisions(double length,double spacing){
 double n=ceil(length/spacing);if(n>4000000)throw std::length_error("too many cuts");
 return std::max(1,int(n));
}
long long refine(const V*src,int count,double pitch,double face,double crease,int ribbons,V*dest,long long cap){
 std::vector<int> mate(count*3,-1),segments(count*3);
 std::vector<Vec> normals(count);
 std::unordered_map<Edge,int,Hash> index;
 index.reserve(2*count);
 for(int f=0;f<count;f++){
  auto p=src+3*f;
  normals[f]=delta(p[1],p[0]).cross(delta(p[2],p[0])).unit();
  for(int j=f*3;j<f*3+3;j++){
   P a=point(src[j]),b=point(src[next(j)]);
   auto z=index.emplace(b<a?Edge{b,a}:Edge{a,b},j);
   if(z.second)continue;
   int q=z.first->second;
   if(q==-1)continue;
   if(mate[q]!=-1||!(point(src[q])==b)){
    if(mate[q]>=0)mate[mate[q]]=-1;
    mate[q]=-1;z.first->second=-1;continue;
   }
   mate[q]=j;mate[j]=q;
  }
 }
 // Narrow bands may acquire a visible crease after displacement if
 // their two rails have different station spacing. Refine both rails,
 // including any diagonals the parameterisation forces us to retain.
 std::vector<char> thin(count,0);
 if(ribbons)for(int k=0;k<count;k++){
  const V* v=src+3*k;
  Vec normal=delta(v[1],v[0]).cross(delta(v[2],v[0]));
  double L=std::max({len(v[0],v[1]),len(v[1],v[2]),len(v[2],v[0])});
  thin[k]=sqrt(normal.dot(normal))<pitch*L;
 }
 for(int e=0;e<3*count;e++){
  int t=mate[e];
  bool fold=t<0||thin[e/3]||thin[t/3]||normals[e/3].dot(normals[t/3])<crease;
  segments[e]=divisions(len(src[e],src[next(e)]),fold?pitch:face);
 }
 std::vector<char> used(count,0);
 Mesh mesh;
 long long size=0;
 for(int f=0;f<count;f++){
  if(used[f])continue;
  int n=3,corners[4]={3*f,3*f+1,3*f+2,0};
  int diag=-1,partner=-1;
  double longest=-1;
  for(int e=3*f;e<3*f+3;e++){
   int t=mate[e];if(t<0||used[t/3]||t/3<=f)continue;
   bool ruled=thin[f]&&thin[t/3];
   if(normals[f].dot(normals[t/3])<std::max(ruled?.9992:.9999995,crease))continue;
   auto seam=[](const V&v,const V&w){
    return v[6]==w[6]&&v[7]==w[7];
   };
   if(!seam(src[e],src[next(t)])||!seam(src[next(e)],src[t]))continue;
   double l=len(src[e],src[next(e)]);
   if(l>longest&&compatible(src[next(e)],src[prev(e)],src[e],src[prev(t)],ruled)){
    diag=e;partner=t;longest=l;
   }
  }
  if(diag>=0){
   corners[0]=next(diag);corners[1]=prev(diag);corners[2]=next(partner);corners[3]=prev(partner);
   used[partner/3]=1;n=4;
  }
  int base=0;
  for(int i=1;i<n;i++){
   int e=corners[i],b=corners[base];
   if(len(src[e],src[next(e)])>len(src[b],src[next(b)]))base=i;
  }
  std::rotate(corners,corners+base,corners+n);
  const V&a=src[corners[0]],&b=src[corners[1]];
  Vec U=delta(b,a).unit(),W=normals[corners[0]/3].cross(U);
  int cuts[4]={},boundary=0;double h=0;
  auto &pts=mesh.pts;pts.clear();
  for(int i=0;i<n;i++){
   auto &v=src[corners[i]];Vec d=delta(v,a);
   double x=d.dot(U),y=i<2?0:d.dot(W);
   h=std::max(h,y);
   pts.push_back({x,y,v,(1U<<i)|(1U<<((i+n-1)%n))});
   boundary+=cuts[i]=segments[corners[i]];
  }
  if(h<=0)throw std::runtime_error("bad base");
  if(dest)for(int i=0;i<n;i++){
   Pt u=pts[i],v=pts[(i+1)%n];int steps=cuts[i];
   for(int z=1;z<steps;z++){
    double t=double(z)/steps;
    pts.push_back({u.x+t*(v.x-u.x),u.y+t*(v.y-u.y),mix(u.val,v.val,z,steps),1U<<i});
   }
  }
  int interior=0;
  // Inner lattice is inset from every edge, independent of the number
  // of boundary cuts. Slight row staggering avoids lines of valence four.
  if(h>face){
   int rows=divisions(h-face,.86602540378*face);
   double step=h/(rows+1);
   // Interpolate attributes in the two original parameter triangles.
   // A usable old diagonal always joins the base to the opposite point
   // or its predecessor, depending on how we rotated the face.
   int first=base%2;
   if(n==3)first=0;
   const Pt va=pts[first],vb=pts[first+1],vc=pts[first+2];
   const Pt vd=pts[n==4?(first+3)%4:0];
   for(int j=1;j<=rows;j++){
    double y=step*j,left=-1e20,right=1e20;
    for(int i=0;i<n;i++){
     auto &u=pts[i],&v=pts[(i+1)%n];
     double dx=v.x-u.x,dy=v.y-u.y;
     double offset=.46*face*std::hypot(dx,dy)-dx*(y-u.y);
     if(dy>1e-12)right=std::min(right,u.x-offset/dy);
     else if(dy< -1e-12)left=std::max(left,u.x-offset/dy);
     else if(offset>0){right=-1e20;break;}
    }
    if(right<left)continue;
    int m=divisions(right-left,face);
    if(interior>4000000-m)throw std::length_error("too many interior samples");
    interior+=m;
    if(!dest)continue;
    for(int k=0;k<m;k++){
     int cell=j%2?k:m-k-1;
     double x=left+(right-left)*(cell+(j%2?.36:.64))/m;
     Pt at{x,y,{},0};
     Pt u=va,v=vb,w=vc;
     if(n==4&&area(va,vc,at)>0){v=vc;w=vd;}
     double det=area(u,v,w),t=area(u,v,at)/det,s=area(u,at,w)/det;
     V val;
     for(int r=0;r<8;r++)val[r]=(1-s-t)*u.val[r]+s*v.val[r]+t*w.val[r];
     pts.push_back({x,y,val,0});
    }
   }
  }
  long long size2=size+3LL*(boundary+2*interior-2);
  if(!dest){size=size2;continue;}
  if(size2>cap)throw std::length_error("output");
  mesh.build(n,cuts);
  for(const auto&t:mesh.tri){
   if(area(pts[t.a[0]],pts[t.a[1]],pts[t.a[2]])<=0)throw std::runtime_error("bad winding");
   for(int i:t.a)dest[size++]=pts[i].val;
  }
  if(size!=size2)throw std::runtime_error("count mismatch");
 }
 return size;
}
}
extern "C" long long sample_profiles(const V*src,int count,double pitch,double face,double crease,int ribbons,V*dest,long long cap){
 try{return surface::refine(src,count,pitch,face,crease,ribbons,dest,cap);}
 catch(const std::length_error&){return -2;}
 catch(...){return -1;}
}

// Return positions in first-use order, with a dense index per input row.
// The caller may reuse this index for the angle weighting after deformation.
namespace surface {
template<class T> struct Position {
 T x,y,z;
 bool operator==(const Position&o)const{return x==o.x&&y==o.y&&z==o.z;}
};
template<class T> struct PositionHash {
 size_t operator()(const Position<T>&p)const{
  uint64_t h=1469598103934665603ULL;
  for(T x:{p.x,p.y,p.z}){
   uint64_t b=0;if(x)std::memcpy(&b,&x,sizeof(T));
   h=(h^b)*1099511628211ULL;
  }
  return h^(h>>25);
 }
};
template<class T> int identify(const T*src,int n,int stride,T*out,int*ids){
 std::unordered_map<Position<T>,int,PositionHash<T>> map;
 map.reserve(n/4);
 int next=0;
 for(int i=0;i<n;i++){
  const T* x=src+size_t(i)*stride;
  auto item=map.emplace(Position<T>{x[0],x[1],x[2]},next);
  if(item.second){
   std::memcpy(out+size_t(next)*3,x,3*sizeof(T));++next;
  }
  ids[i]=item.first->second;
 }
 return next;
}
void smooth(V*src,int n,int count,const int*idx,double threshold){
 std::vector<int> offset(count+1,0),order(n);
 std::vector<double> weight(n);
 for(int i=0;i<n;i++){
  int id=idx[i];if(id<0||id>=count)throw std::runtime_error("bad vertex index");
  ++offset[id+1];
  Vec u=delta(src[next(i)],src[i]),v=delta(src[prev(i)],src[i]);
  auto c=u.cross(v);
  weight[i]=atan2(sqrt(c.dot(c)),u.dot(v));
 }
 for(int i=0;i<count;i++)offset[i+1]+=offset[i];
 for(int i=n-1;i>=0;i--)order[--offset[idx[i]+1]]=i;
 std::vector<Vec> normals,refs;
 std::vector<int> cluster;
 constexpr double nearFlat=.9781476007338057; // cos(12 degrees)
 constexpr double cone=.9510565162951535;     // cos(18 degrees)
 for(int i=0;i<count;i++){
  int lo=offset[i+1],hi=(i+1==count)?n:offset[i+2],size=hi-lo;
  if(size<2)continue;
  normals.resize(size);
  for(int j=0;j<size;j++){
   const V&v=src[order[lo+j]];normals[j]={v[3],v[4],v[5]};
  }
  // A lightly rippled face can straddle the smoothing cutoff to its
  // chamfer. Use one decision direction for that face at this weld.
  // Keep the original corner weights, positions and UV splits.
  refs=normals;
  if(size>2 && threshold<cone){
   cluster.resize(size);
   for(int j=0;j<size;j++)cluster[j]=j;
   // Link nearby directions. At most size-1 merges per fan.
   for(int j=1;j<size;j++)for(int k=0;k<j;k++){
    if(normals[j].dot(normals[k])<nearFlat)continue;
    int old=cluster[j],rep=cluster[k];
    if(old!=rep)for(int l=0;l<=j;l++)if(cluster[l]==old)cluster[l]=rep;
   }
   for(int j=0;j<size;j++)if(cluster[j]==j){
    Vec sum{};
    for(int k=0;k<size;k++)if(cluster[k]==j){
     double w=weight[order[lo+k]];Vec p=normals[k];
     sum.x+=w*p.x;sum.y+=w*p.y;sum.z+=w*p.z;
    }
    // Avoid bridging a long chain around a pole. Keep independent
    // facet tests if the connected set spreads beyond the cone.
    if(sum.dot(sum)<1e-18)continue;
    Vec dir=sum.unit();bool compact=true;
    for(int k=0;k<size;k++)if(cluster[k]==j && dir.dot(normals[k])<cone)compact=false;
    if(compact)for(int k=0;k<size;k++)if(cluster[k]==j)refs[k]=dir;
   }
  }
  for(int j=0;j<size;j++){
   Vec avg{};
   for(int k=0;k<size;k++){
    Vec p=normals[k];
    if(refs[j].dot(refs[k])>threshold){
     double w=weight[order[lo+k]];
     avg.x+=w*p.x;avg.y+=w*p.y;avg.z+=w*p.z;
    }
   }
   double r=std::max(1.e-12,sqrt(avg.dot(avg)));
   if(avg.dot(normals[j])>.67*r){
    V&v=src[order[lo+j]];v[3]=avg.x/r;v[4]=avg.y/r;v[5]=avg.z/r;
   }
  }
 }
}
}
extern "C" int index_positions(const void*src,int n,int stride,int itemsize,void*out,int*ids){
 try{
  if(itemsize==4)return surface::identify((const float*)src,n,stride,(float*)out,ids);
  if(itemsize==8)return surface::identify((const double*)src,n,stride,(double*)out,ids);
 }catch(...){}
 return -1;
}
extern "C" int smooth_corners(V*src,int n,int count,const int*idx,double threshold){
 try{surface::smooth(src,n,count,idx,threshold);return 0;}
 catch(...){return -1;}
}

// Repeat the simultaneous weld correction only on faces incident to
// changed vertices. Every pass reads the previous pass at all corners.
// Once a correction reaches zero, the original packed point is exact.
namespace surface {
int deform(V*vertices,int n,const double*d,const int*ids,int count,double limit){
 std::vector<P> before(n);
 for(int i=0;i<n;i++)before[i]=point(vertices[i]);
 std::vector<double> gain(count,1.);
 std::vector<int> active,affected;
 std::vector<int> head,link,seen_vertex,seen_face;
 auto adjust=[&](int t,int pass){
  V*v=vertices+3*t;
  Vec base[2];
  const P*o=before.data()+3*t;
  for(int j=0;j<3;j++){
   int k=3*t+j;
   double scale=gain[ids[k]];
   v[j][0]=o[j].x+scale*d[3*k];
   v[j][1]=o[j].y+scale*d[3*k+1];
   v[j][2]=o[j].z+scale*d[3*k+2];
   if(j)base[j-1]={double(o[j].x)-o[0].x,double(o[j].y)-o[0].y,double(o[j].z)-o[0].z};
  }
  Vec src=base[0].cross(base[1]),a=delta(v[1],v[0]).cross(delta(v[2],v[0]));
  double L=sqrt(a.dot(a)),B=sqrt(src.dot(src));
  if(B<1.e-15)throw std::runtime_error("degenerate input");
  if(a.dot(src)<limit*B*std::max(1.e-15,L)){
   if(head.empty()){
    head.assign(count,-1);link.resize(n);seen_vertex.assign(count,-1);seen_face.assign(n/3,-1);
    for(int i=0;i<n;i++){link[i]=head[ids[i]];head[ids[i]]=i;}
   }
   for(int j=0;j<3;j++){
    int id=ids[3*t+j];
    if(gain[id]&&seen_vertex[id]!=pass){
     seen_vertex[id]=pass;affected.push_back(id);
    }
   }
  }else{
   for(int j=0;j<3;j++){
    v[j][3]=a.x/L;v[j][4]=a.y/L;v[j][5]=a.z/L;
   }
  }
 };
 for(int t=0;t<n/3;t++)adjust(t,0);
 int pass=0;
 while(!affected.empty()){
  active.clear();
  for(int id:affected){
   gain[id]*=pass<8?.5:0;
   for(int j=head[id];j!=-1;j=link[j]){
    int f=j/3;if(seen_face[f]!=pass){active.push_back(f);seen_face[f]=pass;}
   }
  }
  affected.clear();++pass;
  if(pass>count+8)throw std::runtime_error("unable to correct");
  for(int t:active)adjust(t,pass);
 }
 return pass;
}
}
extern "C" int apply_displacement(V*v,int n,const double*d,const int*ids,int count,double limit){
 try{return surface::deform(v,n,d,ids,count,limit);}catch(...){return -1;}
}

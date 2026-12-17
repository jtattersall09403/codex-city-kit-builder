// Remove only entire triangles behind a separately closed opaque surface.
// Geometry in metres. Source triples may be split at UV, normal and material seams.
#include <algorithm>
#include <array>
#include <cmath>
#include <numeric>
#include <vector>
#include <limits>
#include <cstdint>
namespace coverage {
using namespace std;
struct D{
 double x,y,z;
 double operator[](int i)const{return i==0?x:i==1?y:z;}
 D operator+(D b)const{return {x+b.x,y+b.y,z+b.z};}
 D operator-(D b)const{return {x-b.x,y-b.y,z-b.z};}
 D operator*(double d)const{return {x*d,y*d,z*d};}
 D cross(D b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double dot(D b)const{return x*b.x+y*b.y+z*b.z;}
 double len()const{return sqrt(dot(*this));}
};
using V=array<float,3>;
struct Tri {
 V p[3];
 D operator[](int i)const{return {p[i][0],p[i][1],p[i][2]};}
 D centre()const{return ((*this)[0]+(*this)[1]+(*this)[2])*(1./3);}
};
struct Box{
 float lo[3]={1e10f,1e10f,1e10f},hi[3]={-1e10f,-1e10f,-1e10f};
 void include(const Box&b){
  for(int i=0;i<3;i++){lo[i]=min(lo[i],b.lo[i]);hi[i]=max(hi[i],b.hi[i]);}
 }
 void include(const Tri&t){
  for(auto v:t.p)for(int i=0;i<3;i++){
   lo[i]=min(lo[i],v[i]);hi[i]=max(hi[i],v[i]);
  }
 }
 double centre(int i)const{return (double(lo[i])+hi[i])*.5;}
 int longest()const{
  int d=0;for(int i=1;i<3;i++)if(hi[i]-lo[i]>hi[d]-lo[d])d=i;
  return d;
 }
 bool contains(const Box&b,double e)const{
  for(int i=0;i<3;i++)if(b.lo[i]<=lo[i]+e||b.hi[i]>=hi[i]-e)return false;
  return true;
 }
 bool overlaps(const Box&b,double e)const{
  for(int i=0;i<3;i++)if(b.lo[i]>hi[i]+e||b.hi[i]<lo[i]-e)return false;
  return true;
 }
 bool intersects(D origin,D dir)const{
  double t0=0.,t1=1e20;
  for(int i=0;i<3;i++){
   double a=(lo[i]-origin[i])/dir[i],b=(hi[i]-origin[i])/dir[i];
   if(a>b)swap(a,b);
   t0=max(t0,a);t1=min(t1,b);
  }
  return t1>=t0;
 }
};
struct Edge {
 int a,b,facet;
 bool operator<(const Edge&e)const{return a!=e.a?a<e.a:b<e.b;}
};
struct Set{
 vector<int> parent;
 Set(int n):parent(n,-1){}
 int root(int i){return parent[i]<0?i:parent[i]=root(parent[i]);}
 void join(int a,int b){
  a=root(a);b=root(b);if(a==b)return;
  if(parent[a]>parent[b])swap(a,b);
  parent[a]+=parent[b];parent[b]=a;
 }
};
// Require a separating axis with positive metric clearance on every tested pair.
// A numerically ambiguous axis or a coplanar pair can only retain extra geometry.
bool separated(const Tri&a,const Tri&b,double gap){
 auto separates=[&](D u){
  double q=u.dot(u);
  if(q<1e-32)return false;
  double x[3]={0.,(a[1]-a[0]).dot(u),(a[2]-a[0]).dot(u)};
  double y[3]={(b[0]-a[0]).dot(u),(b[1]-a[0]).dot(u),(b[2]-a[0]).dot(u)};
  double r=gap*sqrt(q);
  return *max_element(x,x+3)+r<*min_element(y,y+3)||*max_element(y,y+3)+r<*min_element(x,x+3);
 };
 D u[3],v[3];
 for(int i=0;i<3;i++){u[i]=a[(i+1)%3]-a[i];v[i]=b[(i+1)%3]-b[i];}
 D A=u[0].cross(u[1]),B=v[0].cross(v[1]);
 if(separates(A)||separates(B))return true;
 for(auto p:u)for(auto q:v)if(separates(p.cross(q)))return true;
 for(int i=0;i<3;i++)if(separates(u[i].cross(A))||separates(v[i].cross(B)))return true;
 return false;
}
struct Node{
 Box box;int start,stop,left=-1,right=-1;
};
struct Tree{
 vector<Node> nodes;vector<int> keys;
 const vector<Box>&boxes;
 Tree(const vector<Box>&b):boxes(b){}
 int build(int start,int stop){
  if(stop<=start)return -1;
  int k=nodes.size();nodes.push_back({{},start,stop});
  for(int j=start;j<stop;j++)nodes[k].box.include(boxes[keys[j]]);
  if(stop-start>8){
   int d=nodes[k].box.longest(),middle=(start+stop)/2;
   nth_element(keys.begin()+start,keys.begin()+middle,keys.begin()+stop,[&](int a,int b){return boxes[a].centre(d)<boxes[b].centre(d);});
   int l=build(start,middle),r=build(middle,stop);
   nodes[k].left=l;nodes[k].right=r;
  }
  return k;
 }
 template<class Predicate,class Check>bool visit(int node,Predicate &predicate,Check &check)const{
  if(node<0)return false;
  auto &n=nodes[node];
  if(!predicate(n.box))return false;
  if(n.left>=0)return visit(n.left,predicate,check)||visit(n.right,predicate,check);
  for(int i=n.start;i<n.stop;i++)if(predicate(boxes[keys[i]])&&check(keys[i]))return true;
  return false;
 }
};
bool positiveIndex(const Tree&surf,int root,const Tri*src,D p,D d){
 int winding=0;
 auto along=[&](const Box&box){return box.intersects(p,d);};
 auto hit=[&](int j){
  auto &t=src[j];D u=t[1]-t[0],v=t[2]-t[0],a=d.cross(v),s=p-t[0],b=s.cross(u);
  double det=u.dot(a);
  if(fabs(det)<1.e-14*sqrt(u.dot(u)*v.dot(v)))return true;
  double x=s.dot(a)/det,y=d.dot(b)/det,z=v.dot(b)/det;
  if(z<0||min({x,y,1.-x-y})< -1e-7)return false;
  if(min({x,y,1.-x-y})<=1.e-7)return true;
  winding+=det<0?1:-1;
  return false;
 };
 return !surf.visit(root,along,hit)&&winding==1;
}
int test(const Tri*src,int n,const unsigned char*opaque,double margin,int*cover,int64_t*stats){
 Set set(n);
 vector<unsigned char> valid(opaque,opaque+n);
 vector<Box> boxes(n);
 {
  vector<int> vtx(n*3);iota(vtx.begin(),vtx.end(),0);
  auto p=[&](int i)->const V&{return src[i/3].p[i%3];};
  sort(vtx.begin(),vtx.end(),[&](int a,int b){return p(a)<p(b);});
  vector<int> ids(3*n);
  for(int i=0;i<3*n;i++)ids[vtx[i]]=i&&p(vtx[i])==p(vtx[i-1])?ids[vtx[i-1]]:vtx[i];
  vector<Edge> edges;edges.reserve(3*n);
  for(int i=0;i<n;i++){
   boxes[i].include(src[i]);
   auto &t=src[i];
   if((t[1]-t[0]).cross(t[2]-t[0]).len()<1.e-12)valid[i]=0;
   for(int j=0;j<3;j++){
    int a=ids[3*i+j],b=ids[3*i+(j+1)%3];
    edges.push_back({min(a,b),max(a,b),a<b?i+1:-1-i});
   }
  }
  sort(edges.begin(),edges.end());
  for(int i=0,j;i<n*3;i=j){
   for(j=i+1;j<n*3&&!(edges[i]<edges[j]);j++){}
   if(j==i+2&&(edges[i].facet>0)!=(edges[i+1].facet>0))
    set.join(abs(edges[i].facet)-1,abs(edges[i+1].facet)-1);
   else for(int k=i;k<j;k++)valid[abs(edges[k].facet)-1]=0;
  }
 }
 vector<int> groups(n);
 for(int i=0;i<n;i++){
  groups[i]=set.root(i);
  if(!valid[i])valid[groups[i]]=0;
 }
 vector<Box> shells(n);
 Tree solids(shells),surfaces(boxes);
 vector<int> roots(n,-1);
 vector<double> volumes(n);
 for(int i=0;i<n;i++){
  int g=groups[i];
  if(!valid[g])continue;
  auto &t=src[i];D p=src[g][0];
  volumes[g]+=(t[0]-p).dot((t[1]-p).cross(t[2]-p));
  shells[g].include(boxes[i]);surfaces.keys.push_back(i);
 }
 auto &ids=surfaces.keys;
 sort(ids.begin(),ids.end(),[&](int a,int b){return groups[a]<groups[b];});
 for(int i=0,j;i<int(ids.size());i=j){
  int g=groups[ids[i]];
  j=i+1;while(j<int(ids.size())&&groups[ids[j]]==g)j++;
  if(j-i<4||volumes[g]<=1e-12)continue;
  solids.keys.push_back(g);roots[g]=surfaces.build(i,j);
  stats[0]++;stats[1]+=j-i;
 }
 int first=solids.build(0,solids.keys.size());
 for(int i=0;i<n;i++){
  auto contains=[&](const Box&b){return b.contains(boxes[i],margin);};
  auto inside=[&](int g){
   if(groups[i]==g)return false;
   stats[2]++;
   auto near=[&](const Box&b){return b.overlaps(boxes[i],margin);};
   auto touches=[&](int j){return !separated(src[i],src[j],margin);};
   if(surfaces.visit(roots[g],near,touches))return false;
   stats[3]++;
   D p=src[i].centre();
   if(!positiveIndex(surfaces,roots[g],src,p,{.795107,-.613519,.639481}))return false;
   if(!positiveIndex(surfaces,roots[g],src,p,{-.253527,.924241,-.727153}))return false;
   cover[i]=g;stats[4]++;return true;
  };
  solids.visit(first,contains,inside);
 }
 return 0;
}
}
extern "C" int buried(const coverage::Tri*src,int n,const unsigned char*opaque,double margin,int*cover,int64_t*stats){
 try{return coverage::test(src,n,opaque,margin,cover,stats);}catch(...){return -1;}
}

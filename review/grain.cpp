// Audit a stream of triangle soups. Index positions across UV, material and normal splits.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using P=array<double,3>;
P operator-(P a,P b){for(int i=0;i<3;i++)a[i]-=b[i];return a;}
P operator*(P a,double s){for(double& x:a)x*=s;return a;}
double dot(P a,P b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
double len(P a){return sqrt(dot(a,a));}
P unit(P a){return a*(1/max(1.e-14,len(a)));}
P cross(P a,P b){return {a[1]*b[2]-b[1]*a[2],a[2]*b[0]-b[2]*a[0],a[0]*b[1]-a[1]*b[0]};}
struct Hash{size_t operator()(const array<int,3>& q)const{return (q[0]*179424673ULL ^q[1]*2654435761ULL ^q[2]*4183777ULL);}};
struct V{float p[3],n[3],uv[2];};
struct Edge{int a,b,m;P normal,left,right;int uses=1;double cosine=1,shade=1;};
struct Report{int n=0,crease=0,longrun=0,flat=0,abrupt=0,even=0,chain=0;double span=0,maxflat=0,metres=0;P point{},end{},centre{};};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int groups;
 while(cin.read((char*)&groups,4)){
  vector<Report> data(groups);unordered_map<array<int,3>,int,Hash> ids;
  unordered_map<long long,int> lookup;vector<Edge> edges;vector<P> p;
  for(int m=0;m<groups;m++){
   auto& r=data[m];cin.read((char*)&r.n,4);
   vector<V> soup(3*r.n);cin.read((char*)soup.data(),soup.size()*sizeof(V));
   for(int i=0;i<r.n;i++){
    int q[3];P N[3];
    for(int j=0;j<3;j++){
     V v=soup[i*3+j];array<int,3> k;P pos;
     for(int u=0;u<3;u++){k[u]=round(v.p[u]*100000.);pos[u]=v.p[u];N[j][u]=v.n[u];}
     auto id=ids.emplace(k,(int)p.size());if(id.second)p.push_back(pos);q[j]=id.first->second;
    }
    P a=p[q[0]],b=p[q[1]],c=p[q[2]],n=cross(b-a,c-a);
    double diameter=2*len(n)/max(1.e-10,len(b-a)+len(c-a)+len(c-b));
    if(diameter>.04)r.flat++;
    if(diameter>r.maxflat){r.maxflat=diameter;r.centre=a-(a-b)*(1./3)-(a-c)*(1./3);}
    n=unit(n);
    for(int j=0;j<3;j++){
     int k=(j+1)%3,u=q[j],v=q[k];P l=N[j],h=N[k];
     if(u>v){swap(u,v);swap(l,h);}if(u==v)continue;
     auto id=lookup.emplace(((long long)u<<32)+v,edges.size());
     if(id.second)edges.push_back({u,v,m,n,l,h});
     else{auto& e=edges[id.first->second];e.uses++;e.cosine=min(e.cosine,dot(n,e.normal));e.shade=min({e.shade,dot(l,e.left),dot(h,e.right)});}
    }
   }
  }
  vector<vector<int>> adj(p.size());
  for(auto& e:edges){
   double d=len(p[e.a]-p[e.b]);auto& r=data[e.m];
   if(e.uses==2 && e.cosine>.47 && e.cosine<.9962 && e.shade<.9962 && d>.008)r.abrupt++;
   if(e.uses>1&&e.cosine>.9659258)continue;
   r.crease++;r.metres+=d;
   if(d>.040001)r.longrun++;
   if(d>r.span){r.span=d;r.point=p[e.a];r.end=p[e.b];}
   adj[e.a].push_back(&e-edges.data());adj[e.b].push_back(&e-edges.data());
  }
  // Follow three consecutive feature segments through a vertex. Equal discrete curvature is suspicious on stock.
  auto next=[&](int i,int u,P dir){
   int chosen=-1;double best=.48;
   for(int k:adj[u])if(k!=i){
    auto& e=edges[k];P v=p[e.a+e.b-u]-p[u];double score=dot(unit(v),dir);
    if(score>best){chosen=e.a+e.b-u;best=score;}
   }return chosen;
  };
  for(int j=0;j<(int)edges.size();j++){
   auto& e=edges[j];if(e.uses>1&&e.cosine>.9659258)continue;
   P v=p[e.b]-p[e.a],dir=unit(v);int a=next(j,e.a,dir*(-1)),b=next(j,e.b,dir);
   if(a<0||b<0||a==b)continue;
   auto& r=data[e.m];P u=p[e.a]-p[a],w=p[b]-p[e.b];double L=len(u)+len(v)+len(w);
   if(L<=.04)continue;
   P h=cross(u,v),k=cross(v,w);
   if(dot(unit(u),dir)>.9999996&&dot(unit(w),dir)>.9999996)r.chain++;
   double ra=len(h)/max(1.e-15,len(u)*len(v)*len(v-u*(-1))),rb=len(k)/max(1.e-15,len(w)*len(v)*len(w-v*(-1)));
   if(min(ra,rb)>.01 && dot(unit(h),unit(k))>.9995 && abs(ra-rb)<.006*max(ra,rb))r.even++;
  }
  for(auto& r:data){
   cout<<r.n<<' '<<r.crease<<' '<<r.longrun<<' '<<r.chain<<' '<<r.even<<' '<<r.flat<<' '<<r.abrupt<<' '<<r.metres<<' '<<r.span<<' '<<r.maxflat;
   for(auto v:{r.point,r.end,r.centre})for(double x:v)cout<<' '<<x;
   cout<<'\n';
  }
 }
}

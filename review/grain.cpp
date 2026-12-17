// Audit a stream of triangle soups. Index positions across UV, material and normal splits.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <iomanip>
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
struct Face{array<int,3> ids;int m;P normal;double area;array<int,3> adj{-1,-1,-1};};
struct Edge{int a,b,m;P normal,left,right;int uses=1;double cosine=1,shade=1;
 int first=-1,second=-1;
 bool feature()const{return uses!=2||cosine<=.9659258262890683;}
};
constexpr double limit=.040001, flatCos=.9999984769132877, lineCos=.9999996;
constexpr double flatArea=.0012566370614359172; // area of a 40 mm disc

struct Report{int n=0,crease=0,longrun=0,flat=0,abrupt=0,even=0,chain=0;double span=0,maxflat=0,metres=0;P point{},end{},centre{};
 int borders=0,folds=0,nonmanifold=0,internal=0,shared=0,degenerate=0;
 int regions=0,large=0,joined=0,joinedLarge=0,joinedFaces=0,chains=0,straight=0,curveTests=0;
 double surface=0,largeArea=0,maxArea=0,patchSpan=0,maxLine=0,longMetres=0,straightMetres=0;
 P patchA{},patchB{},lineA{},lineB{};
 array<int,5> bins{};
 double joinedArea=0;
 array<int,4> samples{},quiet{};array<double,4> sag{};
 int bends=0;
 vector<double> lengths;
};
// Optional camera inspection stream. Preserve packed triangle ordinals even
// through collapsed faces. Store multi-edge and joined maxima separately,
// since the largest region or longest run may only use one triangle or edge.
struct Witness{
 double amount=0; P a{},b{}; vector<int> triangles;
};
struct Witnesses{Witness line,chain,plane,joined;bool multiple=false;};
int main(int argc,char** argv){
 const bool risks=argc==2 && string(argv[1])=="--risks";
 const bool witness=risks || argc==2 && string(argv[1])=="--witness";
 ios::sync_with_stdio(false);cin.tie(nullptr);
 cout<<setprecision(10);int groups;
 while(cin.read((char*)&groups,4)){
  unordered_map<int,vector<int>> extras;vector<Witnesses> marks(witness?groups:0); vector<int> original;int raw=0;
  vector<Report> data(groups);unordered_map<array<int,3>,int,Hash> ids;
  unordered_map<long long,int> lookup;vector<Edge> edges;vector<P> p;vector<Face> faces;
  for(int m=0;m<groups;m++){
   auto& r=data[m];if(!cin.read((char*)&r.n,4)||r.n<0)return 2;
   vector<V> soup(3*r.n);if(!cin.read((char*)soup.data(),soup.size()*sizeof(V)))return 3;
   for(int i=0;i<r.n;i++,raw++){
    int q[3];P N[3];
    for(int j=0;j<3;j++){
     V v=soup[i*3+j];array<int,3> k;P pos;
     for(int u=0;u<3;u++){k[u]=round(v.p[u]*100000.);pos[u]=v.p[u];N[j][u]=v.n[u];}
     auto id=ids.emplace(k,(int)p.size());if(id.second)p.push_back(pos);q[j]=id.first->second;
    }
    P a=p[q[0]],b=p[q[1]],c=p[q[2]],n=cross(b-a,c-a);
    double diameter=2*len(n)/max(1.e-10,len(b-a)+len(c-a)+len(c-b));
    if(diameter>.04)r.flat++;
    if(risks && (diameter>.04 || .5*len(n)<1e-14)){
     int v[]={diameter>.04?0:4,raw,-1,-1};
     cout.write((char*)v,sizeof(v));
    }
    if(diameter>r.maxflat){r.maxflat=diameter;r.centre=a-(a-b)*(1./3)-(a-c)*(1./3);}
    double area=len(n)*.5;
    if(area<1e-14){++r.degenerate;continue;}
    n=unit(n);r.surface+=area;
    if(witness)original.push_back(raw);
    int fid=faces.size();
    faces.push_back({{q[0],q[1],q[2]},m,n,area});
    for(int j=0;j<3;j++){
     int k=(j+1)%3,u=q[j],v=q[k];P l=N[j],h=N[k];
     if(u>v){swap(u,v);swap(l,h);}if(u==v)continue;
     auto id=lookup.emplace(((long long)u<<32)+v,edges.size());
     if(id.second){edges.push_back({u,v,m,n,l,h});edges.back().first=3*fid+j;}
     else{auto& e=edges[id.first->second];if(witness&&e.uses>1)extras[id.first->second].push_back(original[e.second/3]);e.uses++;e.second=3*fid+j;e.cosine=min(e.cosine,dot(n,e.normal));e.shade=min({e.shade,dot(l,e.left),dot(h,e.right)});}
    }
   }
  }
  vector<vector<int>> adj(p.size());
  for(auto& e:edges){
   double d=len(p[e.a]-p[e.b]);auto& r=data[e.m];
   bool candidate=e.uses==2 && e.cosine>.47 && e.cosine<.9962 && e.shade<.9962 && d>.008;
   if(candidate)r.abrupt++;
   if(risks){
    auto emit=[&](int code){
     int v[]={code,original[e.first/3],e.first%3,e.uses>1?original[e.second/3]:-1};
     cout.write((char*)v,sizeof(v));
    };
    if(e.feature()&&d>limit)emit(1);
    if(candidate)emit(2);
    if(e.uses>2)emit(3);
    continue;
   }
   if(e.uses==2){
    auto& f=faces[e.first/3];auto& g=faces[e.second/3];
    if(f.m!=g.m){++r.shared;++data[g.m].shared;}
    else if(e.cosine>=flatCos){
     f.adj[e.first%3]=e.second/3;g.adj[e.second%3]=e.first/3;
    }
   }
   if(!e.feature()){++r.internal;continue;}
   if(e.uses==1)++r.borders;else if(e.uses>2)++r.nonmanifold;else ++r.folds;
   r.lengths.push_back(d);
   ++r.bins[d<=limit?0:d<=.08?1:d<=.16?2:d<=.32?3:4];
   r.crease++;r.metres+=d;
   if(d>limit){r.longrun++;r.longMetres+=d;}
   if(d>r.span){r.span=d;r.point=p[e.a];r.end=p[e.b];}
   adj[e.a].push_back(&e-edges.data());adj[e.b].push_back(&e-edges.data());
  }
  if(risks)continue;
  // Flood connected, same-material triangles through nearly planar edges.
  // Both the face angle and every vertex are bounded against one fixed
  // seed plane so long gradual bends cannot accumulate as a flat sheet.
  vector<char> used(faces.size());
  vector<int> stack;
  for(int i=0;i<int(faces.size());++i)if(!used[i]){
   auto& root=faces[i];auto& out=data[root.m];P origin=p[root.ids[0]];
   used[i]=1;stack.clear();stack.push_back(i);
   double area=0;P lo[3]={origin,origin,origin},hi[3]={origin,origin,origin};
   for(size_t h=0;h<stack.size();++h){
    auto& f=faces[stack[h]];area+=f.area;
    for(int v:f.ids)for(int k=0;k<3;k++){
     if(p[v][k]<lo[k][k])lo[k]=p[v];
     if(p[v][k]>hi[k][k])hi[k]=p[v];
    }
    for(int j:f.adj)if(j>=0&&!used[j]){
     auto& g=faces[j];if(dot(root.normal,g.normal)<flatCos)continue;
     bool fits=true;
     for(int v:g.ids)if(abs(dot(root.normal,p[v]-origin))>.0001)fits=false;
     if(fits){used[j]=1;stack.push_back(j);}
    }
   }
   ++out.regions;
   if(stack.size()>1)++out.joined;
   if(area>=flatArea){
    ++out.large;out.largeArea+=area;
    if(stack.size()>1){++out.joinedLarge;out.joinedFaces+=stack.size();out.joinedArea+=area;}
   }
   if(witness){
    auto& mark=marks[root.m];
    auto keep=[&](Witness& record){
     if(area<=record.amount)return;
     record.amount=area;double span=0;
     for(int k=0;k<3;k++)if(len(hi[k]-lo[k])>span){
      span=len(hi[k]-lo[k]);record.a=lo[k];record.b=hi[k];
     }
     record.triangles.clear();
     for(int id:stack)record.triangles.push_back(original[id]);
    };
    keep(mark.plane);if(stack.size()>1)keep(mark.joined);
   }
   if(area>out.maxArea){
    out.maxArea=area;out.patchSpan=0;
    for(int k=0;k<3;k++)if(len(hi[k]-lo[k])>out.patchSpan){
     out.patchSpan=len(hi[k]-lo[k]);out.patchA=lo[k];out.patchB=hi[k];
    }
   }
  }
  // Chain mutually aligned features only. An intersection or competing
  // collinear branch terminates the run. Test cumulative drift from one chord.
  auto along=[&](int i,int u){
   auto& edge=edges[i];int other=edge.a+edge.b-u;P dir=unit(p[u]-p[other]);
   int next=-1;
   for(int k:adj[u])if(k!=i&&edges[k].m==edge.m){
    auto& e=edges[k];
    if(dot(unit(p[e.a+e.b-u]-p[u]),dir)>lineCos){
     if(next!=-1)return -1;
     next=k;
    }
   }
   return next;
  };
  auto matched=[&](int i,int u){
   int j=along(i,u);return j>=0&&along(j,u)==i?j:-1;
  };
  used.assign(edges.size(),0);
  vector<int> touching;
  for(int pass=0;pass<2;++pass)for(int i=0;i<int(edges.size());++i){
   if(used[i]||!edges[i].feature())continue;
   auto& first=edges[i];int start=first.a;
   if(matched(i,start)>=0){
    start=first.b;
    if(pass==0&&matched(i,start)>=0)continue;
   }
   int u=start,j=i,n=0;double run=0;P dir=unit(p[first.a+first.b-u]-p[u]);
   touching.clear();
   while(j>=0&&!used[j]){
    auto& e=edges[j];int v=e.a+e.b-u;P step=p[v]-p[u];
    if(dot(unit(step),dir)<=lineCos||len(cross(p[v]-p[start],dir))>.0001)break;
    if(witness){
     touching.push_back(original[e.first/3]);
     if(e.second>=0)touching.push_back(original[e.second/3]);
     if(e.uses>2)for(int k:extras.at(j))touching.push_back(k);
    }
    used[j]=1;run+=len(step);++n;u=v;j=matched(j,u);
   }
   auto& out=data[first.m];++out.chains;
   if(run>limit&&n>1){++out.straight;out.straightMetres+=run;}
   if(witness){
    auto& mark=marks[first.m];
    if(run>mark.line.amount){mark.line={run,p[start],p[u],touching};mark.multiple=n>1;}
    if(n>1 && run>mark.chain.amount)mark.chain={run,p[start],p[u],touching};
   }
   if(run>out.maxLine){out.maxLine=run;out.lineA=p[start];out.lineB=p[u];}
  }
  if(witness){
   for(int m=0;m<groups;m++){
    auto& group=marks[m];
    auto send=[&](const char* type,const Witness& w){
     if(!w.amount)return;
     cout<<m<<' '<<type<<' '<<w.amount;
     for(auto pos:{w.a,w.b})for(double x:pos)cout<<' '<<x;
     for(int id:w.triangles)cout<<' '<<id;
     cout<<'\n';
    };
    if(group.line.amount>limit)send(group.multiple?"run":"edge",group.line);
    if(group.chain.amount>limit && !group.multiple)send("run",group.chain);
    if(group.plane.amount>=flatArea)send(group.plane.triangles.size()>1?"joined":"face",group.plane);
    if(group.joined.amount>=flatArea && group.plane.triangles.size()==1)send("joined",group.joined);
   }
   continue;
  }
  // A material-specific highlight profile can be measured at a weld only
  // when both arms have actual samples at least as dense as half the span.
  // Stop at a branch, a corner, a loop or a change of material.
  auto continuation=[&](int i,int u){
   auto& e=edges[i];P dir=unit(p[u]-p[e.a+e.b-u]);int next=-1;
   for(int j:adj[u])if(j!=i&&edges[j].m==e.m){
    auto& f=edges[j];
    if(dot(unit(p[f.a+f.b-u]-p[u]),dir)<.9396926207859)continue;
    if(next>=0)return -1;
    next=j;
   }
   return next;
  };
  const double halfWidth[4]={.0155,.041,.1105,.345};
  auto arm=[&](int i,int start,P* out){
   int u=start,n=0;double station=0;
   for(int step=0;step<128&&n<4;++step){
    auto& edge=edges[i];int v=edge.a+edge.b-u;if(v==start)break;
    P delta=p[v]-p[u];double d=len(delta);if(d<1.e-10)break;
    if(d>halfWidth[n]+.000001){
     // A long edge cannot resolve the shorter windows. Mark these invalid.
     while(n<4&&d>halfWidth[n]+.000001){out[n][0]=NAN;++n;}
    }
    while(n<4 && station+d>=halfWidth[n]-1e-8){
     out[n]=p[u]-delta*((station-halfWidth[n])/d);++n;
    }
    if(n>=4)break;
    int j=continuation(i,v);
    if(j<0||continuation(j,v)!=i)break;
    i=j;u=v;station+=d;
   }
   return n;
  };
  for(int i=0;i<int(edges.size());++i){
   auto& e=edges[i];if(!e.feature())continue;
   for(int u:{e.a,e.b}){
    int j=continuation(i,u);if(j<=i||continuation(j,u)!=i)continue;
    auto& r=data[e.m];++r.bends;
    P a[4],b[4];int n=min(arm(i,u,a),arm(j,u,b));
    for(int k=0;k<n;k++)if(isfinite(a[k][0])&&isfinite(b[k][0])){
     // Do not treat a profile which has doubled back on itself as a chord.
     if(len(a[k]-b[k])<halfWidth[k])continue;
     double sag=len((p[u]-a[k])-(b[k]-p[u]))*500.;
     ++r.samples[k];if(sag<.05)++r.quiet[k];r.sag[k]+=sag;
    }
   }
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
   auto& e=edges[j];if(!e.feature())continue;
   P v=p[e.b]-p[e.a],dir=unit(v);int a=next(j,e.a,dir*(-1)),b=next(j,e.b,dir);
   if(a<0||b<0||a==b)continue;
   auto& r=data[e.m];P u=p[e.a]-p[a],w=p[b]-p[e.b];double L=len(u)+len(v)+len(w);
   if(L<=limit)continue;
   ++r.curveTests;
   P h=cross(u,v),k=cross(v,w);
   if(dot(unit(u),dir)>.9999996&&dot(unit(w),dir)>.9999996)r.chain++;
   double ra=len(h)/max(1.e-15,len(u)*len(v)*len(v-u*(-1))),rb=len(k)/max(1.e-15,len(w)*len(v)*len(w-v*(-1)));
   if(min(ra,rb)>.01 && dot(unit(h),unit(k))>.9995 && abs(ra-rb)<.006*max(ra,rb))r.even++;
  }
  for(auto& r:data){
   cout<<r.n<<' '<<r.crease<<' '<<r.longrun<<' '<<r.chain<<' '<<r.even<<' '<<r.flat<<' '<<r.abrupt<<' '<<r.metres<<' '<<r.span<<' '<<r.maxflat;
   for(auto v:{r.point,r.end,r.centre})for(double x:v)cout<<' '<<x;
   auto emit=[](auto v){cout<<' '<<v;};
   for(int v:{r.borders,r.folds,r.nonmanifold,r.internal,r.shared,r.degenerate,r.regions,r.large,r.joined,r.joinedLarge,r.joinedFaces,r.chains,r.straight,r.curveTests})emit(v);
   for(double v:{r.surface,r.largeArea,r.maxArea,r.patchSpan,r.maxLine,r.longMetres,r.straightMetres})emit(v);
   for(auto v:{r.patchA,r.patchB,r.lineA,r.lineB})for(double x:v)emit(x);
   for(int v:r.bins)emit(v);
   sort(r.lengths.begin(),r.lengths.end());
   for(double q:{.5,.95,.99})emit(r.lengths.empty()?0.:r.lengths[size_t(q*(r.lengths.size()-1))]);
   emit(r.joinedArea);emit(r.bends);
   for(int k=0;k<4;k++){emit(r.samples[k]);emit(r.quiet[k]);emit(r.sag[k]);}
   cout<<'\n';
  }
 }
}

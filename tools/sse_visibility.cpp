// Opaque software camera sample for SE readback. Double sided, 1 sample/pixel.
// Projected x,y have units of pixel*depth, positive z points toward the view.
#include <algorithm>
#include <cmath>
#include <cstdint>
struct V {
 double x,y,z;
 V sub(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V blend(V b,double t)const{return {x+(b.x-x)*t,y+(b.y-y)*t,z+(b.z-z)*t};}
 V project()const{return {x/z,y/z,1/z};}
 double cross(V b)const{return x*b.y-y*b.x;}
};
static bool raster(V a,V b,V c,int w,int h,double* depth,int32_t* owner,int32_t id){
 a=a.project(); b=b.project(); c=c.project();
 double x0=std::max(0.,std::min({a.x,b.x,c.x})-.5);
 double x1=std::min(double(w-1),std::max({a.x,b.x,c.x})-.5);
 double y0=std::max(0.,std::min({a.y,b.y,c.y})-.5);
 double y1=std::min(double(h-1),std::max({a.y,b.y,c.y})-.5);
 if(x0>x1||y0>y1)return false;
 V u=b.sub(a),v=c.sub(a);
 double area=u.cross(v);
 if(area==0)return false;
 bool hit=false;
 for(int y=int(std::ceil(y0));y<=y1;y++){
  for(int x=int(std::ceil(x0));x<=x1;x++){
   V p=V{x+.5,y+.5,0}.sub(a);
   double i=p.cross(v)/area,j=u.cross(p)/area;
   if(i<0||j<0||i+j>1)continue;
   hit=true;
   double z=a.z+i*u.z+j*v.z;
   if(z>depth[y*w+x]){depth[y*w+x]=z;owner[y*w+x]=id;}
  }
 }
 return hit;
}
extern "C" int paint(const V* points,const uint16_t* idx,int nt,int w,int h,
                     double near,double* depth,int32_t* owner,int32_t id){
 int covered=0;
 for(int t=0;t<nt;t++,idx+=3){
  V v[3]={points[idx[0]],points[idx[1]],points[idx[2]]};
  if((v[0].z<near&&v[1].z<near&&v[2].z<near)
    ||(v[0].x<0&&v[1].x<0&&v[2].x<0)||(v[0].y<0&&v[1].y<0&&v[2].y<0)
    ||(v[0].x>w*v[0].z&&v[1].x>w*v[1].z&&v[2].x>w*v[2].z)
    ||(v[0].y>h*v[0].z&&v[1].y>h*v[1].z&&v[2].y>h*v[2].z))continue;
  V clip[4];int n=0;
  for(int j=0;j<3;j++){
   V p=v[j],q=v[(j+1)%3];
   if(p.z>=near)clip[n++]=p;
   if((p.z>=near)!=(q.z>=near))clip[n++]=p.blend(q,(near-p.z)/(q.z-p.z));
  }
  bool hit=false;
  for(int j=2;j<n;j++)hit|=raster(clip[0],clip[j-1],clip[j],w,h,depth,owner,id);
  covered+=hit;
 }
 return covered;
}

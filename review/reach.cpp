// Expose full Recast compact span connectivity for placement-space review, including bridges.
#include <Recast.h>
#include <cmath>
#include <vector>
#include <cstdio>
#include <cassert>
#include <numeric>
#include <cstdlib>
// Grid box in Recast axes (east, height, south): six numbers bmin then bmax, given as
// arguments or in REACH_BOUNDS. Without either, Gideon's box. navigate.py passes the same box.
int main(int argc,char**argv){
 rcContext ctx(false); rcHeightfield hf;
 float bmin[]={-312.f,-12.f,-260.f},bmax[]={294.f,46.f,347.f};
 const char*env=getenv("REACH_BOUNDS");
 if(argc==7)for(int i=0;i<6;i++)(i<3?bmin[i]:bmax[i-3])=strtof(argv[i+1],nullptr);
 else if(argc!=1)return 1;
 else if(env&&*env){char*p=(char*)env;for(int i=0;i<6;i++){char*e;(i<3?bmin[i]:bmax[i-3])=strtof(p,&e);if(e==p)return 1;p=e;while(*p==','||*p==' ')p++;}}
 for(int i=0;i<3;i++)if(!(bmin[i]<bmax[i]))return 1;
 const float cs=16.f/70, ch=8.f/70;
 int w,h;rcCalcGridSize(bmin,bmax,cs,&w,&h);
 if(!rcCreateHeightfield(&ctx,hf,w,h,bmin,bmax,cs,ch))return 2;
 const int height=16,climb=4;
 int n;
 while(fread(&n,4,1,stdin)){
  std::vector<float> verts(n*9);std::vector<int> indices(n*3);
  if(fread(verts.data(),4,n*9,stdin)!=size_t(n*9))return 3;
  std::iota(indices.begin(),indices.end(),0);
  std::vector<unsigned char> areas(n);
  rcMarkWalkableTriangles(&ctx,45.f,verts.data(),n*3,indices.data(),n,areas.data());
  if(!rcRasterizeTriangles(&ctx,verts.data(),areas.data(),n,hf,climb))return 4;
 }
 rcFilterLowHangingWalkableObstacles(&ctx,climb,hf);
 rcFilterLedgeSpans(&ctx,height,climb,hf);
 rcFilterWalkableLowHeightSpans(&ctx,height,hf);
 rcCompactHeightfield chf;
 if(!rcBuildCompactHeightfield(&ctx,height,climb,hf,chf))return 5;
 // Default dry level belongs to Gideon's tidal datum. Other site frames
 // must supply their own lower bound, including any exposed boat wells.
 float dry=.21f;
 if(const char* value=getenv("REACH_DRY_MIN")){
  char*end=nullptr;
  dry=strtof(value,&end);
  if(end==value||*end||!std::isfinite(dry)||dry<bmin[1]||dry>=bmax[1])return 7;
 }
 for(int i=0;i<chf.spanCount;i++)if(bmin[1]+chf.spans[i].y*ch<dry)chf.areas[i]=RC_NULL_AREA;
 if(!rcErodeWalkableArea(&ctx,2,chf))return 6;
 for(int z=0;z<h;z++)for(int x=0;x<w;x++){
  rcCompactCell c=chf.cells[x+z*w];
  for(int i=c.index;i<int(c.index+c.count);i++){
   if(!chf.areas[i])continue;
   int row[8]={i,x,z,chf.spans[i].y,-1,-1,-1,-1};
   for(int d=0;d<4;d++){
    int con=rcGetCon(chf.spans[i],d);
    if(con==RC_NOT_CONNECTED)continue;
    int j=chf.cells[x+rcGetDirOffsetX(d)+(z+rcGetDirOffsetY(d))*w].index+con;
    if(chf.areas[j])row[4+d]=j;
   }
   fwrite(row,4,8,stdout);
  }
 }
}

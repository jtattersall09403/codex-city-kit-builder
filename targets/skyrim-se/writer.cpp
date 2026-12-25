// SPDX-License-Identifier: GPL-3.0-or-later
// Single static asset from the Gideon stream, plus a reload check. Link with nifly.
#include "NifFile.hpp"
#include "bhk.hpp"
#include "ExtraData.hpp"
#include <iostream>
#include <fstream>
using namespace nifly;
using namespace std;
template<typename T> vector<T> readArray(istream& in,size_t count){
 vector<T> result(count);
 if (!in.read(reinterpret_cast<char*>(result.data()), sizeof(T)*count)) throw runtime_error("Short mesh stream");
 return result;
}
unsigned num(istream &in){return readArray<unsigned>(in,1)[0];}
int main(int argc,char** argv){
 if(argc!=3)return 1;
 // v2 adds three linear bytes per vertex immediately before the index buffer.
 // v1 retains the original packed layout and shader flags.
 // Version 3 permits vertex colour on individual shapes and a shared
 // texture set with a distinct finish name in the geometry inventory.
 const bool mixed=string(argv[2])=="--finish-v3";
 const bool painted=string(argv[2])=="--finish-v2";
 // An object LOD model is laid out as Skyrim's own *_lod_*.nif: no specular bit, no collision, no extra data.
 const bool lod=string(argv[2])=="--lod";
 if(!painted&&!mixed&&!lod&&string(argv[2])!="--finish-v1")return 1;
 vector<vector<uint8_t>> rgb;
 vector<pair<float,float>> finishes;
 vector<bool> cutouts;
 NifFile f;
 f.Create(NiVersion::getSSE());
 auto& hdr=f.GetHeader();
 auto root=make_unique<BSFadeNode>();root->name.get()="Gideon";
 hdr.ReplaceBlock(0,move(root));
 unsigned groups=num(cin),tris=0;
 for(unsigned g=0;g<groups;++g){
  auto letters=readArray<char>(cin,num(cin));
  string mat(letters.begin(),letters.end());
  auto response=readArray<float>(cin,2);
  if(!(response[0]>=1 && response[0]<=128 && response[1]>=0 && response[1]<=1))return 11;
  finishes.emplace_back(response[0],response[1]);
  string surface=mat;
  bool color=painted;
  if(mixed){
   auto texture=readArray<char>(cin,num(cin));
   surface.assign(texture.begin(),texture.end());
   color=num(cin)!=0;
  }
  unsigned nv=num(cin),nt=num(cin);
  if(!nv||nv>65535||nt>65535)return 3;
  auto pos=readArray<Vector3>(cin,nv);
  auto uv=readArray<Vector2>(cin,nv);
  auto normal=readArray<Vector3>(cin,nv);
  rgb.emplace_back(color?readArray<uint8_t>(cin,3*nv):vector<uint8_t>());
  auto faces=readArray<Triangle>(cin,nt);
  auto* s=f.CreateShapeFromData(mat+to_string(g),&pos,&faces,&uv,&normal);
  if(!s)return 4;
  f.CalcTangentsForShape(s);
  string path="textures\\Argonia\\Gideon\\"+surface;
  auto diffuse=path+".dds",normalPath=path+"_n.dds"; f.SetTextureSlot(s,diffuse,0);
  f.SetTextureSlot(s,normalPath,1);
  auto* shader=dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s));
  if(!shader)return 5;
  shader->bslspShaderType=0;
  shader->shaderFlags1=lod?0x80400300:0x80000301;
  shader->shaderFlags2=0x8001;
  cutouts.push_back(!lod&&(mat=="leafcards" || mat=="ricecards"));
  if(cutouts.back()){
   // Rigid architectural foliage. Test cutout coverage without a blended pass.
   shader->SetDoubleSided(true);
   auto clip=make_unique<NiAlphaProperty>();
   clip->flags=4844;
   clip->threshold=127;
   f.AssignAlphaProperty(s,move(clip));
  }
  if(color){
   vector<Color4> colors;
   colors.reserve(nv);
   const auto& bytes=rgb.back();
   for(size_t i=0;i<bytes.size();i+=3)
    colors.emplace_back(bytes[i]/255.f,bytes[i+1]/255.f,bytes[i+2]/255.f,1.f);
   f.SetColorsForShape(s,colors);
   shader->SetVertexColors(true);
  }
  shader->SetGlossiness(response[0]);
  shader->SetSpecularStrength(response[1]);
  if(mat=="bronze")shader->SetSpecularColor(Vector3(1.0f,0.714f,0.394f));
  if(mat=="gilt")shader->SetSpecularColor(Vector3(1.0f,0.82f,0.52f));
  tris+=nt;
 }
 unsigned boxes=num(cin);
 if(lod&&boxes)return 18;
 if(boxes){
  auto list=make_unique<bhkListShape>();list->SetMaterial(3741512247u);
  for(unsigned i=0;i<boxes;i++){
   auto values=readArray<float>(cin,15);
   auto box=make_unique<bhkBoxShape>();
   box->dimensions=Vector3(values[3]/2,values[4]/2,values[5]/2);
   box->SetMaterial(3741512247u);box->radius=box->radius2=.006f;
   auto transform=make_unique<bhkConvexTransformShape>();
   transform->shapeRef.index=hdr.AddBlock(move(box));
   transform->material=3741512247u;
   for(int j=0;j<3;j++){
    for(int k=0;k<3;k++)transform->xform[4*k+j]=values[6+3*j+k];
    transform->xform[12+j]=values[j];
   }
   list->subShapeRefs.AddBlockRef(hdr.AddBlock(move(transform)));
   HavokFilter filter;list->filters.push_back(filter);
  }
  auto body=make_unique<bhkRigidBody>();
  body->shapeRef.index=hdr.AddBlock(move(list));body->mass=0;body->broadPhaseType=1;
  body->motionSystem=7;body->qualityType=1;body->restitution=.05f;body->friction=.64f;
  auto link=make_unique<bhkCollisionObject>();link->bodyRef.index=hdr.AddBlock(move(body));
  link->targetRef.index=0;f.GetRootNode()->collisionRef.index=hdr.AddBlock(move(link));
  auto flags=make_unique<BSXFlags>();flags->name.get()="BSX";flags->integerData=2;
  f.AssignExtraData(f.GetRootNode(),move(flags));
 }
 if(f.Save(filesystem::path(argv[1])))return 6;
 NifFile check;if(check.Load(filesystem::path(argv[1])))return 7;
 if(check.GetShapes().size()!=groups)return 8;
 unsigned idx=0;
 for(auto* s:check.GetShapes()){
  auto* response=dynamic_cast<BSLightingShaderProperty*>(check.GetShader(s));
  auto expected=finishes.at(idx++);
  if(!response || response->GetGlossiness()!=expected.first ||
     response->GetSpecularStrength()!=expected.second)return 12;
  if(s->name.get().rfind("gilt",0)==0){
   auto c=response->GetSpecularColor();
   if(c.x!=1.0f||c.y!=0.82f||c.z!=0.52f)return 19;
  }
  auto* alpha=check.GetAlphaProperty(s);
  bool mask=cutouts.at(idx-1);
  if(response->IsDoubleSided()!=mask || (alpha!=nullptr)!=mask
     || (alpha && (alpha->flags!=4844 || alpha->threshold!=127)))return 17;
  bool color=!rgb.at(idx-1).empty();
  if(s->HasVertexColors()!=color||response->HasVertexColors()!=color||
     response->HasVertexAlpha())return 13;
  if(color){
   const auto& bytes=rgb.at(idx-1);
   auto* mesh=dynamic_cast<BSTriShape*>(s);
   if(!mesh||mesh->vertData.size()*3!=bytes.size())return 14;
   size_t j=0;
   for(const auto& v:mesh->vertData){
    for(int k=0;k<3;k++)if(v.colorData[k]!=bytes[j++])return 15;
    if(v.colorData[3]!=255)return 16;
   }
  }
  vector<Triangle> r;s->GetTriangles(r);tris-=r.size();
  if(!s->HasNormals()||!s->HasTangents())return 9;
 }
 return tris?10:0;
}

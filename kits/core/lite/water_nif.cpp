// SPDX-License-Identifier: GPL-3.0-or-later
// Writes models of moving water by the measured blocks (docs/identities/water/measured/water-measured.md, D) and reads each back. Driven by water_own.py.
#include "NifFile.hpp"
#include "bhk.hpp"
#include "ExtraData.hpp"
#include "Animation.hpp"
#include <iostream>
using namespace nifly;
using namespace std;
static void raw(void* p, size_t n) { if (!cin.read((char*)p, n)) throw runtime_error("short stream"); }
static unsigned num() { unsigned v; raw(&v, 4); return v; }
static float real() { float v; raw(&v, 4); return v; }
template<typename T> static vector<T> many(size_t n) { vector<T> v(n); if (n) raw(v.data(), sizeof(T)*n); return v; }
static string text() { auto v = many<char>(num()); return string(v.begin(), v.end()); }
struct Track { unsigned drives; vector<float> t, v; bool even; };

// One controller on a shader: evenly timed keys whose slopes are the whole run, so that it turns over with no change of pace.
template<typename C> static unsigned track(NiHeader& h, const Track& k, unsigned target, unsigned next) {
	auto d = make_unique<NiFloatData>(); d->data.SetInterpolationType(QUADRATIC_KEY); float run = k.v.back()-k.v.front();
	for (size_t i = 0; i < k.t.size(); i++) { NiAnimationKey<float> q; q.type = QUADRATIC_KEY; q.time = k.t[i]; q.value = k.v[i]; q.forward = q.backward = k.even ? run : 0.f; d->data.AddKey(q); }
	auto p = make_unique<NiFloatInterpolator>(); p->floatValue = k.v.front(); p->dataRef.index = h.AddBlock(move(d)); auto c = make_unique<C>(); c->flags = 72; c->frequency = 1; c->phase = 0; c->startTime = 0; c->stopTime = k.t.back(); c->targetRef.index = target; c->interpolatorRef.index = h.AddBlock(move(p)); c->typeOfControlledVariable = k.drives; c->nextControllerRef.index = next; return h.AddBlock(move(c));
}

static void model() {
	string path = text(), name = text(); NifFile f; f.Create(NiVersion::getSSE()); auto& h = f.GetHeader(); auto root = make_unique<BSFadeNode>(); root->name.get() = name; h.ReplaceBlock(0, move(root));
	unsigned shapes = num(), bsx = num(), moving = 0, tris = 0; auto order = make_unique<BSOrderedNode>(); order->name.get() = "Sheets"; unsigned node = h.AddBlock(move(order)); f.GetRootNode()->childRefs.AddBlockRef(node); vector<unsigned> under;
	for (unsigned g = 0; g < shapes; g++) {
		string mat = text(), kind = text(), tex = text(), ramp = text(); auto col = many<float>(4); float scale = real(), soft = real(); auto fall = many<float>(4); unsigned f1 = num(), f2 = num(), alpha = num(), nt = num(); vector<Track> T;
		for (unsigned i = 0; i < nt; i++) { Track k; k.drives = num(); unsigned n = num(); k.t = many<float>(n); k.v = many<float>(n); k.even = num(); T.push_back(k); }
		unsigned nv = num(), ni = num(); auto pos = many<Vector3>(nv); auto uv = many<Vector2>(nv); auto nor = many<Vector3>(nv); auto rgba = many<Color4>(nv); auto tri = many<Triangle>(ni); tris += ni;
		auto* s = f.CreateShapeFromData(mat, &pos, &tri, &uv, &nor); if (!s) throw runtime_error("shape "+mat); f.CalcTangentsForShape(s); f.SetColorsForShape(s, rgba); unsigned id = h.GetBlockID(s), sh, chain = NIF_NPOS;
		if (kind == "sap") {
			auto* l = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); if (!l) throw runtime_error("shader"); string a = tex+".dds", b = tex+"_n.dds"; f.SetTextureSlot(s, a, 0); f.SetTextureSlot(s, b, 1); l->bslspShaderType = 0; l->shaderFlags1 = f1; l->shaderFlags2 = f2; l->SetGlossiness(90); l->SetSpecularStrength(.7f); l->SetEmissiveColor(Color4(col[0], col[1], col[2], 1)); l->SetEmissiveMultiple(scale); sh = h.GetBlockID(l);
			for (auto k = T.rbegin(); k != T.rend(); ++k) chain = track<BSLightingShaderPropertyFloatController>(h, *k, sh, chain); h.GetBlock<BSLightingShaderProperty>(sh)->controllerRef.index = chain;
		} else {
			unsigned old = s->ShaderPropertyRef()->index;
			if (kind == "water") { auto w = make_unique<BSWaterShaderProperty>(); w->shaderFlags1 = f1; w->shaderFlags2 = f2; w->waterFlags = 0x3C4;          // depth, reflections, refractions, vertex uv, and the depth read from the corners' alpha, as Whiterun's channels
				 sh = h.AddBlock(move(w)); }
			else { auto e = make_unique<BSEffectShaderProperty>(); e->shaderFlags1 = f1; e->shaderFlags2 = f2; e->sourceTexture.get() = tex; e->greyscaleTexture.get() = ramp; e->textureClampMode = 3; e->baseColor = Color4(col[0], col[1], col[2], col[3]); e->baseColorScale = scale; e->softFalloffDepth = soft; e->falloffStartAngle = fall[0]; e->falloffStopAngle = fall[1]; e->falloffStartOpacity = fall[2]; e->falloffStopOpacity = fall[3]; sh = h.AddBlock(move(e)); }
			h.GetBlock<BSTriShape>(id)->ShaderPropertyRef()->index = sh; h.DeleteBlock(old); id = h.GetBlockID(s); sh = s->ShaderPropertyRef()->index;
			if (!T.empty()) { for (auto k = T.rbegin(); k != T.rend(); ++k) chain = track<BSEffectShaderPropertyFloatController>(h, *k, sh, chain); h.GetBlock<BSEffectShaderProperty>(sh)->controllerRef.index = chain; }
		}
		if (alpha) { auto a = make_unique<NiAlphaProperty>(); a->flags = alpha; a->threshold = 0; f.AssignAlphaProperty(s, move(a)); }
		moving += T.size(); if (kind != "water") under.push_back(h.GetBlockID(s));
	}
	for (unsigned b = 0; b < h.GetNumBlocks(); b++) if (h.GetBlock<BSOrderedNode>(b)) node = b;
	auto& kids = f.GetRootNode()->childRefs; for (unsigned id : under) { for (unsigned i = 0; i < kids.GetSize(); i++) if (kids.GetBlockRef(i) == id) { kids.RemoveBlockRef(i); break; } h.GetBlock<BSOrderedNode>(node)->childRefs.AddBlockRef(id); }
	unsigned wet = num(); if (wet) {       // the box that makes it wet: layer 11, a phantom, as Water1024 has
		auto v = many<float>(6); const float K = 70.f/69.99125f/70.f; auto box = make_unique<bhkBoxShape>(); box->dimensions = Vector3((v[3]-v[0])/2*K, (v[4]-v[1])/2*K, (v[5]-v[2])/2*K); box->radius = box->radius2 = .006f; auto p = make_unique<bhkSimpleShapePhantom>(); p->shapeRef.index = h.AddBlock(move(box)); p->collisionFilter.layer = 11; p->broadPhaseType = 2;
		for (int j = 0; j < 16; j++) p->transform[j] = j%5 == 0; for (int j = 0; j < 3; j++) p->transform[12+j] = (v[j]+v[3+j])/2*K;
		auto c = make_unique<bhkSPCollisionObject>(); c->bodyRef.index = h.AddBlock(move(p)); c->targetRef.index = 0; c->flags = 129; f.GetRootNode()->collisionRef.index = h.AddBlock(move(c)); }
	auto x = make_unique<BSXFlags>(); x->name.get() = "BSX"; x->integerData = bsx; f.AssignExtraData(f.GetRootNode(), move(x)); if (f.Save(filesystem::path(path))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(path))) throw runtime_error("load "+path); auto& q = c.GetHeader(); unsigned n = 0, m = 0, k = 0, t = 0;
	for (unsigned b = 0; b < q.GetNumBlocks(); b++) { if (auto* e = q.GetBlock<NiFloatInterpController>(b)) { m++; auto* i = q.GetBlock<NiFloatInterpolator>(e->interpolatorRef.index); auto* d = i ? q.GetBlock<NiFloatData>(i->dataRef) : nullptr; if (!d || d->data.GetNumKeys() < 2 || e->flags != 72 || !q.GetBlock<BSShaderProperty>(e->targetRef.index)) throw runtime_error("a controller without its keys "+path); } if (auto* o = q.GetBlock<BSOrderedNode>(b)) k = o->childRefs.GetSize(); }
	for (auto* s : c.GetShapes()) { vector<Triangle> T; s->GetTriangles(T); t += T.size(); n++; if (!s->HasVertexColors()) throw runtime_error("no strength at the corners "+path); }
	if (n != shapes || m != moving || k != under.size() || t != tris) throw runtime_error("read back otherwise "+path+": "+to_string(n)+" shapes, "+to_string(m)+" tracks, "+to_string(k)+" ordered, "+to_string(t)+" triangles");
}
int main() { try { unsigned n = num(); for (unsigned i = 0; i < n; i++) model(); return 0; } catch (const exception& e) { cerr << e.what() << endl; return 1; } }

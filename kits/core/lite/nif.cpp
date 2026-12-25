// SPDX-License-Identifier: GPL-3.0-or-later
// Writes many static models from one stream and reads each back. Link with nifly. Driven by nif.py.
#include "NifFile.hpp"
#include "bhk.hpp"
#include "ExtraData.hpp"
#include <iostream>
#include <cmath>
using namespace nifly;
using namespace std;
static void raw(void* p, size_t n) { if (!cin.read((char*)p, n)) throw runtime_error("short stream"); }
static unsigned num() { unsigned v; raw(&v, 4); return v; }
template<typename T> static vector<T> many(size_t n) { vector<T> v(n); if (n) raw(v.data(), sizeof(T)*n); return v; }
static string text() { auto v = many<char>(num()); return string(v.begin(), v.end()); }
struct Look { bool cut, both, glow, far; float gloss, spec; string env; float shine; };

// The solids that follow in the stream, set on the root as one fixed body. Returns how many.
static unsigned solid(NifFile& f, unsigned solids) {
	auto& hdr = f.GetHeader();
	if (solids) {
		auto list = make_unique<bhkListShape>(); unsigned first = 0;
		for (unsigned i = 0; i < solids; i++) {
			unsigned kind = num(), mat = num(), id; if (!i) first = mat;
			if (kind == 0) {
				auto v = many<float>(15); auto box = make_unique<bhkBoxShape>(); box->dimensions = Vector3(v[3]/2, v[4]/2, v[5]/2); box->SetMaterial(mat); box->radius = box->radius2 = .006f;
				auto t = make_unique<bhkConvexTransformShape>(); t->shapeRef.index = hdr.AddBlock(move(box)); t->material = mat;
				for (int j = 0; j < 3; j++) { for (int k = 0; k < 3; k++) t->xform[4*k+j] = v[6+3*j+k]; t->xform[12+j] = v[j]; }
				id = hdr.AddBlock(move(t));
			} else {
				unsigned nv = num(), np = num(); auto P = many<Vector4>(nv), N = many<Vector4>(np); auto h = make_unique<bhkConvexVerticesShape>(); h->SetMaterial(mat); h->radius = .006f;
				for (auto& p : P) h->verts.push_back(p);
				for (auto& n : N) h->normals.push_back(n);
				id = hdr.AddBlock(move(h));
			}
			list->subShapeRefs.AddBlockRef(id); HavokFilter filter; list->filters.push_back(filter);
		}
		list->SetMaterial(first);
		auto body = make_unique<bhkRigidBody>(); body->shapeRef.index = hdr.AddBlock(move(list)); body->mass = 0; body->broadPhaseType = 1; body->motionSystem = 7; body->qualityType = 1; body->restitution = .05f; body->friction = .64f;
		auto link = make_unique<bhkCollisionObject>(); link->bodyRef.index = hdr.AddBlock(move(body)); link->targetRef.index = 0; f.GetRootNode()->collisionRef.index = hdr.AddBlock(move(link));
		auto x = make_unique<BSXFlags>(); x->name.get() = "BSX"; x->integerData = 2; f.AssignExtraData(f.GetRootNode(), move(x));
	}
	return solids;
}

static void model() {
	string path = text(), name = text();
	NifFile f; f.Create(NiVersion::getSSE()); auto& hdr = f.GetHeader();
	auto root = make_unique<BSFadeNode>(); root->name.get() = name; hdr.ReplaceBlock(0, move(root));
	unsigned shapes = num(), want = 0; vector<Look> looks;
	for (unsigned g = 0; g < shapes; g++) {
		string mat = text(), sheet = text(); unsigned flags = num(); Look k{(flags&1) != 0, (flags&2) != 0, (flags&4) != 0, (flags&8) != 0, 0, 0, "", 0};
		auto v = many<float>(6); k.gloss = v[0]; k.spec = v[1]; if (flags&16) { k.env = text(); raw(&k.shine, 4); } unsigned nv = num(), nt = num();
		if (!nv || nv > 65535 || nt > 65535) throw runtime_error("shape size "+mat);
		auto pos = many<Vector3>(nv); auto uv = many<Vector2>(nv); auto nor = many<Vector3>(nv); auto rgb = many<uint8_t>(3*nv); auto tri = many<Triangle>(nt);
		auto* s = f.CreateShapeFromData(mat, &pos, &tri, &uv, &nor); if (!s) throw runtime_error("shape "+mat);
		f.CalcTangentsForShape(s);
		string a = sheet+".dds", b = sheet+"_n.dds", c = sheet+"_g.dds"; f.SetTextureSlot(s, a, 0); f.SetTextureSlot(s, b, 1); if (k.glow) f.SetTextureSlot(s, c, 2);
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); if (!sh) throw runtime_error("shader");
		sh->bslspShaderType = k.glow ? 2 : 0; sh->shaderFlags1 = 0x80000301u|(k.glow ? 0x00400000u : 0u); sh->shaderFlags2 = 0x8001u|(k.glow ? 0x40u : 0u);
		if (!k.env.empty()) {   // as Skyrim's own Dwemer metal (dwemetalsheet01 in 6 of its models): type 1, its map in slot 4, no mask
			string e = k.env; sh->bslspShaderType = 1; sh->shaderFlags1 = 0x82400381u; sh->environmentMapScale = k.shine; f.SetTextureSlot(s, e, 4);
		}
		if (k.far) sh->shaderFlags1 = 0x80400300u;   // as Skyrim's own *_lod_*.nif: no specular bit, no collision, no extra data
		if (k.glow) { sh->SetEmissiveColor(Color4(1, 1, 1, 1)); sh->SetEmissiveMultiple(v[5]); }
		if (k.both) sh->SetDoubleSided(true);
		if (k.cut) { auto clip = make_unique<NiAlphaProperty>(); clip->flags = 4844; clip->threshold = 127; f.AssignAlphaProperty(s, move(clip)); }
		vector<Color4> col; col.reserve(nv); for (unsigned i = 0; i < nv; i++) col.emplace_back(rgb[3*i]/255.f, rgb[3*i+1]/255.f, rgb[3*i+2]/255.f, 1.f);
		if (!k.far) { f.SetColorsForShape(s, col); sh->SetVertexColors(true); } sh->SetGlossiness(k.gloss); sh->SetSpecularStrength(k.spec); sh->SetSpecularColor(Vector3(v[2], v[3], v[4]));
		want += nt; looks.push_back(k);
	}
	unsigned solids = num(); if (solids && !looks.empty() && looks[0].far) throw runtime_error("a far cut carries no collision "+path);
	solid(f, solids);
	if (f.Save(filesystem::path(path))) throw runtime_error("save "+path);
	// Read it back: every shape, look, colour, tangent and solid that was asked for.
	NifFile c; if (c.Load(filesystem::path(path))) throw runtime_error("load "+path);
	auto got = c.GetShapes(); if (got.size() != shapes) throw runtime_error("shapes "+path); unsigned i = 0, n = 0;
	for (auto* s : got) {
		auto k = looks[i++]; auto* sh = dynamic_cast<BSLightingShaderProperty*>(c.GetShader(s)); vector<Triangle> t; s->GetTriangles(t); n += t.size();
		if (!sh || sh->GetGlossiness() != k.gloss || sh->GetSpecularStrength() != k.spec || sh->IsDoubleSided() != k.both || (c.GetAlphaProperty(s) != nullptr) != k.cut || sh->HasGlowmap() != k.glow || (sh->bslspShaderType == 1) != !k.env.empty() || (!k.env.empty() && sh->environmentMapScale != k.shine)) throw runtime_error("look "+path);
		if (s->HasVertexColors() == k.far || sh->HasVertexColors() == k.far || !s->HasNormals() || !s->HasTangents()) throw runtime_error("vertex "+path);
	}
	if (n != want) throw runtime_error("triangles "+path);
	unsigned stand = 0; auto& h2 = c.GetHeader();
	for (unsigned b = 0; b < h2.GetNumBlocks(); b++) if (auto* l = h2.GetBlock<bhkListShape>(b)) stand = l->subShapeRefs.GetSize();
	if (stand != solids) throw runtime_error("solids "+path);
}

// A finished model given other solids: every drawn block, look and name is left as it stands in the file.
static void again() {
	string from = text(), to = text(); NifFile f; if (f.Load(filesystem::path(from))) throw runtime_error("load "+from);
	auto& hdr = f.GetHeader(); auto* root = f.GetRootNode(); if (!root) throw runtime_error("no root "+from);
	for (unsigned b = 0; b < hdr.GetNumBlocks(); b++) if (auto* o = hdr.GetBlock<NiAVObject>(b)) if (o != root && !o->collisionRef.IsEmpty()) throw runtime_error("a part has solids of its own "+from);
	if (!root->collisionRef.IsEmpty()) {
		unsigned id = root->collisionRef.index; root->collisionRef.Clear(); hdr.DeleteBlock(id);
		f.DeleteUnreferencedBlocks<bhkRefObject>();
	}
	for (auto& x : root->extraDataRefs) if (auto* e = hdr.GetBlock<BSXFlags>(x)) { unsigned id = x.index; (void)e; hdr.DeleteBlock(id); break; }
	unsigned solids = num(); solid(f, solids); if (f.Save(filesystem::path(to))) throw runtime_error("save "+to);
	NifFile c; if (c.Load(filesystem::path(to))) throw runtime_error("load "+to); unsigned stand = 0; auto& h2 = c.GetHeader();
	for (unsigned b = 0; b < h2.GetNumBlocks(); b++) if (auto* l = h2.GetBlock<bhkListShape>(b)) stand += l->subShapeRefs.GetSize();
	if (stand != solids) throw runtime_error("solids "+to);
}

template<typename T> static void put(const T& v) { cout.write((const char*)&v, sizeof(T)); }

// What a finished model draws, corner by corner in game units, and each solid it has, as model() takes them.
static void seen() {
	string from = text(); NifFile f; if (f.Load(filesystem::path(from))) throw runtime_error("load "+from); auto& hdr = f.GetHeader(); vector<Vector3> all;
	for (auto* s : f.GetShapes()) {
		auto* P = f.GetVertsForShape(s); vector<Triangle> t; s->GetTriangles(t); if (!P) throw runtime_error("corners "+from); auto m = s->GetTransformToParent();
		for (auto& q : t) for (auto k : {q.p1, q.p2, q.p3}) all.push_back(m.ApplyTransform((*P)[k]));
	}
	put((unsigned)all.size()); for (auto& v : all) put(v);
	vector<bhkListShape*> lists; for (unsigned b = 0; b < hdr.GetNumBlocks(); b++) if (auto* l = hdr.GetBlock<bhkListShape>(b)) lists.push_back(l);
	if (lists.size() > 1) throw runtime_error("two lists of solids "+from);
	if (lists.empty() && f.GetRootNode() && !f.GetRootNode()->collisionRef.IsEmpty()) throw runtime_error("solids of another writer "+from);
	put(lists.empty() ? 0u : (unsigned)lists[0]->subShapeRefs.GetSize());
	if (!lists.empty()) for (auto& r : lists[0]->subShapeRefs) {
		if (auto* t = hdr.GetBlock<bhkConvexTransformShape>(r.index)) {
			auto* box = hdr.GetBlock<bhkBoxShape>(t->shapeRef.index); if (!box) throw runtime_error("a solid of another kind "+from);
			put(0u); put((unsigned)box->GetMaterial()); for (int j = 0; j < 3; j++) put(t->xform[12+j]); put(box->dimensions.x*2); put(box->dimensions.y*2); put(box->dimensions.z*2);
			for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) put(t->xform[4*k+j]);
		} else if (auto* h = hdr.GetBlock<bhkConvexVerticesShape>(r.index)) { put(1u); put((unsigned)h->GetMaterial()); put((unsigned)h->verts.size()); for (auto& v : h->verts) { put(v.x); put(v.y); put(v.z); } }
		else throw runtime_error("a solid of another kind "+from);
	}
}

int main(int argc, char** argv) {
	try { unsigned n = num(); for (unsigned i = 0; i < n; i++) if (argc > 1 && string(argv[1]) == "seen") seen(); else if (argc > 1) again(); else model(); return 0; } catch (const exception& e) { cerr << e.what() << "\n"; return 1; }
}

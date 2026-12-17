# Dependencies and source boundaries

The reference host uses Linux x86-64, Python 3.12, Blender 4.3.2, GNU build tools and ImageMagick 6. See [requirements](../requirements.txt). Optional OIDN 0.2.1 uses the Linux x64 1.4.3 library in that package. RAW=1 avoids this path.

* [Three.js 0.174.0](https://github.com/mrdoob/three.js/tree/r174) and example controls and loaders use the [MIT licence](../viewer/web/THREE-LICENSE.txt).
* [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) comes from Poly Haven under CC0. The [download manifest](../tools/dependencies.json) pins both sky and browser components.
* [Recast v1.6.0](https://github.com/recastnavigation/recastnavigation/tree/6dc1667f580357e8a2154c28b7867bea7e8ad3a7) is used for navigation checks under its zlib licence.
* [nifly](https://github.com/ousnius/nifly/tree/108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515) is a GPL-3.0 dependency of the optional export helper. Build it locally. Review licence obligations before distributing linked executables.
* The [downstream project](https://github.com/jtattersall09403/skyrim-argonia) is needed for the current NIF reader and world registration. It is a separate checkout.

Study links are research references. Concept artwork, third-party game assets and downstream project contents are excluded. No new licence grant for the owner's work is implied.

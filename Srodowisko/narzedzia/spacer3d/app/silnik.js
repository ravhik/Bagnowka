// Łańcuch obrazu: N8AO (cienie kontaktowe) → UnrealBloom → ACES i sRGB → SMAA. Trzy poziomy jakości.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { N8AOPass } from 'n8ao';

export function postproces(renderer, scene, cam) {
  const c = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType })), ao = new N8AOPass(scene, cam, 4, 4), rp = new RenderPass(scene, cam), bl = new UnrealBloomPass(new THREE.Vector2(4, 4), .16, .55, 1), wy = new OutputPass(), sm = new SMAAPass();
  Object.assign(ao.configuration, { aoRadius: .55, distanceFalloff: .6, intensity: 2.4, halfRes: true, depthAwareUpsampling: true, gammaCorrection: false, transparencyAware: false, screenSpaceRadius: false }); ao.autoDetectTransparency = false;
  for (const p of [ao, rp, bl, wy, sm]) c.addPass(p);
  let poziom = 2;
  return {
    ao, bl,
    msaa(n) { if (ao.beautyRenderTarget.samples === n) return; ao.beautyRenderTarget.samples = n; ao.beautyRenderTarget.dispose(); },
    jakosc(q) { poziom = q; ao.beautyRenderTarget.samples = q === 2 ? 2 : 0; ao.beautyRenderTarget.dispose(); Object.assign(ao.configuration, q === 2 ? { aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10 } : { aoSamples: 8, denoiseSamples: 4, denoiseRadius: 10 }); for (const t of [c.renderTarget1, c.renderTarget2]) t.samples = 0; bl.enabled = q > 0; },
    rozmiar(w, h, pr) { c.setPixelRatio(pr); c.setSize(w, h); },
    rysuj(aoWl, eksp, wDomu) { ao.enabled = poziom > 0 && aoWl; rp.enabled = !ao.enabled; bl.threshold = (wDomu ? 2.6 : 1.3) / eksp; bl.strength = wDomu ? .09 : .14; bl.smoothWidth = .6; c.render(); },
  };
}

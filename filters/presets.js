// Named recipes that combine filters, tied to the corporate-culture metadata in assets/catalog.csv.
// applyPreset('heritage-parchment', img)      -> one look
// recommend(catalogRow)                        -> which presets suit this asset, with reasons
import { applyFilter } from './index.js';
import { randomize } from './glitch.js';

const V = (name, options) => ({ name, options });
const vig = (strength = 0.55) => V('vignette', { strength });

/**
 * id -> { label, description, steps | (ctx)=>steps, values[], phases[], tags[], domains[], animated }
 * values/phases use the names in the catalog (culture_values, history_phase). tags: 'login' (works behind a login form),
 * 'risk' (risk-management and market-condition scenes), 'brand' (needs brand colours via ctx.brand).
 */
export const presets = {
  'login-hero': { label: 'Login hero', description: 'Neutral, polished default for a login background: slight lift in contrast and a soft vignette.', steps: [V('adjust', { contrast: 1.06, saturation: 1.05 }), vig(0.5)], values: [], phases: [], tags: ['login'], domains: ['greek', 'plants', 'animals', 'art'] },
  'heritage-parchment': { label: 'Heritage parchment', description: 'Ink on aged parchment — "our story", founding and history timelines.', steps: [V('parchment', {}), vig(0.35)], values: ['heritage-and-tradition', 'wisdom-and-learning', 'trust-and-stability'], phases: ['origins-and-foundations', 'legacy-and-continuity'], tags: ['login'], domains: ['greek', 'art'] },
  'founding-sepia': { label: 'Founding sepia', description: 'Warm archival photograph look for origins and early milestones.', steps: [V('sepia', { fade: 0.18 }), vig(0.55)], values: ['heritage-and-tradition', 'resilience-and-endurance'], phases: ['origins-and-foundations', 'rebuilding-and-structure'], tags: ['login'], domains: ['greek', 'art'] },
  'wisdom-engraving': { label: 'Wisdom engraving', description: 'Copperplate engraving — learning, ethics and dialogue themes.', steps: [V('engraving', {})], values: ['wisdom-and-learning', 'integrity-and-ethics', 'dialogue-and-collaboration'], phases: ['emergence-and-institutions', 'peak-and-achievement'], tags: [], domains: ['greek', 'art'] },
  'craft-red-figure': { label: 'Craft: red-figure vase', description: 'Greek red-figure vase painting with a meander border — craftsmanship and heritage.', steps: [V('vasepainting', { mode: 'red-figure', border: true })], values: ['craftsmanship-and-quality', 'heritage-and-tradition', 'creativity-and-arts'], phases: ['origins-and-foundations', 'peak-and-achievement'], tags: [], domains: ['greek'] },
  'craft-black-figure': { label: 'Craft: black-figure vase', description: 'Greek black-figure vase painting with a meander border.', steps: [V('vasepainting', { mode: 'black-figure', border: true })], values: ['craftsmanship-and-quality', 'heritage-and-tradition'], phases: ['origins-and-foundations', 'emergence-and-institutions'], tags: [], domains: ['greek'] },
  'legacy-mosaic': { label: 'Legacy mosaic', description: 'Rebuilt from small tiles — many parts, one picture (teamwork, continuity).', steps: [V('mosaic', { palette: 'roman' })], values: ['teamwork-and-community', 'heritage-and-tradition', 'trade-and-value'], phases: ['legacy-and-continuity', 'expansion-and-reach'], tags: [], domains: ['greek', 'plants', 'animals'] },
  'values-stained-glass': { label: 'Values stained glass', description: 'Luminous panes with lead lines — values pages and ceremonial moments.', steps: [V('stainedglass', {})], values: ['integrity-and-ethics', 'creativity-and-arts', 'sustainability-and-nature'], phases: ['peak-and-achievement'], tags: [], domains: ['plants', 'animals', 'greek'] },
  'premium-gold': { label: 'Premium gold', description: 'Gold-leaf rendering — excellence, awards, leadership.', steps: [V('material', { material: 'gold' }), vig(0.5)], values: ['excellence-and-achievement', 'leadership-and-vision', 'craftsmanship-and-quality'], phases: ['peak-and-achievement'], tags: ['login'], domains: ['greek'] },
  'classic-marble': { label: 'Classic marble', description: 'Polished marble — trust, stability, institutions.', steps: [V('material', { material: 'marble' }), vig(0.4)], values: ['trust-and-stability', 'integrity-and-ethics', 'leadership-and-vision'], phases: ['emergence-and-institutions'], tags: ['login'], domains: ['greek'] },
  'bronze-heritage': { label: 'Bronze heritage', description: 'Aged bronze — endurance and craftsmanship.', steps: [V('material', { material: 'bronze' }), vig(0.5)], values: ['resilience-and-endurance', 'heritage-and-tradition', 'craftsmanship-and-quality'], phases: ['rebuilding-and-structure', 'expansion-and-reach'], tags: ['login'], domains: ['greek'] },
  'oil-classic': { label: 'Oil classic', description: 'Oil-painting finish — creativity, growth, ambition.', steps: [V('oilpaint', {}), vig(0.4)], values: ['creativity-and-arts', 'growth-and-renewal', 'freedom-and-ambition'], phases: ['peak-and-achievement'], tags: ['login'], domains: ['plants', 'animals', 'art', 'greek'] },
  'watercolor-soft': { label: 'Watercolour soft', description: 'Soft washes — sustainability, nature, wellbeing.', steps: [V('watercolor', {})], values: ['sustainability-and-nature', 'growth-and-renewal', 'creativity-and-arts'], phases: [], tags: [], domains: ['plants', 'animals'] },
  'sketch-notebook': { label: 'Sketch notebook', description: 'Hand-drawn pencil sketch — learning and curiosity.', steps: [V('sketch', {})], values: ['wisdom-and-learning', 'innovation-and-curiosity'], phases: ['origins-and-foundations'], tags: [], domains: ['greek', 'plants', 'animals'] },
  'print-newsprint': { label: 'Newsprint halftone', description: 'Newspaper halftone — announcements, trade and reach.', steps: [V('halftone', {})], values: ['trade-and-value', 'dialogue-and-collaboration'], phases: ['expansion-and-reach'], tags: [], domains: ['greek', 'plants', 'animals'] },
  'print-cmyk': { label: 'CMYK print', description: 'Four-colour halftone print — creativity and freedom.', steps: [V('halftone', { mode: 'cmyk' })], values: ['creativity-and-arts', 'freedom-and-ambition'], phases: [], tags: [], domains: ['plants', 'animals', 'art'] },
  'pop-comic': { label: 'Pop comic', description: 'Bold comic outlines — transformation and fun moments.', steps: [V('comic', {})], values: ['freedom-and-ambition', 'transformation-and-change', 'innovation-and-curiosity'], phases: [], tags: [], domains: ['greek', 'animals'] },
  'innovation-neon': { label: 'Innovation neon', description: 'Neon cyberpunk grade — innovation, the future of the business.', steps: [V('cyberpunk', {})], values: ['innovation-and-curiosity', 'transformation-and-change', 'freedom-and-ambition'], phases: ['expansion-and-reach'], tags: ['login'], domains: ['greek', 'plants', 'animals', 'art'] },
  'innovation-glitch': { label: 'Innovation glitch (animated)', description: 'Randomised digital glitch hits — pass `frame` per frame; `seed` changes the look.', steps: (ctx) => [V('glitch', { ...randomize(ctx.seed, { amount: 0.6 }), burstChance: 0.6, frame: ctx.frame })], values: ['innovation-and-curiosity', 'transformation-and-change'], phases: [], tags: ['login'], domains: ['greek', 'plants', 'animals', 'art'], animated: true },
  'tech-blueprint': { label: 'Tech blueprint', description: 'Technical drawing — process, trust and risk views.', steps: [V('blueprint', {})], values: ['innovation-and-curiosity', 'trust-and-stability', 'risk-awareness-and-resilience'], phases: [], tags: ['risk'], domains: ['greek', 'plants', 'animals', 'art'] },
  'tech-neon-wireframe': { label: 'Neon wireframe', description: 'Glowing wireframe on dark — monitoring and market dashboards.', steps: [V('blueprint', { mode: 'neon' })], values: ['innovation-and-curiosity', 'risk-awareness-and-resilience'], phases: [], tags: ['risk'], domains: ['greek', 'plants', 'animals', 'art'] },
  'risk-signal': { label: 'Risk signal', description: 'Navy-and-amber duotone with a heavy vignette — risk-management and market-condition scenes.', steps: [V('duotone', { shadow: '#0b132b', highlight: '#ff9f1c', contrast: 1.2 }), vig(0.75)], values: ['risk-awareness-and-resilience', 'trade-and-value', 'resilience-and-endurance'], phases: [], tags: ['risk'], domains: ['greek', 'plants', 'animals', 'art'] },
  'low-poly-future': { label: 'Low-poly future', description: 'Faceted low-poly rebuild — transformation and new directions.', steps: [V('lowpoly', {})], values: ['transformation-and-change', 'innovation-and-curiosity'], phases: [], tags: [], domains: ['plants', 'animals', 'greek'] },
  'brand-duotone': { label: 'Brand duotone', description: 'Two brand colours (ctx.brand = { shadow, highlight }); defaults to navy and gold.', steps: (ctx) => [V('duotone', { shadow: ctx.brand?.shadow || '#14213d', highlight: ctx.brand?.highlight || '#fca311' }), vig(0.45)], values: [], phases: [], tags: ['login', 'brand'], domains: ['greek', 'plants', 'animals', 'art'] },
  'brand-recolor': { label: 'Brand recolour', description: 'Maps tone through your brand palette (ctx.brand = { palette: [...] }).', steps: (ctx) => [V('recolor', { palette: ctx.brand?.palette || ['#0b132b', '#1c7c54', '#f2e8cf'] })], values: [], phases: [], tags: ['brand'], domains: ['greek', 'plants', 'animals', 'art'] },
  // Colour and blur looks. Picked by hand: with no values/phases/tags/domains, recommend() never suggests them.
  'blurred-backdrop': { label: 'Blurred backdrop', description: 'Strong Gaussian blur, slightly darkened — a quiet background for text or cards.', steps: [V('gaussianBlur', { radius: 18 }), V('adjust', { brightness: -18 }), vig(0.35)], values: [], phases: [], tags: [], domains: [] },
  'soft-focus': { label: 'Soft focus', description: 'Gentle glow that keeps the detail — portraits and flowers.', steps: [V('gaussianBlur', { radius: 8, strength: 0.45 }), V('adjust', { contrast: 1.05 })], values: [], phases: [], tags: [], domains: [] },
  'cinematic': { label: 'Cinematic', description: 'Teal shadows and warm highlights, as in film trailers.', steps: [V('colorGrade', { style: 'tealOrange' }), vig(0.45)], values: [], phases: [], tags: [], domains: [] },
  'golden-hour': { label: 'Golden hour', description: 'Warm late-afternoon light.', steps: [V('colorGrade', { style: 'goldenHour' }), vig(0.3)], values: [], phases: [], tags: [], domains: [] },
  'moonlit-night': { label: 'Moonlit night', description: 'Turns a daytime picture into a cool blue night scene.', steps: [V('colorGrade', { style: 'moonlight' }), vig(0.6)], values: [], phases: [], tags: [], domains: [] },
  'vintage-film': { label: 'Vintage film', description: 'Faded colour print with lifted blacks.', steps: [V('colorGrade', { style: 'vintageFilm' }), vig(0.35)], values: [], phases: [], tags: [], domains: [] },
  'color-pop': { label: 'Colour pop', description: 'Keeps the subject colour (a guess) and turns the rest black-and-white.', steps: [V('colorPop', {})], values: [], phases: [], tags: [], domains: [] },
  'thermal-camera': { label: 'Thermal camera', description: 'Heat-map colours from dark violet to yellow.', steps: [V('falseColor', { map: 'thermal' })], values: [], phases: [], tags: [], domains: [] },
};

export function listPresets() {
  return Object.entries(presets).map(([id, p]) => ({ id, label: p.label, description: p.description, tags: p.tags, animated: !!p.animated }));
}

/** Resolves the filter steps for a preset. ctx = { frame, seed, brand }. */
export function presetSteps(id, ctx = {}) {
  const p = presets[id];
  if (!p) throw new Error(`Unknown preset "${id}". Use one of: ${Object.keys(presets).join(', ')}`);
  return typeof p.steps === 'function' ? p.steps({ frame: 0, seed: 1, ...ctx }) : p.steps;
}

export function applyPreset(id, img, ctx = {}) {
  return presetSteps(id, ctx).reduce((cur, s) => applyFilter(s.name, cur, s.options || {}), img);
}

const split = (v) => (v || '').split(';').map((s) => s.trim()).filter(Boolean);

/**
 * Suggests presets for a catalog row (an object with the columns of assets/catalog.csv).
 * Returns [{ id, score, why: [...] }] best first.
 */
export function recommend(row, { limit = 4, brand = false } = {}) {
  const values = split(row.culture_values), phase = row.history_phase || '', scenarios = split(row.scenarios), login = row.login_screen_fit || '';
  const domain = row.domain || '', cls = row.class_path || '', hazard = !!row.terrain_hazard || scenarios.includes('risk-management');
  const out = [];
  for (const [id, p] of Object.entries(presets)) {
    let score = 0; const why = [];
    if (p.tags.includes('brand') && !brand) continue;
    const vm = p.values.filter((v) => values.includes(v)); if (vm.length) { score += 2 * vm.length; why.push(`values: ${vm.join(', ')}`); }
    if (phase && p.phases.includes(phase)) { score += 1.5; why.push(`history phase: ${phase}`); }
    if (hazard && p.tags.includes('risk')) { score += 10; why.push('hazard terrain → risk-management / market-conditions scene'); }
    else if (!hazard && p.tags.includes('risk')) score -= 3;
    if (login === 'primary' && p.tags.includes('login')) { score += 3; why.push('works behind a login form (primary portrait)'); }
    else if (login === 'candidate' && p.tags.includes('login')) { score += 2; why.push('login candidate'); }
    if (p.domains.length && domain && p.domains.includes(domain)) score += 0.5;
    if (/vase|red-figure|black-figure/.test(cls) && p.id.startsWith('craft-')) { score += 4; why.push('Greek vase'); }
    if (/portraits|sculpture/.test(cls) && ['wisdom-engraving', 'classic-marble', 'premium-gold'].includes(id)) { score += 1.5; why.push('portrait/sculpture'); }
    if (/^plants|^animals/.test(cls) && ['watercolor-soft', 'oil-classic', 'values-stained-glass'].includes(id)) { score += 1.5; why.push('nature subject'); }
    if (p.id === 'login-hero') score += 0.5;
    if (score > 0) out.push({ id, score: Math.round(score * 100) / 100, why });
  }
  return out.sort((a, b) => b.score - a.score).slice(0, limit);
}

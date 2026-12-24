# Artificial intelligence and geometric mathematics

Two kinds of asset for each topic: **historical images** from keyless open collections, and **original SVG artwork** drawn by `tools/aigeo_kit.py`.

| Topic | Historical images | Original SVG files |
|---|---|---|
| Artificial intelligence | 34 in `assets/ai/` | 76 in `assets/ai_kit/` |
| Geometric mathematics | 50 in `assets/geometry/` | 151 in `assets/geometry_kit/` |

## Preview

<img src="assets/ai_kit/desktop/neural-network--ink.svg" width="280"> <img src="assets/geometry_kit/desktop/icosahedron--ink.svg" width="280">

<img src="assets/ai_kit/loops/network-signals--ink.svg" width="280"> <img src="assets/geometry_kit/loops/spin-truncated-icosahedron--blueprint.svg" width="280">

## Kit folders

| Folder | What it holds |
|---|---|
| `elements/` | Transparent 1000x1000 layers, each in a version for dark (`--ink`) and light (`--paper`) backgrounds |
| `desktop/` | 1920x1080 login backgrounds: art on the right, left side free for a form |
| `mobile/` | 1080x1920 backgrounds: art on top, form at the bottom |
| `loops/` | Animated 1920x1080 SVG that plays in a browser with no script |

Four colour themes are used: `ink`, `paper`, `lime` and `blueprint`. `kit.json` and `kit.csv` in each kit list every file with its culture values and suggested use.

## Before you use them

- **AI artwork is illustrative.** The networks, attention pattern, clusters and curves are drawn to explain ideas. They are not output from a real model.
- **Geometry** solids, constructions and fractals are computed from their definitions. Solids are shown in parallel projection.
- **Historical AI images** show automata, calculating machines, computers and robots up to recent decades. There is no photography of present-day AI systems.
- **Rights:** the SVG artwork is original to this project and includes no third-party material. Historical images keep their source licence, listed in `assets/catalog.csv`; Library of Congress items state *no known restrictions*, which is not a CC0 dedication.
- **Using SVG:** for tools that need pixels, open the file in a browser or convert it at any size. The `filters/` modules work once it is drawn to a canvas.

## AI motifs

| Name | Topic | Description | Culture values |
|---|---|---|---|
| `neural-network` | models | Feed-forward neural network | innovation-and-curiosity, teamwork-and-community |
| `deep-network` | models | Deeper network | innovation-and-curiosity, transformation-and-change |
| `attention-map` | models | Lower-triangular attention pattern | innovation-and-curiosity, wisdom-and-learning |
| `convolution` | models | Filter window and resulting feature map | innovation-and-curiosity, craftsmanship-and-quality |
| `decision-tree` | models | Decision tree with one path lit | leadership-and-vision, trust-and-stability |
| `diffusion-steps` | models | Noise resolving into a shape | creativity-and-arts, transformation-and-change |
| `gradient-descent` | learning | Optimiser path across contour lines | growth-and-renewal, excellence-and-achievement |
| `embedding-clusters` | learning | Points grouped in an embedding space | dialogue-and-collaboration, wisdom-and-learning |
| `decision-boundary` | learning | Two spirals separated by a classifier | excellence-and-achievement, innovation-and-curiosity |
| `agent-loop` | learning | Agent and environment feedback loop | dialogue-and-collaboration, growth-and-renewal |
| `knowledge-graph` | data | Linked knowledge graph | dialogue-and-collaboration, wisdom-and-learning |
| `social-graph` | data | Dense network of connections | teamwork-and-community, dialogue-and-collaboration |
| `data-pipeline` | data | Data streams entering a model and leaving as outputs | transformation-and-change, trust-and-stability |
| `token-stream` | data | Text as a stream of tokens | dialogue-and-collaboration, innovation-and-curiosity |
| `ai-chip` | hardware | Processor with circuit traces | trust-and-stability, excellence-and-achievement |
| `assistant-robot-1` | characters | Original robot character 1 | dialogue-and-collaboration, teamwork-and-community |
| `assistant-robot-2` | characters | Original robot character 2 | dialogue-and-collaboration, teamwork-and-community |
| `assistant-robot-3` | characters | Original robot character 3 | dialogue-and-collaboration, teamwork-and-community |
| `network-signals` (animated) | loop | Signals travelling through a network | innovation-and-curiosity, teamwork-and-community |
| `graph-ripples` (animated) | loop | Ripples across a knowledge graph | dialogue-and-collaboration, wisdom-and-learning |
| `descent-run` (animated) | loop | A point following the optimiser path | growth-and-renewal, excellence-and-achievement |
| `attention-scan` (animated) | loop | A scan moving down an attention pattern | innovation-and-curiosity, wisdom-and-learning |

## Geometry motifs

| Name | Topic | Description | Culture values |
|---|---|---|---|
| `tetrahedron` | solids | Shaded tetrahedron | craftsmanship-and-quality, trust-and-stability |
| `cube` | solids | Shaded cube | craftsmanship-and-quality, trust-and-stability |
| `octahedron` | solids | Shaded octahedron | craftsmanship-and-quality, trust-and-stability |
| `dodecahedron` | solids | Shaded dodecahedron | craftsmanship-and-quality, trust-and-stability |
| `icosahedron` | solids | Shaded icosahedron | craftsmanship-and-quality, trust-and-stability |
| `cuboctahedron` | solids | Shaded cuboctahedron | craftsmanship-and-quality, trust-and-stability |
| `icosidodecahedron` | solids | Shaded icosidodecahedron | craftsmanship-and-quality, trust-and-stability |
| `truncated-icosahedron` | solids | Shaded truncated icosahedron | craftsmanship-and-quality, trust-and-stability |
| `dodecahedron-wireframe` | solids | Wireframe dodecahedron | innovation-and-curiosity, wisdom-and-learning |
| `icosahedron-wireframe` | solids | Wireframe icosahedron | innovation-and-curiosity, wisdom-and-learning |
| `truncated-icosahedron-wireframe` | solids | Wireframe truncated icosahedron | innovation-and-curiosity, wisdom-and-learning |
| `icosidodecahedron-wireframe` | solids | Wireframe icosidodecahedron | innovation-and-curiosity, wisdom-and-learning |
| `stella-octangula` | solids | Stellated octahedron | excellence-and-achievement, craftsmanship-and-quality |
| `torus` | surfaces | Torus mesh | innovation-and-curiosity, teamwork-and-community |
| `mobius-strip` | surfaces | Möbius strip | transformation-and-change, innovation-and-curiosity |
| `saddle` | surfaces | Saddle surface (hyperbolic paraboloid) | transformation-and-change, wisdom-and-learning |
| `sphere` | surfaces | Sphere mesh | trust-and-stability, teamwork-and-community |
| `wave-surface` | surfaces | Radial wave surface | growth-and-renewal, innovation-and-curiosity |
| `hyperboloid` | surfaces | Ruled hyperboloid made of straight lines | craftsmanship-and-quality, trust-and-stability |
| `golden-spiral` | curves | Fibonacci squares and quarter-circle spiral | growth-and-renewal, excellence-and-achievement |
| `phyllotaxis` | curves | Golden-angle seed pattern | growth-and-renewal, teamwork-and-community |
| `lissajous` | curves | Lissajous figures, 3:4 | creativity-and-arts, innovation-and-curiosity |
| `spirograph` | curves | Hypotrochoid rosettes | creativity-and-arts, craftsmanship-and-quality |
| `rose-curves` | curves | Seven-petal rose curves | creativity-and-arts, growth-and-renewal |
| `koch-snowflake` | fractals | Koch snowflakes | growth-and-renewal, innovation-and-curiosity |
| `sierpinski` | fractals | Sierpinski triangle | growth-and-renewal, craftsmanship-and-quality |
| `dragon-curve` | fractals | Dragon curve | transformation-and-change, innovation-and-curiosity |
| `pythagoras-tree` | fractals | Pythagoras tree | growth-and-renewal, teamwork-and-community |
| `pythagorean-theorem` | constructions | 3-4-5 right triangle with unit squares | wisdom-and-learning, trust-and-stability |
| `equilateral-triangle` | constructions | Euclid's first construction | wisdom-and-learning, trust-and-stability |
| `circle-rosette` | constructions | Hexagonal circle construction | teamwork-and-community, craftsmanship-and-quality |
| `ellipse-foci` | constructions | Ellipse with its two foci | dialogue-and-collaboration, trust-and-stability |
| `thales-theorem` | constructions | Right angles in a semicircle | wisdom-and-learning, trust-and-stability |
| `nine-point-circle` | constructions | Nine-point circle of a triangle | excellence-and-achievement, wisdom-and-learning |
| `rhombic-tiling` | tilings | Rhombille tiling that reads as cubes | teamwork-and-community, craftsmanship-and-quality |
| `octagon-square-tiling` | tilings | Truncated square tiling (4.8.8) | teamwork-and-community, trust-and-stability |
| `spin-cube` (animated) | loop | Rotating cube | innovation-and-curiosity, craftsmanship-and-quality |
| `spin-dodecahedron` (animated) | loop | Rotating dodecahedron | innovation-and-curiosity, craftsmanship-and-quality |
| `spin-icosahedron` (animated) | loop | Rotating icosahedron | innovation-and-curiosity, craftsmanship-and-quality |
| `spin-truncated-icosahedron` (animated) | loop | Rotating truncated icosahedron | innovation-and-curiosity, craftsmanship-and-quality |
| `turning-phyllotaxis` (animated) | loop | Slowly turning seed pattern | growth-and-renewal, teamwork-and-community |
| `turning-rosette` (animated) | loop | Slowly turning circle construction | teamwork-and-community, craftsmanship-and-quality |
| `drawing-spiral` (animated) | loop | Golden spiral drawing itself | growth-and-renewal, excellence-and-achievement |

Historical images are listed by theme in `TOPICS_GALLERY.md`.

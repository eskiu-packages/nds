# Changelog

All notable changes to this package are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.4.0] - 2026-12-31

This version breaks code and files that use the particle reader, the names of the text
commands or the level of the synthesizer. The other modules are unchanged. The old names of
`<nds/spl>` leave without a version that marks them as deprecated first, an exception to
the stability rules.

### Added

- `nds_charmap_gen4`: the character table of Diamond, Pearl, Platinum, HeartGold and
  SoulSilver, so Gen 4 texts read without a file of your own.

### Changed

- **Text (breaking).** `NdsText_text` with `NDS_TEXT_CONTROLS` writes the control codes with
  the names of the Tallgrass tools and colons between the arguments:

  | Before | Now |
  |---|---|
  | `{STRVAR_1 1, 2, 0}` (also `_3`, `_4`, `_34`) | `{var:0101:2:0}`: the whole command in hex, then the arguments |
  | `{YESNO 1}`, `{PAUSE 30}`, `{WAIT 1}` | `{icon:1}`, `{pause:30}`, `{notice:1}` |
  | `{CURSOR_X 8}`, `{CURSOR_Y 8}` | `{x:8}`, `{y:8}` |
  | `{ALN_CENTER}`, `{ALN_RIGHT}` | `{center}`, `{right}` |
  | `{COLOR 3}`, `{SIZE 200}` | `{color:3}`, `{size:200}` |
  | `{CMD_1234 7}`, `{UNK_207}`, `{UNK_208}`, `{UNK_FF02}` | `{command:1234:7}`, `{command:0207}`, `{command:0208}`, `{command:FF02}` |

  The commands `05xx` and `06xx` also insert a stored text and are written `{var:...}`.
  *What to do:* change what searches for the old names. Code that reads the items
  (`t.item`, `t.arg`) and `NDS_TEXT_PLAIN` need no change.
- **Text (breaking).** `nds_charmap_read` no longer stops at a line that starts with
  `// Function codes`. *What to do:* nothing, unless your table maps codes below `0E00` to
  one character after that line: remove those lines.
- **Text (breaking).** `NDS_TEXT_CLEAR` and `NDS_TEXT_SCROLL` were the wrong way around: code
  `25BC` waits and clears the box, and `25BD` waits and scrolls one line. `NdsText_text` still
  writes them `\r` and `\f`. *What to do:* if your code tells one kind from the other, swap them.
- **Particles (breaking).** `NdsSpl_json` and `NdsSpl_write_json` write
  `"format": "tallgrass-spl-2"`, the format the Tallgrass engine reads now, with its new
  keys and indented. *What to do:* convert the `.spa` files again and use a Tallgrass
  engine that reads version 2; no engine reads both. Readers of your own need the new keys.
- **Particles (breaking).** The structs have the names of that format. An emitter's values are
  in the resource itself, and each force has its own struct in place of the `fields` list:

  | Before | Now |
  |---|---|
  | `r.e.gen_count`, `r.e.gen_interval`, `r.e.start_frame` | `r.particles_per_burst`, `r.burst_interval`, `r.start_delay` |
  | `r.e.draw_type`, `r.e.circle_axis`, `r.e.axis` | `r.draw`, `r.shape_axis`, `r.direction` |
  | `r.e.init_velocity_from_position`, `r.e.init_velocity_along_axis` | `r.outward_speed`, `r.direction_speed` |
  | `r.e.base_scale`, `r.e.aspect`, `r.e.directional_scale` | `r.scale`, `r.width_ratio`, `r.side_stretch` |
  | `r.e.base_alpha`, `r.e.air_resistance`, `r.e.loop_frame` | `r.opacity`, `r.speed_retention`, `r.loop_frames` |
  | `r.e.random_base_scale`, `r.e.random_particle_life`, `r.e.random_init_velocity` | `r.scale_variation`, `r.life_variation`, `r.speed_variation` |
  | `r.e.initial_rotation`, `r.e.rotation_min`, `r.e.rotation_max` | `r.start_angle`, `r.spin_min`, `r.spin_max` |
  | `r.e.scale_anim_direction`, `r.e.directional_polygon_center` | `r.animated_sides`, `r.orient_by_position` |
  | `r.e.texture_repeat_s` / `_t`, `r.e.reverse_s` / `_t`, `r.e.offset_x` / `_y` | `r.texture_repeat[]`, `r.texture_mirror[]`, `r.quad_offset[]` |
  | `r.e.flags` | one field per flag, such as `r.follow_emitter`, `r.spins`, `r.hide_parents` |
  | `r.scale`, `r.color`, `r.alpha`, `r.tex_anim`, `r.child` | `r.scale_change`, `r.color_change`, `r.opacity_change`, `r.texture_change`, `r.children`, each with its `has_` flag |
  | `r.fields[k]`: gravity, random, magnet | `r.constant_push`, `r.random_push`, `r.pull` |
  | `r.fields[k]`: spin, collision, convergence | `r.orbit`, `r.floor`, `r.approach` |

  The fields not listed keep their name (`position`, `radius`, `color`, `texture`...).
  `SPL_FIELD_*` is gone, the shapes are `SPL_SHAPE_CIRCLE`, `_EVEN_CIRCLE`, `_SPHERE`,
  `_CYLINDER` and `_HALF_SPHERE_SURFACE`, and the other options have constants too. The offset
  mode and the collision's global flag are gone: the engine does not use them. Scales and the
  width ratio are signed.
- **Sound (breaking).** The synthesizer uses the driver's tables as they are in the games'
  ROMs. Volumes fall twice as fast (40 log10 in place of 20 log10), a released voice ends when
  the sum of its volumes reaches silence, the square waves and the noise play at full level
  and the noise at the square wave's sample rate, and the mix is no longer halved. *What to
  do:* render again the sounds you keep, and check your volumes: quiet notes are quieter and
  loud ones louder.
- **Sound (breaking).** `SdatPlayer_render_f32` no longer clips, so it can give values past
  -1..1. *What to do:* lower or limit them before they reach a device. `SdatPlayer_render` and
  the functions that give 16-bit samples still clip.
- `spl_read` refuses an archive whose resources have an option without a known meaning.
- `compare_text.py` compares the control codes too and uses the package's character table
  (`--charmap` and `--same` are gone).

### Fixed

- `spl_read`: a texture that takes the texels of an earlier one reads them.
- A corrupt model or particle file no longer fills the memory or the stack, or never ends: `mesh()`
  refuses blends of over 4096 terms and nodes nested over 256 deep, `nds_mat_inverse` always ends,
  and `spl_read` refuses textures over 1024 pixels. Text and model files whose records all point
  at the same data are errors.
- A corrupt sequence whose track never rests no longer takes minutes to play: the track ends.
- `NdsSpl_json` escapes the name it is given.

## [0.3.2]

### Fixed

- `sdat_strm` refuses a stream of empty blocks, which it walked for seconds or minutes, and a
  name in an SDAT takes 255 bytes at most.

## [0.3.1]

### Changed

- The package moved to the eskiu-packages organization; the old URL redirects. The sources are split into files by topic. No API change.

## [0.3.0]

### Changed

- `<nds/sdat>`: the synthesizer mixes a span of samples at a time (the samples up to
  the next driver frame), voice by voice, with up to four PCM voices in one loop and
  no per-sample end-of-wave checks where a voice cannot reach its end. The output is
  unchanged, sample for sample, in any block size; rendering takes about 30% less time
  (19.6 against 27.5 ns a frame on Black 2's battle themes on an Apple M-series Mac).
- `<nds/model>`: `nsbmd_read` reads the model's nodes, inverse bind matrices and the
  drawing state of its materials (colors, alpha, culling, texture flags and matrix)
  along with the triangles it gave before; `NdsMaterial` and `NdsModel` have new
  fields. The test model has three nodes, a skinning blend and full material records.

### Added

- `<nds/model>`: `nsbmd_open` and `nsbmd_count` for every model of a file;
  `NdsModel_mesh`, the model posed as the DS draws it (node matrices, the matrix stack,
  skinning, scale commands) with a joint tree built from the matrix chains and up to
  four joints and weights a vertex (`NdsMesh`, `NdsJoint`, `NdsMeshVertex`,
  `NdsPrim`); `NdsNode`, `NdsMat` and the matrix helpers (`nds_mat_*`,
  `nds_pivot_matrix`, `nds_basis_matrix`).
- `<nds/anim>`: BCA joint, BTA texture SRT, BTP texture pattern and BMA material color
  animations (`nds_anim_read`, `NdsAnimFile`), as curves sampled every 1, 2 or 4 frames
  and read at any frame (`NdsCurve`).
- `<nds/gltf>`: `nds_gltf_write`, a model to glTF 2.0 with its skin, unlit materials,
  PNG textures and joint animations; texture SRT and color animations as
  `KHR_animation_pointer` channels and, with pattern animations, in the JSON side files
  the Tallgrass engine reads (`.uvanims.json`, `.patterns.json`, `.matanims.json`).
- `<nds/spl>`: SPL particle archives (`spl_read`, `NdsSpl`): emitters, scale, color,
  alpha and texture animations, child particles, fields and textures; `NdsSpl_json` and
  `NdsSpl_write_json` write the Tallgrass engine's open particle format.
- Tools: `nitro_gltf.esk` with `compare_gltf.py` (against apicula), `spl_json.esk`
  with `compare_spl.py` (against the Tallgrass engine's converter).
- Tests: `anim3d`, `gltf` and `spl`, with synthetic BCA, BTA, BTP, BMA and SPA files;
  the new readers in the `corrupt` test.
- Docs: `models.md`.
- Tools: `bench_sdat.py` with `sdat_bench.esk` and `sdat_bench.rs`, which time the
  synthesizer against the Tallgrass engine's on the same sequences and compare a hash
  of both outputs.
- Tests: a synthetic sequence of five and six voice chords (`SEQ_CHORD` in
  `test.sdat`, rendered by the engine), checked whole and in blocks of 1 to 9 frames.

## [0.2.0]

### Added

- `<nds/graphics>`: NANR and NMAR cell animations (`nanr_read`, `NdsAnims`,
  `NdsAnimFrame` with duration, translation, rotation and scale; `frame_at` by loop
  mode; `render` for every frame of a sequence), `NdsCells_draw_frame` and
  `NdsCells_frame_bounds`, and NMCR multi-cells (`nmcr_read`, `NdsMultiCells`,
  `draw` and `bounds` at a tick).
- `<nds/sdat>`: SSAR sequence archives (`Sdat_ssar_count`, `_name`, `_find`,
  `_entries`, `_entry`, `_entry_name`, `_entry_find`, `SdatPlayer_open_ssar`,
  `Sdat_render_ssar`) with the two-level SYMB names, and STRM streams (`sdat_strm`,
  `Sdat_stream`, `Sdat_strm_count`, `_name`, `_find`, `SdatStream`) in PCM8, PCM16
  and IMA-ADPCM blocks.
- `<nds/text>`: Gen 4 and Gen 5 message files (`gen4_text_read`, `gen5_text_read`,
  `nds_text_read`), the 9-bit form of both, control codes kept as tagged items, UTF-8
  output (`NdsText_text`). Gen 4 characters go through a character table the caller
  loads (`NdsCharmap`, `nds_charmap_load`, `nds_charmap_read`, one `HHHH=c` line per
  code); the package ships none.
- Tools: `compare_anims.py` with `anim_dump.esk`, `compare_text.py` with
  `text_dump.esk`, `sdat_check.esk`; `gen_test_data.py --only` and synthetic SSAR,
  STRM, NANR, NMAR, NMCR and message files with their tests (`anims`, `sdat_arc`,
  `text`), and the new readers in the `corrupt` test.
- README: a Sources section naming the public descriptions each new reader follows.

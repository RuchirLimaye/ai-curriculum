# 06 - Dataset Engineering — Cheatsheet

- **Group split:** Split by `video_id`/`scene_id`, never by random frame
- **Small objects:** Tile 4K frames (SAHI) instead of downsampling to 640px
- **Hard negatives:** Feed production false positives back into training

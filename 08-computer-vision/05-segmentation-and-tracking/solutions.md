# 05 - Segmentation & Tracking — Solutions

1. Semantic = per-pixel class only; Instance = per-object masks for countable things; Panoptic = unified stuff (road/sky) + things (cars/people).
2. Occluded objects drop in detector confidence; ByteTrack uses them in stage 2 to bridge occlusions without spawning new false tracks.

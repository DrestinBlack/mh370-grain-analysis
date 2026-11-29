#!/usr/bin/env bash
set -eu
# Run from the unpacked bundle root; pass the directory containing the three MP4s.
videos_dir=${1:?Pass the video directory path}
mkdir -p work
for name in satellite satellite_2d; do
    ffmpeg -y -loglevel error -i "$videos_dir/$name.mp4" -vf "select='not(mod(n,4))',extractplanes=y" -frames:v 277 -fps_mode passthrough -f rawvideo "work/$name.y"
done
ffmpeg -y -loglevel error -i "$videos_dir/drone.mp4" -vf extractplanes=u -frames:v 1489 -f rawvideo work/drone.cb

#!/bin/sh
# One small clip for "See her in your room" on good-company/story-corner.html, 2026-12-29. Dr. O: let the visitor pull up her augmented reality while they listen.
# It takes the pair of videos ar.html already uses (the color one and its white-on-black cutout), trims the empty sides, and puts one above the other, so the two can never slip apart. No sound.
# Use:  tools/make-story-room-clip.sh cressida 600:720:380:0     (name, then width:height:left:top of the part the companion moves in; both sizes even)
# Then add to that companion's series in good-company/stories.json:   "room": { "clip": "video/story-room/cressida_v1.mp4", "glow": true }     glow only for a ghost
set -e
cd "$(dirname "$0")/../good-company/video"
ffmpeg -v error -y -i "$1-ar-color.mp4" -i "$1-ar-matte.mp4" -filter_complex "[0:v]crop=$2[c];[1:v]crop=$2[m];[c][m]vstack,format=yuv420p" -an -c:v libx264 -profile:v main -preset slow -crf 24 -g 48 -movflags +faststart "story-room/$1_v${3:-1}.mp4"
ls -la "story-room/$1_v${3:-1}.mp4"

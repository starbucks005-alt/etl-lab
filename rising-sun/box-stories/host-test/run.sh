#!/bin/bash
# Usage: run.sh <libhelix-mp3 src folder> <preview server.js>      Needs g++, node, curl and OpenSSL's headers. Builds in a temporary folder.
set -e; here=$(cd "$(dirname "$0")" && pwd); H=$1; T=$(mktemp -d); mkdir $T/card
gcc -O2 -w -c -I$H/pub -I$H/real $H/*.c $H/real/*.c 2>$T/err || { cat $T/err | head -20; exit 1; }; mv *.o $T
g++ -std=c++17 -O1 -g -fsanitize=address,undefined -Wall -I$H/pub $here/test.cpp $T/*.o -lcrypto -o $T/test
CUT=1 node $2 $here/../../.. 8124 > $T/out & S=$!; trap "kill $S" EXIT
for i in $(seq 50); do [ -s $T/out ] && break; sleep 0.2; done
# the website looks at each recording once before it is offered, a few at a time
for i in 1 2 3 4 5 6; do curl -s 'http://127.0.0.1:8124/.netlify/functions/story-box?catalog=1' >/dev/null; done
J=$(cat $T/out); g() { echo "$J" | sed "s/.*\"$1\":\"\([^\"]*\)\".*/\1/"; }
now=$(date -u +%H); $T/test http://127.0.0.1:8124 $(g id) $(g key) $(g code) $T/card $(( ((12 - 10#$now + 24) % 24) * 3600000 )) $(( ((2 - 10#$now + 24) % 24) * 3600000 ))

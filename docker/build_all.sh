#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for id in $(cat slice.txt); do
  suffix=${id//__/_1776_}
  base="swebench/sweb.eval.x86_64.${suffix}:latest"
  # The Python Docker SDK used by the official scorer otherwise tries arm64.
  if ! docker image inspect "$base" >/dev/null 2>&1; then
    docker pull --platform linux/amd64 "$base"
  fi
  if docker image inspect "fh-${suffix}" >/dev/null 2>&1; then
    echo "Already built: $id"
    continue
  fi
  docker build --platform linux/amd64 --build-arg "BASE=$base" \
    -t "fh-${suffix}" -f docker/Dockerfile.agent docker
done

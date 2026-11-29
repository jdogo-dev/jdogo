#!/usr/bin/env bash
set -euo pipefail

: "${REGISTRY_HTTP_URL:?REGISTRY_HTTP_URL is required}"
: "${IMAGE_NAME:?IMAGE_NAME is required}"
: "${REGISTRY_USER:?REGISTRY_USER is required}"
: "${REGISTRY_PASS:?REGISTRY_PASS is required}"

KEEP_COUNT="${KEEP_COUNT:-2}"
DRY_RUN="${DRY_RUN:-false}"
REGISTRY_HTTP_URL="${REGISTRY_HTTP_URL%/}"
MANIFEST_ACCEPT='application/vnd.docker.distribution.manifest.v2+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.oci.image.index.v1+json'

if ! [[ "$KEEP_COUNT" =~ ^[0-9]+$ ]] || [ "$KEEP_COUNT" -lt 1 ]; then
  echo "KEEP_COUNT must be a positive integer" >&2
  exit 1
fi

for dependency in curl jq sort awk base64 sha256sum; do
  command -v "$dependency" >/dev/null || { echo "Missing dependency: $dependency" >&2; exit 1; }
done

AUTH_HEADER="Authorization: Basic $(printf '%s:%s' "$REGISTRY_USER" "$REGISTRY_PASS" | base64 | tr -d '\n')"
TAGS_FILE="$(mktemp)"
HEADERS_FILE="$(mktemp)"
TAG_METADATA_FILE="$(mktemp)"
MANIFEST_FILE="$(mktemp)"
trap 'rm -f "$TAGS_FILE" "$HEADERS_FILE" "$TAG_METADATA_FILE" "$MANIFEST_FILE"' EXIT

registry_request() {
  curl --silent --show-error --fail \
    --header "$AUTH_HEADER" \
    "$@"
}

load_tags() {
  registry_request \
    --output "$TAGS_FILE" \
    "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/tags/list?n=10000"
}

resolve_digest() {
  local tag="$1"
  local digest

  : > "$HEADERS_FILE"
  if registry_request \
    --head \
    --header "Accept: $MANIFEST_ACCEPT" \
    --dump-header "$HEADERS_FILE" \
    --output /dev/null \
    "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/manifests/$tag"; then
    digest="$(awk 'tolower($1) == "docker-content-digest:" { gsub("\r", "", $2); print $2; exit }' "$HEADERS_FILE")"
    if [ -n "$digest" ]; then
      printf '%s\n' "$digest"
      return 0
    fi
  fi

  # Some reverse proxies omit Docker-Content-Digest on HEAD responses. Fetching
  # the manifest gives us a second chance to read the header and, if it is still
  # absent, lets us calculate the canonical content digest from the response.
  : > "$HEADERS_FILE"
  : > "$MANIFEST_FILE"
  if ! registry_request \
    --header "Accept: $MANIFEST_ACCEPT" \
    --dump-header "$HEADERS_FILE" \
    --output "$MANIFEST_FILE" \
    "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/manifests/$tag"; then
    return 1
  fi

  digest="$(awk 'tolower($1) == "docker-content-digest:" { gsub("\r", "", $2); print $2; exit }' "$HEADERS_FILE")"
  if [ -n "$digest" ]; then
    printf '%s\n' "$digest"
    return 0
  fi

  [ -s "$MANIFEST_FILE" ] || return 1
  printf 'sha256:%s\n' "$(sha256sum "$MANIFEST_FILE" | awk '{print $1}')"
}

resolve_created_at() {
  local reference="$1"
  local manifest config_digest child_digest
  manifest="$(registry_request --header "Accept: $MANIFEST_ACCEPT" "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/manifests/$reference")"
  config_digest="$(printf '%s' "$manifest" | jq -r '.config.digest // empty')"

  if [ -z "$config_digest" ]; then
    child_digest="$(printf '%s' "$manifest" | jq -r '.manifests[0].digest // empty')"
    [ -n "$child_digest" ] || return 1
    manifest="$(registry_request --header "Accept: $MANIFEST_ACCEPT" "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/manifests/$child_digest")"
    config_digest="$(printf '%s' "$manifest" | jq -r '.config.digest // empty')"
  fi

  [ -n "$config_digest" ] || return 1
  registry_request "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/blobs/$config_digest" | jq -r '.created // empty'
}

load_tags
: > "$TAG_METADATA_FILE"
while IFS= read -r tag; do
  [ "$tag" != "latest" ] || continue
  if ! created_at="$(resolve_created_at "$tag")" || [ -z "$created_at" ]; then
    echo "Could not resolve creation time for image tag: $tag" >&2
    exit 1
  fi
  printf '%s\t%s\n' "$created_at" "$tag" >> "$TAG_METADATA_FILE"
done < <(jq -r '.tags[]?' "$TAGS_FILE")

mapfile -t VERSION_TAGS < <(sort -r -k1,1 "$TAG_METADATA_FILE" | cut -f2-)

if [ "${#VERSION_TAGS[@]}" -le "$KEEP_COUNT" ]; then
  echo "Registry retention satisfied: ${#VERSION_TAGS[@]} version tag(s), keeping up to $KEEP_COUNT."
  exit 0
fi

KEEP_TAGS=("${VERSION_TAGS[@]:0:KEEP_COUNT}")
DELETE_TAGS=("${VERSION_TAGS[@]:KEEP_COUNT}")
declare -A PROTECTED_DIGESTS=()
declare -A DELETE_DIGESTS=()

for tag in latest "${KEEP_TAGS[@]}"; do
  if digest="$(resolve_digest "$tag")" && [ -n "$digest" ]; then
    PROTECTED_DIGESTS["$digest"]=1
  elif [ "$tag" != "latest" ]; then
    echo "Could not resolve protected tag: $tag" >&2
    exit 1
  fi
done

for tag in "${DELETE_TAGS[@]}"; do
  if ! digest="$(resolve_digest "$tag")" || [ -z "$digest" ]; then
    echo "Could not resolve deletion candidate: $tag" >&2
    exit 1
  fi
  if [ -n "${PROTECTED_DIGESTS[$digest]:-}" ]; then
    echo "Keeping $tag because its manifest is referenced by a protected tag."
    continue
  fi
  DELETE_DIGESTS["$digest"]="$tag"
done

echo "Keeping version tags: ${KEEP_TAGS[*]}"
echo "Removing ${#DELETE_DIGESTS[@]} older manifest(s) from $IMAGE_NAME."

for digest in "${!DELETE_DIGESTS[@]}"; do
  tag="${DELETE_DIGESTS[$digest]}"
  if [ "$DRY_RUN" = "true" ]; then
    echo "DRY RUN: would remove $tag ($digest)"
    continue
  fi

  DELETE_STATUS="$(curl --silent --show-error \
    --output /dev/null \
    --write-out '%{http_code}' \
    --request DELETE \
    --header "$AUTH_HEADER" \
    "$REGISTRY_HTTP_URL/v2/$IMAGE_NAME/manifests/$digest")"
  if [ "$DELETE_STATUS" != "202" ] && [ "$DELETE_STATUS" != "200" ]; then
    echo "Registry rejected deletion of $tag ($digest) with HTTP $DELETE_STATUS" >&2
    exit 1
  fi
  echo "Removed older image tag: $tag"
done

if [ "$DRY_RUN" = "true" ]; then
  exit 0
fi

load_tags
REMAINING_COUNT="$(jq -r '.tags[]?' "$TAGS_FILE" | awk '$0 != "latest"' | wc -l | tr -d ' ')"
if [ "$REMAINING_COUNT" -gt "$KEEP_COUNT" ]; then
  echo "Retention verification failed: $REMAINING_COUNT version tags remain; expected at most $KEEP_COUNT." >&2
  exit 1
fi

echo "Registry retention complete: $REMAINING_COUNT version tag(s) plus latest remain."

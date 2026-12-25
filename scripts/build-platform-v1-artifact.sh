#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

manifest="deploy/platform-v1/artifact.json"
version="$(node -e 'const value=require("./deploy/platform-v1/artifact.json").artifact_version; if (!/^\d+\.\d+\.\d+$/.test(value)) process.exit(1); process.stdout.write(value)')"
output_dir="${ARTIFACT_OUTPUT_DIR:-$repo_root/dist}"
artifact_name="gpu-platform-v${version}"
staging_root="$(mktemp -d)"
trap 'rm -rf "$staging_root"' EXIT

mkdir -p "$staging_root/$artifact_name/deploy"
node - "$staging_root/$artifact_name" <<'NODE'
const fs = require('fs');
const path = require('path');
const manifest = JSON.parse(fs.readFileSync('deploy/platform-v1/artifact.json', 'utf8'));
for (const file of manifest.source_files) {
	if (!/^[A-Za-z0-9_-]+\.py$/.test(file)) throw new Error(`Unsafe source file: ${file}`);
	fs.copyFileSync(file, path.join(process.argv[2], file));
}
const prefix = 'deploy/platform-v1/';
const deploymentFiles = [
	...['README.md', 'artifact.json', 'python-version', 'smoke-mcp.sh'].map(file => prefix + file),
	manifest.requirements_lock,
	...Object.values(manifest.services).map(service => service.unit),
	manifest.profiles.trusted_vpn.api_drop_in,
	manifest.profiles.trusted_vpn.mcp_drop_in,
	manifest.gateway.config,
	manifest.artifact_access.api_drop_in,
	manifest.artifact_access.service_unit,
	manifest.artifact_access.timer_unit,
];
for (const file of deploymentFiles) {
	if (!file.startsWith(prefix) || file.split('/').includes('..') || !fs.lstatSync(file).isFile()) {
		throw new Error(`Unsafe deployment file: ${file}`);
	}
	const destination = path.join(process.argv[2], file);
	fs.mkdirSync(path.dirname(destination), { recursive: true });
	fs.copyFileSync(file, destination);
}
NODE

mkdir -p "$output_dir"
tar \
	--sort=name \
	--mtime='UTC 1970-01-01' \
	--owner=0 \
	--group=0 \
	--numeric-owner \
	-czf "$output_dir/$artifact_name.tar.gz" \
	-C "$staging_root" \
	"$artifact_name"

sha256sum "$output_dir/$artifact_name.tar.gz" > "$output_dir/$artifact_name.tar.gz.sha256"
printf '%s\n' "$output_dir/$artifact_name.tar.gz" "$output_dir/$artifact_name.tar.gz.sha256"
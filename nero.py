#!/usr/bin/env python3
"""
nero-archive-tool
Structured data recovery from legacy archive formats.
"""

import argparse
import os
import sys
import yaml

__version__ = "0.2.0"

def load_config(config_path="config.yaml"):
    """Load configuration from YAML file."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f)

def parse_index(archive_path, config):
    """Parse archive index and return file manifest."""
    if not os.path.exists(archive_path):
        print(f"Error: Archive not found: {archive_path}")
        sys.exit(1)
    
    manifest = []
    index_file = os.path.join(archive_path, "INDEX")
    
    if not os.path.exists(index_file):
        # Try legacy index format
        index_file = os.path.join(archive_path, "INDEX.DAT")
    
    with open(index_file, "r", encoding=config["archive_settings"]["encoding"]) as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) >= 3:
                entry = {
                    "id": parts[0].strip(),
                    "type": parts[1].strip(),
                    "path": parts[2].strip(),
                }
                if entry["type"] in config.get("categories", []):
                    manifest.append(entry)
    return manifest

def recover_files(manifest, archive_path, output_dir, config):
    """Recover files from archive based on manifest."""
    os.makedirs(output_dir, exist_ok=True)
    recovered = 0
    
    for entry in manifest:
        src = os.path.join(archive_path, entry["path"])
        if os.path.exists(src):
            dest = os.path.join(output_dir, entry["id"] + "_" + os.path.basename(entry["path"]))
            with open(src, "rb") as fin, open(dest, "wb") as fout:
                fout.write(fin.read())
            recovered += 1
    
    return recovered

def main():
    parser = argparse.ArgumentParser(description="Legacy archive recovery tool")
    parser.add_argument("--input", required=True, help="Path to archive directory")
    parser.add_argument("--output", default="./recovered", help="Output directory")
    parser.add_argument("--config", default="config.yaml", help="Config file path")
    parser.add_argument("--dry-run", action="store_true", help="List files without recovering")
    parser.add_argument("--version", action="version", version=f"nero {__version__}")
    args = parser.parse_args()
    
    config = load_config(args.config)
    manifest = parse_index(args.input, config)
    print(f"Found {len(manifest)} recoverable entries.")
    
    if args.dry_run:
        for entry in manifest:
            print(f"  [{entry['type']}] {entry['id']}: {entry['path']}")
        return
    
    count = recover_files(manifest, args.input, args.output, config)
    print(f"Recovered {count}/{len(manifest)} files to {args.output}")

if __name__ == "__main__":
    main()

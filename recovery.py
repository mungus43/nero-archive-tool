#!/usr/bin/env python3
"""
Specialized recovery module for structured hardware documentation.
Handles fragmented archive entries and partial file reconstruction.
"""

import os
import struct

# Known document type signatures
SIGNATURES = {
    b"\x42\x4C\x4D": "billiams_memo",        # BLM
    b"\x53\x43\x48": "schematic",             # SCH
    b"\x50\x52\x44": "production_record",     # PRD
    b"\x43\x41\x42": "cabinet_specification",  # CAB
    b"\x45\x4E\x47": "engineering_log",        # ENG
}

def identify_fragment(data):
    """Identify document type from file header."""
    for sig, doc_type in SIGNATURES.items():
        if data[:3] == sig:
            return doc_type
    return "unknown"

def reconstruct_fragmented(fragments, output_path):
    """
    Reconstruct a complete document from ordered fragments.
    Fragment header: 4-byte sequence number + 2-byte total count + payload
    """
    ordered = sorted(fragments, key=lambda f: struct.unpack(">I", f[:4])[0])
    
    with open(output_path, "wb") as out:
        for frag in ordered:
            payload = frag[6:]  # skip header
            out.write(payload)
    
    return output_path

def scan_directory(path):
    """Scan directory for recoverable fragments."""
    results = {"total": 0, "identified": 0, "types": {}}
    
    for root, dirs, files in os.walk(path):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                with open(fpath, "rb") as f:
                    header = f.read(16)
                    if len(header) >= 3:
                        doc_type = identify_fragment(header)
                        results["total"] += 1
                        if doc_type != "unknown":
                            results["identified"] += 1
                            results["types"][doc_type] = results["types"].get(doc_type, 0) + 1
            except (IOError, OSError):
                continue
    
    return results

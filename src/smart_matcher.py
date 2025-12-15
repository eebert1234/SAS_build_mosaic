import os
import re
from pathlib import Path
from datetime import datetime, timedelta

def extract_timestamp(filename):
    """
    Attempts to extract a timestamp (YYYYMMDD_HHMMSS) from a filename.
    """
    # Pattern: 8 digits (date) + optional separator + 6 digits (time)
    # Examples: 20231024_143000, 20231024143000, 2023-10-24-14-30-00
    pattern = r"(\d{8})[_\-]?(\d{6})"
    match = re.search(pattern, str(filename))
    
    if match:
        try:
            date_str = match.group(1)
            time_str = match.group(2)
            return datetime.strptime(f"{date_str}{time_str}", "%Y%m%d%H%M%S")
        except ValueError:
            return None
    return None

def find_motion_file_smart(tif_filepath, tolerance_seconds=2.0):
    """
    Finds a motion file in the 'motions' folder using:
    1. Exact Name Match
    2. Timestamp Match (within tolerance)
    """
    tif_path = Path(tif_filepath)
    
    # CHANGE: Look in 'motions' folder instead of 'logs'
    motions_dir = tif_path.parent / "motions"
    
    if not motions_dir.exists():
        # Fallback: check the parent directory directly if 'motions' doesn't exist
        # useful if files are flat in one folder
        motions_dir = tif_path.parent

    # Strategy 1: Exact Stem Match
    # e.g. image_01.tif -> motions/image_01.motions.hdf5
    exact_candidate = motions_dir / f"{tif_path.stem}.motions.hdf5"
    if exact_candidate.exists():
        return str(exact_candidate)

    # Strategy 2: Timestamp Matching
    tif_time = extract_timestamp(tif_path.name)
    if not tif_time:
        # If we can't get a time from the TIF, we can't match by time.
        return None

    # Scan all HDF5 files in the motions directory
    candidates = list(motions_dir.glob("*.hdf5"))
    
    best_match = None
    min_diff = float('inf')

    for cand in candidates:
        cand_time = extract_timestamp(cand.name)
        if cand_time:
            # Calculate time difference in seconds
            diff = abs((tif_time - cand_time).total_seconds())
            
            if diff <= tolerance_seconds:
                if diff < min_diff:
                    min_diff = diff
                    best_match = cand

    if best_match:
        print(f"Matched: {tif_path.name} -> {best_match.name} (Diff: {min_diff:.2f}s)")
        return str(best_match)
    
    return None
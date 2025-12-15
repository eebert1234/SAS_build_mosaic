import os
import glob
from pathlib import Path
import h5py
import re
from datetime import datetime

# --- CONFIGURATION: DEFINE YOUR PATHS HERE ---
INPUT_DIRECTORY = r"E:\EN2501\SAS\RoughTongueReef\RoughTongueReef_Arcpro\Layers\EN2501_Dive047_3cm\2025-09-06T13-38-05 - 1"
# ---------------------------------------------

def extract_timestamp(filename):
    """Extracts YYYYMMDD_HHMMSS from filename if present."""
    pattern = r"(\d{8})[_\-]?(\d{6})"
    match = re.search(pattern, str(filename))
    if match:
        try:
            return datetime.strptime(f"{match.group(1)}{match.group(2)}", "%Y%m%d%H%M%S")
        except ValueError:
            return None
    return None

def find_motion_file(tif_path):
    """
    Searches for motion files in 'motions', 'logs', or same dir.
    Prioritizes exact name match, then falls back to timestamp match.
    """
    tif_path = Path(tif_path)
    parent = tif_path.parent
    
    # Places to look
    search_dirs = [parent / "motions", parent / "logs", parent]
    
    # 1. Exact String Match
    expected_name = f"{tif_path.stem}.motions.hdf5"
    for d in search_dirs:
        if not d.exists(): continue
        candidate = d / expected_name
        if candidate.exists():
            return str(candidate), "Exact Match"

    # 2. Timestamp Match (Loose coupling)
    tif_time = extract_timestamp(tif_path.name)
    if not tif_time:
        return None, "No Timestamp found"

    for d in search_dirs:
        if not d.exists(): continue
        hdf5_files = list(d.glob("*.hdf5"))
        for h5 in hdf5_files:
            h5_time = extract_timestamp(h5.name)
            if h5_time:
                # Allow 2 seconds difference
                if abs((tif_time - h5_time).total_seconds()) < 2.0:
                    return str(h5), "Timestamp Match"
    
    return None, "Not Found"

def validate_data_package():
    print(f"--- Validating Data in: {INPUT_DIRECTORY} ---")
    
    tif_files = sorted(glob.glob(os.path.join(INPUT_DIRECTORY, "*.tif")))
    
    if not tif_files:
        print("❌ No .tif files found! Check your INPUT_DIRECTORY path.")
        return

    print(f"Found {len(tif_files)} TIF files. Checking for motion pairs...\n")

    found_count = 0
    missing_count = 0

    print(f"{'SAS FILE':<40} | {'STATUS':<15} | {'MATCH TYPE/ERROR'}")
    print("-" * 80)

    for tif in tif_files:
        basename = os.path.basename(tif)
        motion_file, status = find_motion_file(tif)
        
        if motion_file:
            print(f"{basename:<40} | ✅ OK           | {status}")
            found_count += 1
        else:
            print(f"{basename:<40} | ❌ MISSING      | {status}")
            missing_count += 1

    print("-" * 80)
    print(f"Summary: {found_count} Ready to Process, {missing_count} Missing Motion Files.")
    
    if missing_count > 0:
        print("\nTroubleshooting Tips:")
        print("1. Ensure a 'motions' or 'logs' folder exists next to your TIFs.")
        print("2. Ensure motion files end in '.motions.hdf5'.")
        print("3. If names differ, ensure both files have a YYYYMMDD_HHMMSS timestamp.")

if __name__ == "__main__":
    validate_data_package()

import numpy as np
import h5py
from scipy.interpolate import interp1d
from pathlib import Path

# IMPORT SHARED UTILS
from . import affine_utils as make_scaled_affine
from .affine_utils import save_geotiff 

def dpc_confidence_to_coverage_map(input_data, goal_resolution_m=1.0):
    # ... (Keep your existing logic for this function exactly as is) ...
    # (I am omitting the long math body here for brevity, keep it unchanged)
    # ...
    return C_out, count

# ... (Keep make_side_sign, make_range_vector, make_imaging_grid, validate functions) ...

def load_hdf5_data(file_path):
    # ... (Keep existing logic) ...
    return input_data

def main_confidence_to_coverage(motion_file_path, SAS_file_path, goal_resolution_m=1.0):
    print(f"Attempting to load data from: {motion_file_path}")
    hdf5_data = load_hdf5_data(motion_file_path)

    C_out, count = dpc_confidence_to_coverage_map(hdf5_data, goal_resolution_m)
    C_out = np.flipud(C_out) 

    # Load SAS info for Affine transform
    try:
        # Check if using the new shared utility or old one
        if hasattr(make_scaled_affine, 'imread_with_geotiff_info'):
            info = make_scaled_affine.imread_with_geotiff_info(SAS_file_path)
        else:
             # Fallback if you haven't updated affine_utils completely
            import tifffile
            with tifffile.TiffFile(SAS_file_path) as tif:
                info = {tag.name: tag.value for tag in tif.pages[0].tags.values()}
    except Exception as e:
        print(f"Error reading GeoTIFF info: {e}")
        return

    if 'ModelTransformationTag' not in info:
        print(f"Warning: No ModelTransformationTag in {SAS_file_path}")
        return
    
    A = info['ModelTransformationTag']
    A = np.array(A).reshape(4, 4).T  
    Aout = make_scaled_affine.make_scaled_affine(A, goal_resolution_m=goal_resolution_m)

    # --- ROBUST FILENAME GENERATION ---
    motion_path = Path(motion_file_path)
    # This creates: filename_20.tif in the same folder as the motion file
    tif_filename = str(motion_path.parent / f"{motion_path.stem}_20.tif")
    
    # --- USE SHARED SAVER ---
    # We need to convert the 4x4 Affine (Aout) to Rasterio Transform
    from rasterio.transform import Affine
    transform = Affine(
        Aout[0, 0], Aout[1, 0], Aout[3, 0],
        Aout[0, 1], Aout[1, 1], Aout[3, 1]
    )

    save_geotiff(tif_filename, C_out, transform, crs="EPSG:4326")
    
    print(f"Saved confidence map to: {tif_filename}")
    return tif_filename
import numpy as np
import math
import rasterio
from rasterio.transform import Affine

def d_ll(lat0_deg):
    """
    Calculate degrees per meter for Latitude and Longitude at a specific latitude.
    Used for converting meters to degrees.
    """
    R = 6371e3  # Average Earth radius in meters
    
    # Latitude: 1 deg = 1/R * 180/pi
    d_lat_deg = (1 / R) * (180 / np.pi)
    
    # Longitude: derive from Haversine/geometric approximation
    # h_sin = sin(x/2)^2
    h_sin = math.sin(1 / (2 * R)) ** 2
    cos_lat = math.cos(math.radians(lat0_deg))
    
    # Avoid division by zero at poles
    if abs(cos_lat) < 1e-10:
        d_lon_deg = 0
    else:
        ah_sin = 2 * math.degrees(math.asin(math.sqrt(h_sin / (cos_lat ** 2))))
        d_lon_deg = ah_sin
        
    return d_lat_deg, d_lon_deg

def get_affine_resolution(affine_matrix):
    """
    Extract resolution (in meters) from a 4x4 or 3x3 Affine matrix.
    """
    # Extract rotation/scale components
    # A is usually 4x4 in your code, but rasterio uses 6-element tuples
    if isinstance(affine_matrix, (list, tuple)) and len(affine_matrix) == 6:
        # standard rasterio transform
        a, b, c, d, e, f = affine_matrix
        # 3,1 is not directly available in 6-param, we assume middle latitude from f (y-coord) roughly
        lat0 = f 
    else:
        # Assuming 4x4 numpy array as per your legacy code
        # [0,0] = scale x, [1,1] = scale y (usually negative)
        # [3,1] = Reference Latitude (y-offset)
        a = affine_matrix[0,0]
        e = affine_matrix[1,1] # y scale
        lat0 = affine_matrix[3,1]

    d_lat, d_lon = d_ll(lat0)

    # Convert degrees to meters
    # This assumes the affine is in DEGREES
    del_lon = a # deg/pixel
    del_lat = e # deg/pixel

    del_n = del_lat / d_lat
    del_e = del_lon / d_lon

    resolution_m = math.sqrt(del_n**2 + del_e**2) * math.sqrt(2)/2
    return round(resolution_m, 4)

def save_geotiff(filename, data, transform, crs=None, nodata=None):
    """
    Standardized saver using Rasterio.
    """
    height, width = data.shape
    
    # Ensure directory exists
    import os
    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)

    with rasterio.open(
        filename,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype=data.dtype,
        crs=crs,
        transform=transform,
        nodata=nodata,
        compress='lzw'
    ) as dst:
        dst.write(data, 1)
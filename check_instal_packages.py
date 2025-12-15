# check_install.py

print("--- Starting Package Verification ---")

packages_to_check = [
    "numpy", 
    "scipy", 
    "h5py", 
    "matplotlib", 
    "rasterio", 
    "tifffile"
]
# A dictionary to store package name and version
installed_versions = {}
all_successful = True

for package_name in packages_to_check:
    try:
        # Attempt to import the package dynamically
        # This will raise an ImportError if the package is not installed/accessible
        module = __import__(package_name)
        
        # Try to get the version attribute, which is common for scientific libraries
        version = getattr(module, '__version__', 'Version not found')
        installed_versions[package_name] = version
        print(f"✅ SUCCESS: {package_name} is installed. Version: {version}")

    except ImportError:
        installed_versions[package_name] = "NOT INSTALLED"
        print(f"❌ FAILURE: {package_name} could not be imported. Please run 'pip install {package_name}'")
        all_successful = False
        
print("--- Verification Complete ---")

if all_successful:
    print("\n🎉 All required packages are installed and ready to use!")
else:
    print("\n⚠️ One or more packages failed to import. Please review the 'FAILURE' messages above.")

# Optionally, print a summary table
print("\nInstallation Summary:")
for pkg, ver in installed_versions.items():
    print(f"- {pkg.ljust(12)}: {ver}")
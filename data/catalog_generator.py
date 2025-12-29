"""Generate synthetic catalog matching REAL DATASET FORMAT"""

import csv
from core.data_structures import PlateConfiguration

# Plate size definitions - UPDATED TO MATCH REAL DATA RANGES
PLATE_SIZES = {
    'small': {
        'L_v_range': [0.298, 0.5, 0.8],      # Vertical distance (m)
        'L_w_range': [0.05, 0.1, 0.15],      # Width (m)
        'cost_per_plate': 50
    },
    'medium': {
        'L_v_range': [1.0, 1.2, 1.5],
        'L_w_range': [0.3, 0.4, 0.5],
        'cost_per_plate': 100
    },
    'large': {
        'L_v_range': [1.8, 2.0, 2.245],
        'L_w_range': [0.5, 0.578, 0.7],
        'cost_per_plate': 200
    },
}

# Available N_plates for each size (odd numbers only) - MATCHES REAL DATA RANGE
N_PLATES_OPTIONS = {
    'small': [15, 19, 25, 31, 41],           # 5 options
    'medium': [15, 25, 41, 51, 61, 71, 85],  # 7 options
    'large': [15, 31, 51, 71, 91, 111, 131, 151, 187],  # 9 options
}

# UPDATED PARAMETER RANGES TO MATCH REAL DATA
BETA_OPTIONS = [30, 45, 50, 60, 65]        # 5 chevron angles (added 50, 65)
B_OPTIONS = [0.0024, 0.0025, 0.003]        # 3 plate spacings in meters (2.4, 2.5, 3.0 mm)
PHI_OPTIONS = [1.15, 1.17, 1.25]           # 3 enlargement factors (matches real data)
DP_OPTIONS = [0.01905, 0.0508, 0.1016]     # 3 port diameters in METERS (not mm!)
T_OPTIONS = [0.0005, 0.0006]               # 2 plate thicknesses (0.5, 0.6 mm)

def generate_synthetic_catalog():
    """
    Generate synthetic catalog matching REAL DATASET FORMAT
    
    CSV Format:
    ID,Size,L_v (m),L_w (m),Beta (deg),b (m),Phi,Dp (mm),N_plates,Area (m²),t
    
    Total configurations: ~5,000-6,000 (similar to real data)
    
    Returns:
        list[PlateConfiguration]: Complete catalog
    """
    catalog = []
    config_id = 0
    
    # Generate for each size
    for size_name in ['small', 'medium', 'large']:
        size_data = PLATE_SIZES[size_name]
        
        # For each geometric combination
        for L_v in size_data['L_v_range']:
            for L_w in size_data['L_w_range']:
                for Beta in BETA_OPTIONS:
                    for b in B_OPTIONS:
                        for Phi in PHI_OPTIONS:
                            for Dp in DP_OPTIONS:
                                for t in T_OPTIONS:
                                    for N_plates in N_PLATES_OPTIONS[size_name]:
                                        
                                        # Generate plate ID (synthetic)
                                        plate_id = f"SYN{config_id // 100}"
                                        
                                        # Calculate area (optional)
                                        Area = L_w * L_v * Phi
                                        
                                        config = PlateConfiguration(
                                            ID=plate_id,
                                            Size=size_name,
                                            L_v=L_v,
                                            L_w=L_w,
                                            Beta=Beta,
                                            b=b,
                                            Phi=Phi,
                                            Dp=Dp,              # NOW IN METERS
                                            N_plates=N_plates,
                                            Area=Area,          # Pre-calculated
                                            t=t,
                                        )
                                        
                                        catalog.append(config)
                                        config_id += 1
    
    print(f"Generated {len(catalog)} synthetic configurations")
    print(f"Format matches real dataset (5,445 configs)")
    
    return catalog

def save_catalog_csv(catalog, filename='synthetic_catalog.csv'):
    """
    Save catalog to CSV matching REAL DATASET FORMAT
    
    CSV columns: ID,Size,L_v (m),L_w (m),Beta (deg),b (m),Phi,Dp (m),N_plates,Area (m²),t
    """
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header matching real dataset
        writer.writerow([
            'ID', 'Size', 'L_v (m)', 'L_w (m)', 'Beta (deg)', 'b (m)', 
            'Phi', 'Dp (m)', 'N_plates', 'Area (m²)', 't'
        ])
        
        # Data rows
        for config in catalog:
            writer.writerow([
                config.ID,
                config.Size,
                config.L_v,
                config.L_w,
                config.Beta,
                config.b,
                config.Phi,
                config.Dp * 1000,  # Convert to mm for CSV (like real data shows header as "mm")
                config.N_plates,
                round(config.Area, 6) if config.Area else '',
                config.t,
            ])
    
    print(f"✓ Catalog saved to {filename} (CSV format matching real dataset)")

def load_catalog_csv(filename):
    """
    Load catalog from CSV (works with both synthetic AND real datasets)
    
    Args:
        filename: Path to CSV file
    
    Returns:
        list[PlateConfiguration]: Loaded catalog
    """
    catalog = []
    
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            # Parse data (handle both formats)
            config = PlateConfiguration(
                ID=row['ID'],
                Size=row['Size'],
                L_v=float(row['L_v (m)']),
                L_w=float(row['L_w (m)']),
                Beta=float(row['Beta (deg)']),
                b=float(row['b (m)']),
                Phi=float(row['Phi']),
                Dp=float(row['Dp (m)']), 
                N_plates=int(row['N_plates']),
                Area=float(row['Area (m²)']) if row.get('Area (m²)') else None,
                t=float(row['t']),
            )
            
            catalog.append(config)
    
    print(f"✓ Loaded {len(catalog)} configurations from {filename}")
    
    return catalog

def print_catalog_summary(catalog):
    """Print summary statistics of catalog"""
    
    print(f"\n{'='*60}")
    print(f"CATALOG SUMMARY: {len(catalog)} configurations")
    print(f"{'='*60}\n")
    
    # Count by plate size
    sizes = {}
    for config in catalog:
        sizes[config.Size] = sizes.get(config.Size, 0) + 1
    
    print("By Plate Size:")
    for size, count in sizes.items():
        print(f"  {size.capitalize()}: {count}")
    
    # Unique plate models
    unique_ids = set(c.ID for c in catalog)
    print(f"\nUnique Plate Models: {len(unique_ids)}")
    print(f"Sample IDs: {list(unique_ids)[:5]}")
    
    # Count by chevron angle
    angles = {}
    for config in catalog:
        angles[config.Beta] = angles.get(config.Beta, 0) + 1
    
    print("\nBy Chevron Angle:")
    for angle, count in sorted(angles.items()):
        print(f"  {angle}°: {count}")
    
    # Count by N_plates
    n_plates_counts = {}
    for config in catalog:
        n_plates_counts[config.N_plates] = n_plates_counts.get(config.N_plates, 0) + 1
    
    print(f"\nN_plates Distribution:")
    print(f"  Range: {min(c.N_plates for c in catalog)} - {max(c.N_plates for c in catalog)}")
    print(f"  Unique values: {len(n_plates_counts)}")
    
    # Show range of parameters
    print("\nParameter Ranges:")
    print(f"  L_v: {min(c.L_v for c in catalog):.3f} - {max(c.L_v for c in catalog):.3f} m")
    print(f"  L_w: {min(c.L_w for c in catalog):.3f} - {max(c.L_w for c in catalog):.3f} m")
    print(f"  Plate spacing (b): {min(c.b for c in catalog)*1000:.1f} - {max(c.b for c in catalog)*1000:.1f} mm")
    print(f"  Port diameter (Dp): {min(c.Dp for c in catalog)*1000:.1f} - {max(c.Dp for c in catalog)*1000:.1f} mm")
    print(f"  Phi: {min(c.Phi for c in catalog):.2f} - {max(c.Phi for c in catalog):.2f}")
    print(f"  Beta: {min(c.Beta for c in catalog):.0f} - {max(c.Beta for c in catalog):.0f}°")
    
    if catalog[0].Area:
        print(f"  Single plate area: {min(c.Area for c in catalog):.4f} - {max(c.Area for c in catalog):.4f} m²")
        print(f"  Total area: {min(c.A_total for c in catalog):.2f} - {max(c.A_total for c in catalog):.2f} m²")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    # Generate synthetic catalog
    catalog = generate_synthetic_catalog()
    print_catalog_summary(catalog)
    
    # Save to CSV
    save_catalog_csv(catalog)
    
    # Test loading
    print("\n--- Testing CSV Load ---")
    catalog_loaded = load_catalog_csv('synthetic_catalog.csv')
    print(f"✓ Successfully loaded {len(catalog_loaded)} configurations")
# tests/test_catalog.py
"""Test catalog generation"""

def test_catalog_size():
    """Verify catalog has exactly 324 configurations"""
    from data.catalog_generator import generate_synthetic_catalog
    catalog = generate_synthetic_catalog()
    assert len(catalog) == 324

def test_catalog_unique_ids():
    """Verify all config IDs are unique"""
    from data.catalog_generator import generate_synthetic_catalog
    catalog = generate_synthetic_catalog()
    ids = [c.config_id for c in catalog]
    assert len(ids) == len(set(ids)), "Duplicate config IDs found"

def test_derived_geometry():
    """Test that derived geometry is calculated correctly"""
    from core.data_structures import PlateConfiguration
    
    config = PlateConfiguration(
        config_id=0,
        plate_size='medium',
        L_w=0.5,
        L_v=1.2,
        beta=45,
        b=0.004,
        P_c=0.008,
        phi=1.17,
        D_p=0.050,
    )
    
    assert config.D_h == pytest.approx(2 * 0.004 / 1.17, rel=1e-6)
    assert config.D_e == pytest.approx(2 * 0.004, rel=1e-6)
    assert config.A_per_plate == pytest.approx(0.5 * 1.2 * 1.17, rel=1e-6)
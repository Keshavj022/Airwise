#!/usr/bin/env python3
"""
Script to fix PostGIS code for SQLite compatibility
"""
import re
import sys

def fix_file(filepath):
    """Fix a single file"""
    with open(filepath, 'r') as f:
        content = f.read()

    original = content

    # Fix WKTElement for location
    content = re.sub(
        r'location\s*=\s*WKTElement\(f\'POINT\(\{(\w+)\}\s+\{(\w+)\}\)\',\s*srid=4326\)',
        r'latitude=\2, longitude=\1',
        content
    )

    # Fix to_shape for points
    content = re.sub(
        r'(\w+)\s*=\s*to_shape\((\w+)\.(\w+)\)\s*\n\s*(.+?)\.append\(\{[^}]*"latitude":\s*\1\.y,\s*"longitude":\s*\1\.x,',
        lambda m: f'# Removed to_shape\n{m.group(4)}.append({{"latitude": {m.group(2)}.latitude, "longitude": {m.group(2)}.longitude,',
        content,
        flags=re.MULTILINE | re.DOTALL
    )

    # Fix simple to_shape assignments
    content = re.sub(
        r'(\w+)\s*=\s*to_shape\((\w+)\.location\)',
        r'# Using lat/lon directly from \2',
        content
    )

    # Fix point.y and point.x references
    content = re.sub(r'(\w+)\.y', r'\1.latitude', content)
    content = re.sub(r'(\w+)\.x', r'\1.longitude', content)

    # Fix ST_DWithin to bounding box query
    st_dwithin_pattern = r'ST_DWithin\(\s*(\w+)\.location,\s*point,\s*radius_km\s*\*\s*1000\s*\)'
    if 'ST_DWithin' in content:
        print(f"Warning: {filepath} still contains ST_DWithin - needs manual fixing")

    if content != original:
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed: {filepath}")
        return True
    return False

if __name__ == '__main__':
    files = [
        'app/api/routes/incidents.py',
        'app/api/routes/carpool.py',
        'app/api/routes/satellite.py',
        'app/api/routes/analytics.py',
        'app/services/carpool_service.py'
    ]

    for f in files:
        try:
            fix_file(f)
        except Exception as e:
            print(f"Error fixing {f}: {e}")

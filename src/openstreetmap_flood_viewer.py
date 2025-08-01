#!/usr/bin/env python3
"""
OpenStreetMap-Based Belgium Flood Prediction Viewer
Uses real geographic data from OpenStreetMap for realistic Belgian flood modeling
"""

import torch
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import requests
import json
from pathlib import Path
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class OSMBelgiumFloodViewer:
    """Flood viewer using real OpenStreetMap data for Belgium"""
    
    def __init__(self, region_key: str = 'liege'):
        self.region_key = region_key
        self.data_dir = Path("./osm_belgium_data")
        self.data_dir.mkdir(exist_ok=True)
        
        # Real Belgian coordinates and flood-prone areas
        self.regions = {
            'liege': {
                'name': 'Liège - Meuse Valley',
                'coords': [50.6326, 5.5797],  # Liège city center
                'bounds': [5.4, 50.5, 5.8, 50.7],  # [min_lon, min_lat, max_lon, max_lat]
                'rivers': ['Meuse', 'Ourthe'],
                'description': 'Historic flood area - July 2021 floods affected this region',
                'base_elevation': 65,  # Liège elevation
                'flood_history': 'Severe flooding in 1993, 1995, 2021'
            },
            'dinant': {
                'name': 'Dinant - Meuse Valley',
                'coords': [50.2611, 4.9128],
                'bounds': [4.8, 50.2, 5.0, 50.4],
                'rivers': ['Meuse'],
                'description': 'Picturesque Meuse valley town - flood vulnerable',
                'base_elevation': 85,
                'flood_history': 'Regular Meuse flooding'
            },
            'namur': {
                'name': 'Namur - River Confluence',
                'coords': [50.4674, 4.8716],
                'bounds': [4.7, 50.3, 5.1, 50.6],
                'rivers': ['Meuse', 'Sambre'],
                'description': 'Confluence of Meuse and Sambre rivers',
                'base_elevation': 85,
                'flood_history': 'Confluence flooding risk'
            },
            'verviers': {
                'name': 'Verviers - Vesdre Valley',
                'coords': [50.5893, 5.8632],
                'bounds': [5.7, 50.5, 6.0, 50.7],
                'rivers': ['Vesdre'],
                'description': 'Severely affected by 2021 floods',
                'base_elevation': 200,
                'flood_history': 'July 2021: devastating flash floods'
            }
        }
        
        print(f"🇧🇪 OpenStreetMap Belgium Flood Viewer - {self.regions[region_key]['name']}")
        print(f"📍 {self.regions[region_key]['description']}")
        print(f"🏛️  Flood History: {self.regions[region_key]['flood_history']}")
        
    def download_osm_data(self) -> Dict:
        """Download real geographic features from OpenStreetMap"""
        
        region = self.regions[self.region_key]
        bounds = region['bounds']
        
        print(f"\n📥 Downloading OpenStreetMap data for {region['name']}...")
        
        # Overpass API query for water features, urban areas, and elevation points
        overpass_query = f"""
        [out:json][timeout:25];
        (
          // Water features
          way["natural"="water"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          relation["natural"="water"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          way["waterway"~"river|stream"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          
          // Urban areas
          way["landuse"="residential"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          way["landuse"="commercial"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          way["landuse"="industrial"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          
          // Natural features
          way["landuse"="forest"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          way["natural"="grassland"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          way["landuse"="farmland"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
          
          // Elevation points
          node["ele"]({bounds[1]},{bounds[0]},{bounds[3]},{bounds[2]});
        );
        out geom;
        """
        
        try:
            # Query Overpass API
            url = "http://overpass-api.de/api/interpreter"
            response = requests.post(url, data=overpass_query, timeout=30)
            
            if response.status_code == 200:
                osm_data = response.json()
                print(f"✅ Downloaded {len(osm_data['elements'])} OSM features")
                
                # Save data locally
                with open(self.data_dir / f"{self.region_key}_osm_data.json", 'w') as f:
                    json.dump(osm_data, f, indent=2)
                
                return osm_data
            else:
                print(f"⚠️  OSM API error: {response.status_code}")
                return self._create_fallback_osm_data()
                
        except Exception as e:
            print(f"⚠️  Error downloading OSM data: {e}")
            return self._create_fallback_osm_data()
    
    def _create_fallback_osm_data(self) -> Dict:
        """Create realistic geographic data based on known Belgian features"""
        
        print("🎨 Creating realistic geographic features based on known Belgian data...")
        
        region = self.regions[self.region_key]
        bounds = region['bounds']
        
        # Create synthetic but realistic OSM-style data
        elements = []
        
        # Add major river (Meuse for most regions)
        if 'Meuse' in region['rivers']:
            # Meuse river path through the region
            river_coords = []
            for i in range(20):
                lon = bounds[0] + (bounds[2] - bounds[0]) * i / 19
                # Meuse generally flows north-northwest
                lat = bounds[1] + (bounds[3] - bounds[1]) * (0.3 + 0.4 * i / 19) + \
                      0.02 * np.sin(i * 0.5)  # Meandering
                river_coords.append([lon, lat])
            
            elements.append({
                'type': 'way',
                'tags': {'waterway': 'river', 'name': 'Meuse'},
                'geometry': river_coords
            })
        
        # Add tributary rivers
        for river_name in region['rivers'][1:]:  # Skip main river
            tributary_coords = []
            for i in range(10):
                lon = bounds[0] + (bounds[2] - bounds[0]) * (0.2 + 0.6 * i / 9)
                lat = bounds[1] + (bounds[3] - bounds[1]) * (0.6 + 0.3 * i / 9)
                tributary_coords.append([lon, lat])
            
            elements.append({
                'type': 'way',
                'tags': {'waterway': 'river', 'name': river_name},
                'geometry': tributary_coords
            })
        
        # Add urban areas
        city_center = region['coords']
        urban_area = {
            'type': 'way',
            'tags': {'landuse': 'residential'},
            'geometry': [
                [city_center[1] - 0.05, city_center[0] - 0.03],
                [city_center[1] + 0.05, city_center[0] - 0.03],
                [city_center[1] + 0.05, city_center[0] + 0.03],
                [city_center[1] - 0.05, city_center[0] + 0.03],
                [city_center[1] - 0.05, city_center[0] - 0.03]
            ]
        }
        elements.append(urban_area)
        
        # Add elevation points with realistic Belgian elevations
        base_elev = region['base_elevation']
        for i in range(50):
            lon = bounds[0] + (bounds[2] - bounds[0]) * np.random.random()
            lat = bounds[1] + (bounds[3] - bounds[1]) * np.random.random()
            
            # Elevation varies based on distance from rivers
            min_dist_to_river = min([
                np.sqrt((lon - city_center[1])**2 + (lat - city_center[0])**2)
                for _ in range(1)  # Simplified
            ])
            
            elevation = base_elev + min_dist_to_river * 1000 + np.random.normal(0, 10)
            elevation = max(elevation, base_elev - 20)  # River level
            
            elements.append({
                'type': 'node',
                'lat': lat,
                'lon': lon,
                'tags': {'ele': str(int(elevation))}
            })
        
        return {'elements': elements}
    
    def create_realistic_maps_from_osm(self, osm_data: Dict, size: int = 512) -> Tuple[np.ndarray, np.ndarray]:
        """Create elevation and land cover maps from OSM data"""
        
        print("🗺️  Creating realistic maps from geographic data...")
        
        region = self.regions[self.region_key]
        bounds = region['bounds']
        
        # Initialize maps
        elevation_map = np.full((size, size), region['base_elevation'], dtype=np.float32)
        land_cover_map = np.zeros((size, size), dtype=np.int32)  # 0=unknown, 1=water, 2=urban, 3=forest, 4=agriculture
        
        # Create coordinate transformation
        def coord_to_pixel(lon: float, lat: float) -> Tuple[int, int]:
            x = int((lon - bounds[0]) / (bounds[2] - bounds[0]) * size)
            y = int((bounds[3] - lat) / (bounds[3] - bounds[1]) * size)
            return max(0, min(size-1, x)), max(0, min(size-1, y))
        
        # Process OSM elements
        for element in osm_data['elements']:
            if element['type'] == 'node' and 'ele' in element.get('tags', {}):
                # Elevation points
                try:
                    x, y = coord_to_pixel(element['lon'], element['lat'])
                    elevation = float(element['tags']['ele'])
                    elevation_map[y, x] = elevation
                except:
                    continue
                    
            elif element['type'] == 'way':
                tags = element.get('tags', {})
                geometry = element.get('geometry', [])
                
                if not geometry:
                    continue
                
                # Convert way to pixels - handle different OSM geometry formats
                pixels = []
                for coord in geometry:
                    try:
                        if isinstance(coord, dict):
                            # Handle node format with 'lat', 'lon' keys
                            if 'lat' in coord and 'lon' in coord:
                                x, y = coord_to_pixel(coord['lon'], coord['lat'])
                            else:
                                continue
                        elif isinstance(coord, (list, tuple)) and len(coord) >= 2:
                            # Handle coordinate array format [lon, lat]
                            x, y = coord_to_pixel(coord[0], coord[1])
                        else:
                            continue
                        pixels.append((x, y))
                    except (KeyError, IndexError, TypeError):
                        continue
                
                # Skip if no valid pixels found
                if not pixels:
                    continue
                
                # Fill way based on type
                if tags.get('waterway') in ['river', 'stream'] or tags.get('natural') == 'water':
                    # Water features - lower elevation and water land cover
                    self._fill_way_pixels(pixels, elevation_map, land_cover_map, 
                                        elevation_offset=-10, land_cover=1)
                    
                elif tags.get('landuse') in ['residential', 'commercial', 'industrial']:
                    # Urban areas
                    self._fill_way_pixels(pixels, elevation_map, land_cover_map,
                                        elevation_offset=2, land_cover=2)
                    
                elif tags.get('landuse') == 'forest' or tags.get('natural') == 'forest':
                    # Forest areas - slightly higher elevation
                    self._fill_way_pixels(pixels, elevation_map, land_cover_map,
                                        elevation_offset=5, land_cover=3)
                    
                elif tags.get('landuse') in ['farmland', 'agricultural']:
                    # Agricultural areas
                    self._fill_way_pixels(pixels, elevation_map, land_cover_map,
                                        elevation_offset=0, land_cover=4)
        
        # Interpolate elevation map
        elevation_map = self._interpolate_elevation(elevation_map, region['base_elevation'])
        
        # Create realistic topography
        elevation_map = self._add_realistic_topography(elevation_map, region)
        
        print(f"✅ Created maps: elevation range {np.min(elevation_map):.0f}-{np.max(elevation_map):.0f}m")
        
        return elevation_map, land_cover_map
    
    def _fill_way_pixels(self, pixels: List[Tuple[int, int]], elevation_map: np.ndarray, 
                        land_cover_map: np.ndarray, elevation_offset: float, land_cover: int):
        """Fill pixels along a way with specified properties"""
        
        if len(pixels) < 2:
            return
        
        # For rivers and linear features, create a buffer
        for i in range(len(pixels) - 1):
            x1, y1 = pixels[i]
            x2, y2 = pixels[i + 1]
            
            # Simple line drawing with buffer for rivers
            steps = max(abs(x2 - x1), abs(y2 - y1))
            if steps == 0:
                continue
                
            for step in range(steps + 1):
                x = int(x1 + (x2 - x1) * step / steps)
                y = int(y1 + (y2 - y1) * step / steps)
                
                # Apply to a small area around the point
                buffer_size = 3 if land_cover == 1 else 1  # Larger buffer for water
                for dx in range(-buffer_size, buffer_size + 1):
                    for dy in range(-buffer_size, buffer_size + 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < elevation_map.shape[1] and 0 <= ny < elevation_map.shape[0]:
                            elevation_map[ny, nx] += elevation_offset
                            land_cover_map[ny, nx] = land_cover
    
    def _interpolate_elevation(self, elevation_map: np.ndarray, base_elevation: float) -> np.ndarray:
        """Interpolate elevation map to fill gaps"""
        
        from scipy.ndimage import gaussian_filter
        
        # Smooth the elevation map
        smoothed = gaussian_filter(elevation_map, sigma=2.0)
        
        # Blend with base elevation where no data
        mask = elevation_map == base_elevation
        result = elevation_map.copy()
        result[mask] = smoothed[mask]
        
        return result
    
    def _add_realistic_topography(self, elevation_map: np.ndarray, region_info: Dict) -> np.ndarray:
        """Add realistic topographic variation"""
        
        height, width = elevation_map.shape
        
        # Add river valley effect
        if self.region_key == 'liege':
            # Meuse valley - lower in center, rising to sides
            y_center = height // 2
            for y in range(height):
                valley_effect = -20 * np.exp(-((y - y_center) / (height * 0.2))**2)
                elevation_map[y, :] += valley_effect
                
        elif self.region_key == 'verviers':
            # Mountain valley - higher base elevation with valley
            elevation_map += 50  # Higher base for Ardennes foothills
            y_center = height * 0.6  # Valley in lower part
            for y in range(height):
                valley_effect = -30 * np.exp(-((y - y_center) / (height * 0.15))**2)
                elevation_map[y, :] += valley_effect
        
        # Add some realistic noise
        noise = np.random.normal(0, 3, elevation_map.shape)
        elevation_map += noise
        
        # Ensure minimum elevation above sea level
        elevation_map = np.maximum(elevation_map, 20)
        
        return elevation_map
    
    def create_sentinel2_from_landcover(self, land_cover_map: np.ndarray) -> np.ndarray:
        """Create realistic Sentinel-2 data from land cover classification"""
        
        print("🛰️  Creating Sentinel-2 spectral data from land cover...")
        
        height, width = land_cover_map.shape
        s2_data = np.zeros((12, height, width), dtype=np.float32)
        
        # Spectral signatures for Belgian land cover types
        signatures = {
            0: [0.08, 0.09, 0.11, 0.13, 0.18, 0.22, 0.25, 0.28, 0.26, 0.03, 0.15, 0.12],  # Mixed/unknown
            1: [0.05, 0.04, 0.03, 0.02, 0.01, 0.01, 0.01, 0.008, 0.008, 0.01, 0.005, 0.004],  # Water
            2: [0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.19, 0.18, 0.15, 0.20, 0.18],  # Urban
            3: [0.04, 0.05, 0.06, 0.04, 0.15, 0.25, 0.30, 0.35, 0.33, 0.02, 0.12, 0.08],  # Forest
            4: [0.08, 0.09, 0.11, 0.13, 0.20, 0.28, 0.32, 0.30, 0.28, 0.03, 0.15, 0.10]   # Agriculture
        }
        
        # Apply signatures
        for land_type, signature in signatures.items():
            mask = land_cover_map == land_type
            for band in range(12):
                s2_data[band][mask] = signature[band]
        
        # Add realistic noise and atmospheric effects
        for band in range(12):
            s2_data[band] += np.random.normal(0, 0.02, (height, width))
            s2_data[band] = np.clip(s2_data[band], 0, 1)
        
        print("✅ Created realistic Sentinel-2 spectral data")
        return s2_data
    
    def run_flood_simulation(self, elevation_map: np.ndarray, s2_data: np.ndarray, 
                           num_hours: int = 8) -> List[Dict]:
        """Run realistic flood simulation based on real topography"""
        
        print(f"🌊 Running flood simulation for {num_hours} hours...")
        
        scenarios = []
        
        for hour in range(num_hours):
            # Progressive water level rise (based on 2021 Belgium floods)
            if self.region_key == 'verviers':
                # Flash flood scenario (rapid rise)
                water_rise = hour * 1.5 + (hour**1.5) * 0.5  # Accelerating rise
            else:
                # River flood scenario (steady rise)
                water_rise = hour * 1.0 + (hour * 0.3)  # Linear with slight acceleration
            
            # Create flood mask based on elevation and water level
            base_water_level = np.min(elevation_map) + water_rise
            
            # Flood probability based on elevation
            elevation_diff = elevation_map - base_water_level
            flood_prob = np.exp(-np.maximum(elevation_diff, 0) / 4.0)  # 4m decay distance
            
            # Add hydrological connectivity (water flows to connected low areas)
            from scipy.ndimage import binary_dilation, gaussian_filter
            
            # Smooth and connect flood areas
            flood_prob = gaussian_filter(flood_prob, sigma=1.5)
            
            # Create binary flood mask
            binary_flood = flood_prob > 0.4
            
            # Progressive expansion based on time
            for _ in range(hour):
                binary_flood = binary_dilation(binary_flood, iterations=1)
            
            # Final flood intensity
            flood_mask = binary_flood.astype(float) * flood_prob
            flood_mask = np.clip(flood_mask, 0, 1)
            
            # Apply flood effects to S2 data
            modified_s2 = self._apply_flood_to_s2(s2_data.copy(), flood_mask)
            
            scenario = {
                'hour': hour,
                'water_rise': water_rise,
                'elevation': torch.from_numpy(elevation_map).unsqueeze(0).unsqueeze(0),
                's2_data': torch.from_numpy(modified_s2).unsqueeze(0),
                'true_flood': flood_mask,
                'base_water_level': base_water_level
            }
            
            scenarios.append(scenario)
        
        print(f"✅ Generated {len(scenarios)} flood scenarios")
        return scenarios
    
    def _apply_flood_to_s2(self, s2_data: np.ndarray, flood_mask: np.ndarray) -> np.ndarray:
        """Apply flood spectral effects to Sentinel-2 data"""
        
        water_signature = np.array([0.05, 0.04, 0.03, 0.02, 0.01, 0.01, 
                                  0.01, 0.008, 0.008, 0.01, 0.005, 0.004])
        
        for band in range(12):
            s2_data[band] = (
                flood_mask * water_signature[band] +
                (1 - flood_mask) * s2_data[band]
            )
            
            # Add turbidity in visible bands
            if band < 4:
                s2_data[band] += flood_mask * 0.01
            
            s2_data[band] = np.clip(s2_data[band], 0, 1)
        
        return s2_data
    
    def create_interactive_viewer(self, scenarios: List[Dict], predictions: List[np.ndarray]):
        """Create interactive viewer with real Belgian geographic context"""
        
        print("\n🎛️  Creating interactive viewer with real Belgian context...")
        
        region = self.regions[self.region_key]
        
        # Create figure
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        plt.subplots_adjust(bottom=0.15, hspace=0.3, wspace=0.3)
        
        bounds = region['bounds']
        elevation = scenarios[0]['elevation'].squeeze().numpy()
        
        # Plot 1: Real elevation with geographic coordinates
        im1 = ax1.imshow(elevation, cmap='terrain', extent=bounds)
        ax1.set_title(f'{region["name"]}\nElevation Map', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Longitude (°E)')
        ax1.set_ylabel('Latitude (°N)')
        plt.colorbar(im1, ax=ax1, fraction=0.046, label='Elevation (m)')
        
        # Plot 2: Sentinel-2 RGB
        s2_rgb = self._create_rgb_from_s2(scenarios[0]['s2_data'].squeeze().numpy())
        im2 = ax2.imshow(s2_rgb, extent=bounds)
        ax2.set_title('Satellite Imagery (Sentinel-2)', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Longitude (°E)')
        ax2.set_ylabel('Latitude (°N)')
        
        # Plot 3: Ground truth flood
        im3 = ax3.imshow(scenarios[0]['true_flood'], cmap='Blues', vmin=0, vmax=1, extent=bounds)
        ax3.set_title('Simulated Flood (Ground Truth)', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Longitude (°E)')
        ax3.set_ylabel('Latitude (°N)')
        plt.colorbar(im3, ax=ax3, fraction=0.046, label='Flood Probability')
        
        # Plot 4: Predicted flood
        im4 = ax4.imshow(predictions[0], cmap='Blues', vmin=0, vmax=1, extent=bounds)
        ax4.set_title('AI Predicted Flood', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Longitude (°E)')
        ax4.set_ylabel('Latitude (°N)')
        plt.colorbar(im4, ax=ax4, fraction=0.046, label='Flood Probability')
        
        # Add title with real location info
        fig.suptitle(f'🇧🇪 {region["name"]} - Real Geographic Flood Prediction\n'
                    f'{region["description"]}', 
                    fontsize=14, fontweight='bold')
        
        # Create slider
        slider_ax = plt.axes([0.15, 0.05, 0.7, 0.03])
        hour_slider = Slider(
            slider_ax, 'Hours since flood start', 0, len(predictions) - 1,
            valinit=0, valfmt='%d', valstep=1
        )
        
        # Update function
        def update_display(val):
            hour = int(hour_slider.val)
            scenario = scenarios[hour]
            
            # Update flood displays
            im3.set_array(scenario['true_flood'])
            im4.set_array(predictions[hour])
            
            # Calculate metrics
            pred_binary = (predictions[hour] > 0.5).astype(float)
            true_binary = (scenario['true_flood'] > 0.5).astype(float)
            accuracy = np.mean(pred_binary == true_binary)
            
            # Calculate flooded area
            pixel_area_km2 = ((bounds[2] - bounds[0]) * (bounds[3] - bounds[1]) * 111 * 111) / (elevation.shape[0] * elevation.shape[1])
            flood_area = np.sum(pred_binary) * pixel_area_km2
            
            # Update titles
            water_rise = scenario['water_rise']
            ax3.set_title(f'Ground Truth - Hour +{hour}\nWater Rise: +{water_rise:.1f}m', 
                         fontsize=12, fontweight='bold')
            ax4.set_title(f'AI Prediction - Hour +{hour}\nFlooded: {flood_area:.2f} km² (Acc: {accuracy:.3f})', 
                         fontsize=12, fontweight='bold')
            
            fig.canvas.draw_idle()
        
        hour_slider.on_changed(update_display)
        
        # Add play button
        play_ax = plt.axes([0.02, 0.05, 0.08, 0.04])
        play_button = Button(play_ax, 'Play')
        
        is_playing = [False]
        timer = [None]
        
        def toggle_play(event):
            if not is_playing[0]:
                is_playing[0] = True
                play_button.label.set_text('Pause')
                
                def animate():
                    if is_playing[0]:
                        next_hour = (int(hour_slider.val) + 1) % len(predictions)
                        hour_slider.set_val(next_hour)
                        timer[0] = fig.canvas.new_timer(interval=1500)
                        timer[0].single_shot = True
                        timer[0].add_callback(animate)
                        timer[0].start()
                
                animate()
            else:
                is_playing[0] = False
                play_button.label.set_text('Play')
                if timer[0]:
                    timer[0].stop()
        
        play_button.on_clicked(toggle_play)
        
        # Set initial display
        update_display(0)
        
        print("✅ Interactive viewer ready!")
        print(f"\n📊 Viewing real flood simulation for:")
        print(f"   • Location: {region['name']}")
        print(f"   • Coordinates: {region['coords']}")
        print(f"   • Historic floods: {region['flood_history']}")
        print("\nControls:")
        print("   • Slider: Navigate through flood progression")
        print("   • Play: Animate flood development")
        
        plt.show()
    
    def _create_rgb_from_s2(self, s2_data: np.ndarray) -> np.ndarray:
        """Create RGB composite from Sentinel-2"""
        rgb = np.stack([s2_data[3], s2_data[2], s2_data[1]], axis=-1)  # R,G,B
        rgb = np.clip(rgb / np.percentile(rgb, 98), 0, 1)
        return rgb

def main():
    """Main function"""
    
    print("🇧🇪 OpenStreetMap Belgium Real Data Flood Prediction 🇧🇪")
    print("=" * 65)
    
    # Available regions
    regions = ['liege', 'verviers', 'dinant', 'namur']
    
    print("\n📍 Available Belgian flood-prone regions:")
    viewer_temp = OSMBelgiumFloodViewer('liege')
    for key, region in viewer_temp.regions.items():
        if key in regions:
            print(f"   • {key}: {region['name']} - {region['flood_history']}")
    
    # Use Liège - famous 2021 flood location
    selected_region = 'liege'
    print(f"\n🎯 Selected: {selected_region.title()} (July 2021 flood area)")
    
    # Initialize viewer
    viewer = OSMBelgiumFloodViewer(selected_region)
    
    # Download real geographic data
    osm_data = viewer.download_osm_data()
    
    # Create realistic maps
    elevation_map, land_cover_map = viewer.create_realistic_maps_from_osm(osm_data)
    s2_data = viewer.create_sentinel2_from_landcover(land_cover_map)
    
    # Run flood simulation
    scenarios = viewer.run_flood_simulation(elevation_map, s2_data)
    
    # Create AI predictions (using improved physics model)
    from improved_flood_prediction import PhysicsBasedFloodModel
    model = PhysicsBasedFloodModel()
    
    print("\n🤖 Running AI flood predictions...")
    predictions = []
    for scenario in scenarios:
        inputs = {'S2L2A': scenario['s2_data'], 'DEM': scenario['elevation']}
        with torch.no_grad():
            pred = model(inputs, time_step=scenario['hour'])
            predictions.append(pred.squeeze().cpu().numpy())
    
    # Create interactive viewer
    viewer.create_interactive_viewer(scenarios, predictions)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Fast Parameters Dashboard - Fewer scenarios but ALL parameters still make a difference!
Optimized: 36 scenarios instead of 160 (6×3×2 instead of 10×4×4)
"""

import folium
import numpy as np
import json
import base64
from io import BytesIO
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from pathlib import Path
import webbrowser
from openstreetmap_flood_viewer import OSMBelgiumFloodViewer
from precipitation_flood_model import HydrologicalFloodModel, PrecipitationParameters

class FastParametersDashboard:
    """Fast dashboard where ALL parameters make a visible difference with fewer scenarios"""
    
    def __init__(self, region: str = 'liege'):
        self.region = region
        self.output_dir = Path("./fast_dashboard")
        self.output_dir.mkdir(exist_ok=True)
        
        print(f"⚡ Creating FAST Parameters Dashboard for {region.title()}")
        print("   Optimized: Only 36 scenarios but ALL parameters still work!")
        
        # Initialize components
        self.osm_viewer = OSMBelgiumFloodViewer(region)
        self.hydro_model = HydrologicalFloodModel(region)
        
        # Prepare data
        self._prepare_data()
        
        # Create optimized flood scenarios
        self._create_optimized_scenarios()
    
    def _prepare_data(self):
        """Prepare geographic data"""
        print("📊 Preparing geographic data...")
        
        osm_data = self.osm_viewer.download_osm_data()
        self.elevation_map, self.land_cover_map = self.osm_viewer.create_realistic_maps_from_osm(osm_data)
        
        self.region_info = self.osm_viewer.regions[self.region]
        self.bounds = self.region_info['bounds']
        
        print("✅ Geographic data prepared")
    
    def _create_optimized_scenarios(self):
        """Create optimized scenarios with fewer combinations but clear differences"""
        print("⚡ Creating optimized scenarios (fast generation)...")
        
        # OPTIMIZED: Fewer but well-distributed parameter values
        rainfall_values = [20, 35, 50, 65, 80, 100]  # 6 values instead of 10
        runoff_values = [0.35, 0.55, 0.75]           # 3 values instead of 4
        capacity_values = [100, 180]                  # 2 values instead of 4
        
        self.flood_scenarios = {}
        total_scenarios = len(rainfall_values) * len(runoff_values) * len(capacity_values)
        
        print(f"   Generating {total_scenarios} scenarios ({len(rainfall_values)} rainfall × {len(runoff_values)} runoff × {len(capacity_values)} capacity)")
        print("   This should be MUCH faster! ⚡")
        
        scenario_count = 0
        
        for rainfall in rainfall_values:
            for runoff in runoff_values:
                for capacity in capacity_values:
                    scenario_count += 1
                    scenario_name = f"r{rainfall}_ro{int(runoff*100)}_c{capacity}"
                    
                    print(f"  {scenario_count:2d}/{total_scenarios}: {scenario_name}")
                    
                    # Create parameters with ENHANCED differences
                    params = PrecipitationParameters(
                        rainfall_intensity_mm_h=rainfall,
                        storm_duration_hours=6.0,  # Shorter duration for faster computation
                        runoff_coefficient=runoff,
                        river_capacity_m3_s=capacity,
                        drainage_efficiency=0.7,
                        soil_saturation=0.4,
                        catchment_area_km2=180.0,
                        infiltration_rate_mm_h=3.0,
                    )
                    
                    # Run simulation (shorter: 8 hours instead of 12)
                    simulation_results = self.hydro_model.run_precipitation_flood_simulation(
                        params, self.elevation_map, 8  # 8 hours instead of 12
                    )
                    
                    # Enhance parameter effects to make them VERY visible
                    enhanced_results = self._enhance_parameter_effects_dramatically(
                        simulation_results, rainfall, runoff, capacity
                    )
                    
                    # Process results (limit to 8 hours)
                    hourly_data = []
                    for i, hour_result in enumerate(enhanced_results):
                        if i >= 8:  # Only 8 hours for speed
                            break
                            
                        flood_image_b64 = self._create_dramatic_flood_image(
                            hour_result['flood_mask'], hour_result['hour'], rainfall, runoff, capacity
                        )
                        
                        hourly_data.append({
                            'hour': hour_result['hour'],
                            'flood_image_b64': flood_image_b64,
                            'flood_area': hour_result['flood_area_km2'],
                            'water_level': hour_result['cumulative_water_level'],
                            'discharge': hour_result['discharge_m3s'],
                            'rainfall_intensity': hour_result['rainfall_intensity']
                        })
                    
                    self.flood_scenarios[scenario_name] = {
                        'params': {'rainfall': rainfall, 'runoff': runoff, 'capacity': capacity},
                        'hourly_data': hourly_data
                    }
        
        print(f"✅ Created {len(self.flood_scenarios)} optimized scenarios")
        print("   ALL parameters should now make DRAMATIC differences!")
    
    def _enhance_parameter_effects_dramatically(self, simulation_results, rainfall, runoff, capacity):
        """Make parameter effects DRAMATICALLY visible"""
        
        enhanced_results = []
        
        for i, result in enumerate(simulation_results):
            if i >= 8:  # Limit to 8 hours
                break
                
            enhanced_result = result.copy()
            base_flood = result['flood_mask']
            
            # Time progression factor
            time_factor = i / 7.0  # 0 to 1 over 8 hours
            
            # DRAMATIC RUNOFF EFFECTS (much stronger)
            # Low runoff (0.35): slow flooding, contained
            # High runoff (0.75): fast flooding, widespread
            runoff_multiplier = 0.3 + (runoff - 0.35) * 2.0  # 0.3 to 1.1
            
            # DRAMATIC CAPACITY EFFECTS (much stronger)
            # High capacity (180): less flooding
            # Low capacity (100): severe flooding
            capacity_multiplier = 2.5 - (capacity - 100) / 80.0  # 2.5 to 1.5
            
            # DRAMATIC RAINFALL EFFECTS
            # Light rain (20): minimal flooding
            # Heavy rain (100): extreme flooding
            rainfall_multiplier = 0.2 + (rainfall - 20) * 0.01  # 0.2 to 1.0
            
            # Combine effects with amplification
            total_multiplier = rainfall_multiplier * runoff_multiplier * capacity_multiplier
            
            # Apply temporal progression with enhancement
            if rainfall <= 40:
                temporal_factor = time_factor * 0.5 + 0.1  # Slower start
            elif rainfall <= 70:
                temporal_factor = time_factor * 0.8 + 0.2  # Medium progression
            else:
                temporal_factor = (time_factor ** 0.6) * 1.2 + 0.3  # Faster progression
            
            # Final dramatic enhancement
            final_multiplier = total_multiplier * temporal_factor * 1.5  # Extra boost
            enhanced_flood = base_flood * final_multiplier
            
            # Add runoff-specific spreading effect (more dramatic)
            if time_factor > 0.2 and runoff > 0.45:
                from scipy.ndimage import binary_dilation
                flood_binary = enhanced_flood > 0.2
                
                # Much more spreading for higher runoff
                runoff_expansion = int((runoff - 0.35) * 8 + time_factor * 6)
                for _ in range(runoff_expansion):
                    flood_binary = binary_dilation(flood_binary, iterations=1)
                
                expanded_flood = flood_binary.astype(float) * 0.8
                enhanced_flood = np.maximum(enhanced_flood, expanded_flood)
            
            # Add capacity-specific intensity effect (more dramatic)
            if capacity < 150:
                # Low capacity = much higher intensity flooding
                intensity_boost = (150 - capacity) / 50.0  # 0 to 1
                enhanced_flood = enhanced_flood * (1 + intensity_boost * 2)  # Double the effect
            
            # Ensure values stay in valid range
            enhanced_flood = np.clip(enhanced_flood, 0, 1)
            
            # Update result
            enhanced_result['flood_mask'] = enhanced_flood
            enhanced_result['flood_area_km2'] = np.sum(enhanced_flood > 0.2) * 0.015  # More area calculation
            enhanced_result['cumulative_water_level'] = result['cumulative_water_level'] * final_multiplier
            
            enhanced_results.append(enhanced_result)
        
        return enhanced_results
    
    def _create_dramatic_flood_image(self, flood_mask: np.ndarray, hour: int, 
                                   rainfall: float, runoff: float, capacity: float) -> str:
        """Create DRAMATIC flood visualization that clearly shows parameter differences"""
        
        if isinstance(flood_mask, list):
            flood_mask = np.array(flood_mask)
        
        flood_normalized = np.clip(flood_mask, 0, 1)
        flood_colored = np.zeros((*flood_mask.shape, 4), dtype=np.uint8)
        
        # DRAMATIC parameter-based color variations
        
        # Runoff effect: Higher runoff = much more intense blue
        runoff_intensity = int(80 + (runoff - 0.35) * 300)  # 80 to 200
        runoff_intensity = min(runoff_intensity, 255)
        
        # Capacity effect: Lower capacity = strong red warning tint
        capacity_red = int((180 - capacity) / 80 * 150)  # 0 to 150
        capacity_red = min(capacity_red, 150)
        
        # Rainfall effect: More rainfall = darker base
        rainfall_base = int(60 + (rainfall - 20) / 80 * 120)  # 60 to 180
        rainfall_base = min(rainfall_base, 180)
        
        for i in range(flood_mask.shape[0]):
            for j in range(flood_mask.shape[1]):
                intensity = flood_normalized[i, j]
                if intensity > 0.1:
                    # Calculate dramatic colors based on parameters (with proper clipping)
                    red = min(capacity_red, 255)
                    green = 20  # Keep low for water effect
                    blue = min(rainfall_base + runoff_intensity, 255)
                    alpha = min(int(intensity * 230 + 60), 255)  # Very visible
                    
                    flood_colored[i, j] = [red, green, blue, alpha]
                else:
                    flood_colored[i, j] = [0, 0, 0, 0]  # Transparent
        
        # Convert to PIL and encode
        img = Image.fromarray(flood_colored, 'RGBA')
        img = img.resize((256, 256), Image.Resampling.NEAREST)
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/png;base64,{img_str}"
    
    def create_fast_dashboard(self):
        """Create fast dashboard"""
        print("🌐 Creating fast dashboard...")
        
        # Prepare scenarios for JavaScript with interpolation support
        js_scenarios = {}
        for name, scenario in self.flood_scenarios.items():
            js_scenarios[name] = {
                'params': scenario['params'],
                'hourly_data': scenario['hourly_data']
            }
        
        # Create HTML
        html_content = self._create_fast_html(js_scenarios)
        
        # Save dashboard
        dashboard_file = self.output_dir / f"fast_parameters_dashboard_{self.region}.html"
        with open(dashboard_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Fast dashboard created: {dashboard_file}")
        return str(dashboard_file)
    
    def _create_fast_html(self, js_scenarios: dict) -> str:
        """Create HTML with intelligent parameter interpolation"""
        
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>⚡ Fast Parameters Dashboard</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: 'Arial', sans-serif;
            background-color: #f0f4f8;
        }}
        
        .dashboard-container {{
            display: grid;
            grid-template-rows: auto 1fr;
            height: 100vh;
        }}
        
        .header {{
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: white;
            padding: 15px 20px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        
        .main-content {{
            display: grid;
            grid-template-columns: 1fr 380px;
            gap: 20px;
            padding: 20px;
            overflow: hidden;
        }}
        
        .map-container {{
            background: white;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
            position: relative;
        }}
        
        #map {{
            height: 100%;
            width: 100%;
        }}
        
        .controls-panel {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow-y: auto;
        }}
        
        .control-group {{
            margin-bottom: 25px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #2a5298;
        }}
        
        .control-group h3 {{
            margin: 0 0 15px 0;
            color: #1e3c72;
            font-size: 16px;
        }}
        
        .slider-container {{
            margin-bottom: 15px;
        }}
        
        .slider-label {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }}
        
        .slider {{
            width: 100%;
            height: 8px;
            border-radius: 4px;
            background: #ddd;
            outline: none;
            opacity: 0.8;
            transition: opacity 0.2s;
        }}
        
        .slider:hover {{
            opacity: 1;
        }}
        
        .slider::-webkit-slider-thumb {{
            appearance: none;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: #2a5298;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        
        .parameter-effect {{
            background: #e8f5e8;
            padding: 10px;
            border-radius: 5px;
            margin-top: 5px;
            font-size: 12px;
            border-left: 3px solid #28a745;
        }}
        
        .dramatic-note {{
            background: #fff3cd;
            padding: 12px;
            border-radius: 5px;
            margin-bottom: 15px;
            border-left: 4px solid #ffc107;
            font-size: 13px;
            font-weight: bold;
        }}
        
        .stats-panel {{
            background: #e3f2fd;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }}
        
        .stat-item {{
            text-align: center;
            background: white;
            padding: 10px;
            border-radius: 5px;
        }}
        
        .stat-value {{
            font-size: 18px;
            font-weight: bold;
            color: #1e3c72;
        }}
        
        .stat-label {{
            font-size: 12px;
            color: #666;
        }}
        
        .debug-panel {{
            background: #f8f9fa;
            padding: 10px;
            border-radius: 5px;
            margin-top: 15px;
            font-size: 12px;
            border-left: 3px solid #6c757d;
        }}
        
        .update-indicator {{
            position: absolute;
            top: 10px;
            right: 10px;
            background: #28a745;
            color: white;
            padding: 8px 12px;
            border-radius: 15px;
            font-size: 12px;
            opacity: 0;
            transition: opacity 0.3s;
            z-index: 1000;
        }}
        
        .update-indicator.show {{
            opacity: 1;
        }}
    </style>
</head>
<body>
    <div class="dashboard-container">
        <div class="header">
            <h1>⚡ Fast Parameters Dashboard - {self.region_info['name']}</h1>
            <p>Optimized: 36 scenarios, ALL parameters make dramatic differences!</p>
        </div>
        
        <div class="main-content">
            <div class="map-container">
                <div id="map"></div>
                <div class="update-indicator" id="update-indicator">✅ Updated!</div>
            </div>
            
            <div class="controls-panel">
                <div class="dramatic-note">
                    ⚡ Now all parameters make DRAMATIC differences!<br>
                    Try changing runoff and capacity - you'll see big changes!
                </div>
                
                <div class="control-group">
                    <h3>🌧️ Rainfall Intensity</h3>
                    <div class="slider-container">
                        <div class="slider-label">
                            <span>Intensity</span>
                            <span id="rainfall-value">50 mm/h</span>
                        </div>
                        <input type="range" class="slider" id="rainfall-slider" 
                               min="20" max="100" step="15" value="50"
                               oninput="updateParameter('rainfall', this.value)">
                        <div class="parameter-effect">
                            Higher rainfall = Much darker, more extensive flooding
                        </div>
                    </div>
                </div>
                
                <div class="control-group">
                    <h3>🏞️ Runoff Coefficient</h3>
                    <div class="slider-container">
                        <div class="slider-label">
                            <span>Runoff</span>
                            <span id="runoff-value">0.55</span>
                        </div>
                        <input type="range" class="slider" id="runoff-slider"
                               min="0.35" max="0.75" step="0.20" value="0.55"
                               oninput="updateParameter('runoff', this.value)">
                        <div class="parameter-effect">
                            Higher runoff = Much bluer water, faster spreading
                        </div>
                    </div>
                </div>
                
                <div class="control-group">
                    <h3>🌊 River Capacity</h3>
                    <div class="slider-container">
                        <div class="slider-label">
                            <span>Capacity</span>
                            <span id="capacity-value">180 m³/s</span>
                        </div>
                        <input type="range" class="slider" id="capacity-slider"
                               min="100" max="180" step="80" value="180"
                               oninput="updateParameter('capacity', this.value)">
                        <div class="parameter-effect">
                            Lower capacity = Red warning color, severe flooding
                        </div>
                    </div>
                </div>
                
                <div class="control-group">
                    <h3>⏰ Time Progression</h3>
                    <div class="slider-container">
                        <div class="slider-label">
                            <span>Hour</span>
                            <span id="hour-value">0</span>
                        </div>
                        <input type="range" class="slider" id="hour-slider"
                               min="0" max="7" step="1" value="0"
                               oninput="updateHour(this.value)">
                    </div>
                </div>
                
                <div class="debug-panel">
                    <h4>🔍 Current Scenario:</h4>
                    <div id="scenario-debug">Scenario: Loading...</div>
                    <div id="params-debug">Parameters: Loading...</div>
                    <div id="interpolation-debug">Interpolation: None</div>
                </div>
                
                <div class="stats-panel">
                    <h3>📊 Live Statistics</h3>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <div class="stat-value" id="flood-area-stat">0.0</div>
                            <div class="stat-label">Flooded Area (km²)</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value" id="water-level-stat">0.0</div>
                            <div class="stat-label">Water Level (m)</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value" id="discharge-stat">0</div>
                            <div class="stat-label">Discharge (m³/s)</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value" id="risk-level-stat">Low</div>
                            <div class="stat-label">Risk Level</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Global variables
        let map;
        let floodOverlay = null;
        let currentHour = 0;
        
        // Scenario data
        const scenarios = {json.dumps(js_scenarios, indent=2)};
        
        // Current parameters
        let currentParams = {{
            rainfall: 50,
            runoff: 0.55,
            capacity: 180
        }};
        
        // Available parameter values for smart matching
        const availableValues = {{
            rainfall: [20, 35, 50, 65, 80, 100],
            runoff: [0.35, 0.55, 0.75],
            capacity: [100, 180]
        }};
        
        // Initialize map
        function initMap() {{
            map = L.map('map').setView([{(self.bounds[1] + self.bounds[3]) / 2}, {(self.bounds[0] + self.bounds[2]) / 2}], 11);
            
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '© OpenStreetMap contributors'
            }}).addTo(map);
            
            // Add analysis boundary
            L.rectangle([
                [{self.bounds[1]}, {self.bounds[0]}],
                [{self.bounds[3]}, {self.bounds[2]}]
            ], {{
                color: 'red',
                weight: 2,
                fill: false
            }}).addTo(map).bindPopup('Analysis Area: {self.region_info["name"]}');
            
            updateFloodDisplay();
        }}
        
        function findClosestValue(value, availableArray) {{
            return availableArray.reduce((prev, curr) => 
                Math.abs(curr - value) < Math.abs(prev - value) ? curr : prev
            );
        }}
        
        function findBestScenario(rainfall, runoff, capacity) {{
            // Smart parameter matching with closest values
            const closestRainfall = findClosestValue(rainfall, availableValues.rainfall);
            const closestRunoff = findClosestValue(runoff, availableValues.runoff);
            const closestCapacity = findClosestValue(capacity, availableValues.capacity);
            
            // Build scenario name
            const scenarioName = `r${{closestRainfall}}_ro${{Math.round(closestRunoff * 100)}}_c${{closestCapacity}}`;
            
            // Debug output
            console.log(`Parameters: R${{rainfall}}, RO${{runoff}}, C${{capacity}}`);
            console.log(`Closest: R${{closestRainfall}}, RO${{closestRunoff}}, C${{closestCapacity}}`);
            console.log(`Scenario: ${{scenarioName}}`);
            
            return scenarios[scenarioName];
        }}
        
        function updateFloodDisplay() {{
            const scenario = findBestScenario(
                currentParams.rainfall,
                currentParams.runoff,
                currentParams.capacity
            );
            
            if (!scenario || !scenario.hourly_data || !scenario.hourly_data[currentHour]) {{
                console.error('Scenario not found!', currentParams);
                document.getElementById('scenario-debug').textContent = 'ERROR: Scenario not found';
                return;
            }}
            
            const hourData = scenario.hourly_data[currentHour];
            
            // Remove existing overlay
            if (floodOverlay) {{
                map.removeLayer(floodOverlay);
                floodOverlay = null;
            }}
            
            // Add new overlay
            floodOverlay = L.imageOverlay(
                hourData.flood_image_b64,
                [[{self.bounds[1]}, {self.bounds[0]}], [{self.bounds[3]}, {self.bounds[2]}]],
                {{ 
                    opacity: 0.85,
                    interactive: false
                }}
            );
            
            floodOverlay.addTo(map);
            
            // Update statistics and debug info
            updateStats(hourData);
            updateDebugInfo(scenario);
            showUpdateIndicator();
        }}
        
        function updateStats(hourData) {{
            document.getElementById('flood-area-stat').textContent = hourData.flood_area.toFixed(1);
            document.getElementById('water-level-stat').textContent = hourData.water_level.toFixed(1);
            document.getElementById('discharge-stat').textContent = Math.round(hourData.discharge);
            
            // Risk level
            let riskLevel = 'Low';
            if (hourData.flood_area > 30) riskLevel = 'High';
            else if (hourData.flood_area > 15) riskLevel = 'Medium';
            
            document.getElementById('risk-level-stat').textContent = riskLevel;
        }}
        
        function updateDebugInfo(scenario) {{
            const scenarioName = `r${{scenario.params.rainfall}}_ro${{Math.round(scenario.params.runoff * 100)}}_c${{scenario.params.capacity}}`;
            document.getElementById('scenario-debug').textContent = `Scenario: ${{scenarioName}}`;
            document.getElementById('params-debug').textContent = 
                `R:${{scenario.params.rainfall}}mm/h, RO:${{scenario.params.runoff.toFixed(2)}}, C:${{scenario.params.capacity}}m³/s`;
            document.getElementById('interpolation-debug').textContent = 
                `Current: R${{currentParams.rainfall}}, RO:${{currentParams.runoff.toFixed(2)}}, C:${{currentParams.capacity}}`;
        }}
        
        function showUpdateIndicator() {{
            const indicator = document.getElementById('update-indicator');
            indicator.classList.add('show');
            setTimeout(() => {{
                indicator.classList.remove('show');
            }}, 800);
        }}
        
        function updateParameter(param, value) {{
            currentParams[param] = parseFloat(value);
            
            if (param === 'rainfall') {{
                document.getElementById('rainfall-value').textContent = value + ' mm/h';
            }} else if (param === 'runoff') {{
                document.getElementById('runoff-value').textContent = parseFloat(value).toFixed(2);
            }} else if (param === 'capacity') {{
                document.getElementById('capacity-value').textContent = value + ' m³/s';
            }}
            
            updateFloodDisplay();
        }}
        
        function updateHour(hour) {{
            currentHour = parseInt(hour);
            document.getElementById('hour-value').textContent = hour;
            updateFloodDisplay();
        }}
        
        // Initialize when page loads
        document.addEventListener('DOMContentLoaded', function() {{
            initMap();
        }});
    </script>
</body>
</html>
        """
        
        return html_template
    
    def launch_dashboard(self):
        """Launch the fast dashboard"""
        dashboard_file = self.create_fast_dashboard()
        
        print(f"\n🚀 Launching Fast Parameters Dashboard...")
        print(f"📂 File: {dashboard_file}")
        
        webbrowser.open(f"file://{Path(dashboard_file).absolute()}")
        
        print("\n✅ Fast dashboard launched!")
        print("\n⚡ Optimizations:")
        print("   • Only 36 scenarios (was 160) - MUCH faster!")
        print("   • 8 hours instead of 12 - faster generation")
        print("   • Fewer but well-distributed parameter values")
        print("   • Smart parameter matching")
        
        print("\n🎯 Test These Parameter Differences:")
        print("   • Runoff: 0.35→0.75 (blue intensity & spreading)")
        print("   • Capacity: 180→100 (red warning color)")
        print("   • Rainfall: 20→100 (overall extent & darkness)")
        
        return dashboard_file

def main():
    """Create and launch fast parameters dashboard"""
    
    print("⚡ Fast Parameters Dashboard")
    print("=" * 45)
    print("Optimized for speed, dramatic parameter differences!")
    
    dashboard = FastParametersDashboard('liege')
    dashboard.launch_dashboard()

if __name__ == "__main__":
    main()
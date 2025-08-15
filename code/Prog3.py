from robodk.robolink import Robolink, ITEM_TYPE_ROBOT, ITEM_TYPE_TOOL
from robodk.robomath import *
import numpy as np
import random
import os

# Connect to RoboDK
RDK = Robolink()

# Get existing robot and tool
robot = RDK.Item('Fanuc CR-7iA/L', ITEM_TYPE_ROBOT)
laser_tool = RDK.Item('Fiber Laser Head', ITEM_TYPE_TOOL)

if not robot.Valid():
    print("Error: Robot not found")
    exit()

print("Starting material and environmental realism simulation...")

# Function to create copper sheet with triangles
def create_copper_sheet(width=500, height=300, thickness=5):
    """Create copper sheet using manual triangles"""
    w, h, t = width/2, height/2, thickness/2
    
    # Sheet vertices (flat parallelepiped)
    vertices = [
        [-w, -h, -t], [ w, -h, -t], [ w,  h, -t], [-w,  h, -t],  # bottom face
        [-w, -h,  t], [ w, -h,  t], [ w,  h,  t], [-w,  h,  t]   # top face
    ]
    
    # Triangles to form the sheet
    triangles = [
        # Top face (z = t) - main surface
        [4, 6, 5], [4, 7, 6],
        # Bottom face (z = -t)
        [0, 1, 2], [0, 2, 3],
        # Side edges
        [0, 4, 1], [1, 4, 5],  # front
        [2, 6, 7], [2, 7, 3],  # back
        [0, 3, 7], [0, 7, 4],  # left
        [1, 5, 6], [1, 6, 2]   # right
    ]
    
    # Convert to point list
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Create main copper sheet
print("Creating copper sheet...")
try:
    sheet_triangles = create_copper_sheet(500, 300, 5)  # 500x300x5mm
    sheet = RDK.AddShape('Copper Sheet', sheet_triangles)
    sheet.setPose(transl(0, 0, 0))  # Central position
    
    # Realistic copper base color
    copper_color = [0.72, 0.45, 0.20, 1.0]  # Realistic copper color
    sheet.setColor(copper_color)
    print("Copper sheet created successfully")
    
except Exception as e:
    print(f"Error creating sheet: {e}")
    sheet = None

# Apply textures for realism
print("Applying textures and visual effects...")
if sheet and sheet.Valid():
    # Check if texture files exist
    texture_files = ['copper_reflective.jpg', 'copper.jpg', 'metal_texture.jpg']
    texture_found = False
    
    for texture_file in texture_files:
        if os.path.exists(texture_file):
            try:
                sheet.setTexture(texture_file)
                print(f"Texture '{texture_file}' applied correctly")
                texture_found = True
                break
            except Exception as e:
                print(f"Error applying texture '{texture_file}': {e}")
    
    if not texture_found:
        print("No texture files found, using procedural color")
        # Metallic effect using color variations
        metallic_color = [0.8, 0.5, 0.25, 0.9]  # Copper with reflection
        sheet.setColor(metallic_color)
        
        # Create simulated reflection pattern with additional shapes
        try:
            for i in range(5):
                reflection = RDK.AddShape(f'Reflection_{i}', create_copper_sheet(100, 50, 1))
                x_pos = random.uniform(-200, 200)
                y_pos = random.uniform(-100, 100)
                reflection.setPose(transl(x_pos, y_pos, 3))
                reflection.setColor([0.9, 0.6, 0.3, 0.3])  # Subtle reflection
                
        except Exception as e:
            print(f"Error creating reflections: {e}")

# Simulate thickness variation (thicker section)
print("Creating variable thickness section...")
try:
    thick_triangles = create_copper_sheet(100, 100, 20)  # Thicker section
    thick_part = RDK.AddShape('Thick Section', thick_triangles)
    
    if sheet and sheet.Valid():
        # Position over main sheet
        thick_part.setPose(transl(100, 50, 12.5))  # Centered on thickness difference
    else:
        thick_part.setPose(transl(100, 50, 10))
    
    # Slightly different color for thickness
    thick_color = [0.75, 0.48, 0.22, 1.0]
    thick_part.setColor(thick_color)
    print("Thick section created successfully")
    
except Exception as e:
    print(f"Error creating thick section: {e}")

# Environmental factors - Dust particles
print("Adding environmental particles...")
dust_particles = []

def create_sphere_triangles(radius=2, resolution=6):
    """Create simple sphere with triangles"""
    vertices = []
    triangles = []
    
    # Create sphere vertices (simplified icosahedral method)
    # Only use some points for simplicity
    for i in range(resolution):
        for j in range(resolution):
            theta = 2 * np.pi * i / resolution
            phi = np.pi * j / (resolution - 1)
            x = radius * np.sin(phi) * np.cos(theta)
            y = radius * np.sin(phi) * np.sin(theta)
            z = radius * np.cos(phi)
            vertices.append([x, y, z])
    
    # Create simple triangles (only some for efficiency)
    triangle_points = []
    for i in range(min(8, len(vertices))):  # Maximum 8 points
        # Create basic triangles from center
        if i < len(vertices) - 1:
            triangle_points.extend([0, 0, 0])  # center
            triangle_points.extend(vertices[i])
            triangle_points.extend(vertices[i + 1])
    
    # If not enough points, create simple octahedron
    if len(triangle_points) < 9:
        oct_vertices = [
            [radius, 0, 0], [-radius, 0, 0],
            [0, radius, 0], [0, -radius, 0],
            [0, 0, radius], [0, 0, -radius]
        ]
        triangle_points = []
        triangles_oct = [
            [0,2,4], [2,1,4], [1,3,4], [3,0,4],  # upper
            [0,4,2], [2,4,1], [1,4,3], [3,4,0]   # lower (inverted)
        ]
        for tri in triangles_oct:
            for vertex_idx in tri:
                triangle_points.extend(oct_vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Create dust particles
for i in range(20):
    try:
        dust_size = random.uniform(1, 3)  # Variable size
        dust_triangles = create_sphere_triangles(dust_size, 4)  # Low resolution
        dust = RDK.AddShape(f'Dust_{i}', dust_triangles)
        
        # Random position in workspace
        x_pos = random.uniform(-500, 500)
        y_pos = random.uniform(-500, 500)
        z_pos = random.uniform(0, 200)
        dust.setPose(transl(x_pos, y_pos, z_pos))
        
        # Transparent gray color for dust
        dust.setColor([0.8, 0.8, 0.8, 0.3])
        dust_particles.append(dust)
        
    except Exception as e:
        if i == 0:  # Only show error once
            print(f"Error creating dust particles: {e}")

print(f"Created {len(dust_particles)} dust particles")

# Wind disturbance simulation (particle movement)
print("Simulating environmental effects...")
try:
    for step in range(50):  # 50 simulation steps
        for i, dust in enumerate(dust_particles):
            if dust and dust.Valid():
                # Get current position
                current_pose = dust.Pose()
                current_pos = current_pose.Pos()
                
                # Apply simulated wind movement
                wind_x = random.uniform(-2, 2)  # Random movement in X
                wind_y = random.uniform(-1, 1)  # Less movement in Y
                wind_z = random.uniform(-0.5, 0.5)  # Slight vertical movement
                
                # New position
                new_x = current_pos[0] + wind_x
                new_y = current_pos[1] + wind_y  
                new_z = max(0, current_pos[2] + wind_z)  # Don't go below ground
                
                # Limit to workspace area
                new_x = max(-600, min(600, new_x))
                new_y = max(-600, min(600, new_y))
                new_z = max(0, min(300, new_z))
                
                dust.setPose(transl(new_x, new_y, new_z))
        
        # Update every 10 steps for performance
        if step % 10 == 0:
            RDK.Render(False)
            
except Exception as e:
    print(f"Error in wind simulation: {e}")

# Simulate cuts/grooves in the sheet
print("Adding cut marks...")
try:
    if sheet and sheet.Valid():
        # Create grooves as dark lines
        groove_lines = []
        
        # Main horizontal groove
        groove_points = [
            [-200, 0, 6], [-100, 0, 6], [0, 0, 6], [100, 0, 6], [200, 0, 6]
        ]
        
        # Secondary vertical groove
        groove_points.extend([
            [0, -100, 6], [0, -50, 6], [0, 0, 6], [0, 50, 6], [0, 100, 6]
        ])
        
        # Create small cut marks
        for point in groove_points:
            groove_lines.extend(point)
        
        groove_matrix = np.array(groove_lines).reshape(3, len(groove_lines)//3)
        groove = RDK.AddShape('Cut Groove', groove_matrix.tolist())
        groove.setColor([0.1, 0.1, 0.1, 1])  # Black for cuts
        print("Cut marks added")
        
except Exception as e:
    print(f"Error creating grooves: {e}")

# Environmental disturbance effects on robot (simple simulation)
print("Simulating environmental effects on robot...")
if robot.Valid():
    try:
        original_pose = robot.Pose()
        
        # Apply small perturbations (wind/vibration simulation)
        for i in range(10):
            # Small perturbation
            disturbance_x = random.uniform(-2, 2)
            disturbance_y = random.uniform(-2, 2)
            disturbance_z = random.uniform(-1, 1)
            
            # Apply temporary perturbation
            disturbed_pose = original_pose * transl(disturbance_x, disturbance_y, disturbance_z)
            robot.setPose(disturbed_pose)
            
            RDK.Render(False)
            
            # Small pause
            import time
            time.sleep(0.1)
        
        # Return to original position
        robot.setPose(original_pose)
        print("Perturbation effects simulated")
        
    except Exception as e:
        print(f"Error in perturbation simulation: {e}")

# Final rendering
try:
    RDK.Render()
    print("\nMaterial and environmental realism added correctly.")
    print("\nImplemented features:")
    print("- Copper sheet with realistic texture/color")
    print("- Variable thickness section")
    print(f"- {len(dust_particles)} environmental particles")
    print("- Simulated wind effects")
    print("- Laser cut marks")
    print("- Environmental perturbations on robot")
    
except Exception as e:
    print(f"Error in final rendering: {e}")

print("\nRealism simulation completed.")
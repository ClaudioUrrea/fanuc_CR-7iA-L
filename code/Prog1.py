from robodk.robolink import Robolink, ITEM_TYPE_ROBOT, ITEM_TYPE_TOOL
from robodk.robomath import *
import numpy as np
import os

RDK = Robolink()

# Get existing robot and tool
robot = RDK.Item('Fanuc CR-7iA/L', ITEM_TYPE_ROBOT)
laser_tool = RDK.Item('Fiber Laser Head', ITEM_TYPE_TOOL)

# Activate the tool
if laser_tool.Valid():
    robot.setTool(laser_tool)
else:
    print("Error: Tool 'Fiber Laser Head' not found. Check the name.")
    exit()

# Method 1: Create triangles manually (correct method)
print("Creating laser beam with triangles...")

# Cylinder parameters
n_sides = 8
radius = 2.5
height = 500

# Create list of triangles (each triangle = 3 points = 9 values)
triangle_points = []

# Generate base circle vertices
base_bottom = []
base_top = []
for i in range(n_sides):
    angle = 2 * np.pi * i / n_sides
    x = radius * np.cos(angle)
    y = radius * np.sin(angle)
    base_bottom.append([x, y, 0])
    base_top.append([x, y, height])

# Lateral surface (rectangles divided into 2 triangles each)
for i in range(n_sides):
    next_i = (i + 1) % n_sides
    
    # First triangle of lateral rectangle
    triangle_points.extend(base_bottom[i])      # v1
    triangle_points.extend(base_top[i])         # v2
    triangle_points.extend(base_bottom[next_i]) # v3
    
    # Second triangle of lateral rectangle
    triangle_points.extend(base_bottom[next_i]) # v1
    triangle_points.extend(base_top[i])         # v2
    triangle_points.extend(base_top[next_i])    # v3

# Bottom base (triangles from center)
center_bottom = [0, 0, 0]
for i in range(n_sides):
    next_i = (i + 1) % n_sides
    triangle_points.extend(center_bottom)       # center
    triangle_points.extend(base_bottom[next_i]) # next vertex
    triangle_points.extend(base_bottom[i])      # current vertex

# Top base (triangles from center)
center_top = [0, 0, height]
for i in range(n_sides):
    next_i = (i + 1) % n_sides
    triangle_points.extend(center_top)          # center
    triangle_points.extend(base_top[i])         # current vertex
    triangle_points.extend(base_top[next_i])    # next vertex

# Convert to 3xN matrix
num_points = len(triangle_points) // 3
triangle_matrix = np.array(triangle_points).reshape(3, num_points)

print(f"Triangle matrix shape: {triangle_matrix.shape}")
print(f"Total number of points: {num_points}")
print(f"Number of triangles: {num_points // 3}")

try:
    beam = RDK.AddShape('Laser Beam', triangle_matrix.tolist())
    beam.setPose(reltool(laser_tool.Pose(), 0, 0, -250))
    beam.setColor([1, 0, 0, 0.7])  # Semi-transparent red
    print("Laser beam created successfully")
except Exception as e:
    print(f"Error creating laser beam: {e}")
    
    # Alternative method: use simple cube as approximation
    print("Trying to create beam with simple shape...")
    try:
        # Create a cube and scale it to simulate the beam
        cube_points = [
            # Front face
            -2.5, -2.5,    0,  # v1
             2.5, -2.5,    0,  # v2
             2.5,  2.5,    0,  # v3
            -2.5, -2.5,    0,  # v1
             2.5,  2.5,    0,  # v3
            -2.5,  2.5,    0,  # v4
            
            # Back face
            -2.5, -2.5, 500,   # v5
             2.5,  2.5, 500,   # v7
             2.5, -2.5, 500,   # v6
            -2.5, -2.5, 500,   # v5
            -2.5,  2.5, 500,   # v8
             2.5,  2.5, 500,   # v7
            
            # Left face
            -2.5, -2.5,   0,   # v1
            -2.5,  2.5,   0,   # v4
            -2.5, -2.5, 500,   # v5
            -2.5,  2.5,   0,   # v4
            -2.5,  2.5, 500,   # v8
            -2.5, -2.5, 500,   # v5
            
            # Right face
             2.5, -2.5,   0,   # v2
             2.5, -2.5, 500,   # v6
             2.5,  2.5,   0,   # v3
             2.5,  2.5,   0,   # v3
             2.5, -2.5, 500,   # v6
             2.5,  2.5, 500,   # v7
            
            # Top face
            -2.5,  2.5,   0,   # v4
             2.5,  2.5,   0,   # v3
            -2.5,  2.5, 500,   # v8
             2.5,  2.5,   0,   # v3
             2.5,  2.5, 500,   # v7
            -2.5,  2.5, 500,   # v8
            
            # Bottom face
            -2.5, -2.5,   0,   # v1
            -2.5, -2.5, 500,   # v5
             2.5, -2.5,   0,   # v2
             2.5, -2.5,   0,   # v2
            -2.5, -2.5, 500,   # v5
             2.5, -2.5, 500    # v6
        ]
        
        # Convert to 3xN matrix
        cube_matrix = np.array(cube_points).reshape(3, len(cube_points)//3)
        beam = RDK.AddShape('Laser Beam', cube_matrix.tolist())
        beam.setPose(reltool(laser_tool.Pose(), 0, 0, -250))
        beam.setColor([1, 0, 0, 0.7])
        print("Laser beam (cubic shape) created successfully")
        
    except Exception as e2:
        print(f"Error also with simple shape: {e2}")

# Simulate sparks
print("Creating sparks...")
for i in range(5):
    try:
        # Create sphere manually (more compatible method)
        sphere_radius = 2
        sphere_triangles = []
        
        # Create simple sphere with few triangles (basic icosahedron)
        # Only 8 triangles for simplicity
        vertices = [
            [ 0,  0,  sphere_radius],  # top
            [ sphere_radius,  0,  0],  # front
            [ 0,  sphere_radius,  0],  # right
            [-sphere_radius,  0,  0],  # back
            [ 0, -sphere_radius,  0],  # left
            [ 0,  0, -sphere_radius]   # bottom
        ]
        
        # Sphere triangles
        triangles = [
            [0,1,2], [0,2,3], [0,3,4], [0,4,1],  # top
            [5,2,1], [5,3,2], [5,4,3], [5,1,4]   # bottom
        ]
        
        sphere_points = []
        for tri in triangles:
            for vertex_idx in tri:
                sphere_points.extend(vertices[vertex_idx])
        
        # Convert to 3xN matrix
        sphere_matrix = np.array(sphere_points).reshape(3, len(sphere_points)//3)
        
        spark = RDK.AddShape(f'Spark{i}', sphere_matrix.tolist())
        spark_pose = reltool(laser_tool.Pose(), 
                             np.random.uniform(-10, 10),   # Random X ±10mm
                             np.random.uniform(-10, 10),   # Random Y ±10mm
                             -100 + i * 20)                # Staggered Z
        spark.setPose(spark_pose)
        spark.setColor([1, 0.5, 0, 0.8])  # Transparent orange
        
    except Exception as e:
        print(f"Error creating spark {i}: {e}")

# Thermal distortion
print("Applying thermal effects...")
sheet = RDK.Item('Copper_Sheet')
if sheet.Valid():
    if os.path.exists('thermal_distortion.png'):
        try:
            sheet.setTexture('thermal_distortion.png')
            print("Texture applied correctly")
        except Exception as e:
            print(f"Error applying texture: {e}")
    else:
        print("Texture file not found, applying thermal color")
        # Hot copper color
        sheet.setColor([0.8, 0.4, 0.2, 1])
else:
    print("Copper sheet not found in scene")

# Update view
try:
    RDK.Render()
    print("Laser visual effects added correctly.")
except Exception as e:
    print(f"Error rendering: {e}")

print("Process completed.")
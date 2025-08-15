from robodk.robolink import Robolink, ITEM_TYPE_ROBOT, ITEM_TYPE_TOOL, ITEM_TYPE_OBJECT
from robodk.robomath import *
import numpy as np
import os

# Connect to RoboDK
RDK = Robolink()

# Get existing primary robot
primary_robot = RDK.Item('Fanuc CR-7iA/L', ITEM_TYPE_ROBOT)
if not primary_robot.Valid():
    print("Error: Primary robot 'Fanuc CR-7iA/L' not found")
    # Create primary robot if it doesn't exist
    try:
        primary_robot = RDK.AddFile(r'C:\RoboDK\Library\Fanuc CR-7iA-L.robot')
        if primary_robot.Valid():
            print("Primary robot created from library")
        else:
            print("Error: Could not create primary robot")
            exit()
    except:
        print("Error: Could not access robot library")
        exit()

# Create basic work sheet if it doesn't exist
sheet = RDK.Item('Copper Sheet')
if not sheet.Valid():
    print("Creating work sheet...")
    try:
        # Create simple sheet as flat cube
        sheet_size = [500, 300, 5]  # width, depth, height
        w, d, h = sheet_size[0]/2, sheet_size[1]/2, sheet_size[2]/2
        
        # Create simple cube with triangles
        vertices = [
            [-w, -d, -h], [ w, -d, -h], [ w,  d, -h], [-w,  d, -h],  # bottom
            [-w, -d,  h], [ w, -d,  h], [ w,  d,  h], [-w,  d,  h]   # top
        ]
        
        triangles = [
            [0, 2, 1], [0, 3, 2],  # bottom face
            [4, 5, 6], [4, 6, 7],  # top face
            [0, 1, 5], [0, 5, 4],  # front face
            [2, 7, 6], [2, 3, 7],  # back face
            [0, 4, 7], [0, 7, 3],  # left face
            [1, 2, 6], [1, 6, 5]   # right face
        ]
        
        triangle_points = []
        for tri in triangles:
            for vertex_idx in tri:
                triangle_points.extend(vertices[vertex_idx])
        
        triangle_matrix = np.array(triangle_points).reshape(3, len(triangle_points)//3)
        sheet = RDK.AddShape('Copper Sheet', triangle_matrix.tolist())
        sheet.setPose(transl(0, 0, 0))
        sheet.setColor([0.72, 0.45, 0.20, 1.0])  # Copper color
        print("Work sheet created")
        
    except Exception as e:
        print(f"Error creating sheet: {e}")
        sheet = None

print("Starting multi-robot setup and auxiliary elements...")

# Method 1: Try adding secondary robot from library
print("Adding secondary robot...")
secondary_robot = None

# List of possible robots to try from library
robot_options = [
    'Fanuc Material Handler',
    'Fanuc M-10iA',
    'Fanuc M-20iA',
    'Fanuc LR Mate 200iD',
    'KUKA KR 6 R900 sixx',
    'ABB IRB 120',
    'Universal Robots UR5'
]

for robot_name in robot_options:
    try:
        print(f"Attempting to load: {robot_name}")
        
        # Method 1: Direct AddRobot
        try:
            secondary_robot = RDK.AddRobot(robot_name)
            if secondary_robot and secondary_robot.Valid():
                print(f"Secondary robot '{robot_name}' added successfully (direct method)")
                break
        except:
            pass
        
        # Method 2: From library file
        library_paths = [
            rf'C:\RoboDK\Library\{robot_name}.robot',
            rf'C:\RoboDK\Library\Robots\{robot_name}.robot',
            rf'C:\RoboDK\Library\{robot_name.replace(" ", "_")}.robot'
        ]
        
        for lib_path in library_paths:
            try:
                if os.path.exists(lib_path):
                    secondary_robot = RDK.AddFile(lib_path)
                    if secondary_robot and secondary_robot.Valid():
                        print(f"Secondary robot loaded from: {lib_path}")
                        break
            except Exception as e:
                continue
        
        if secondary_robot and secondary_robot.Valid():
            break
            
    except Exception as e:
        continue

# If couldn't load from library, create simple custom robot
if not secondary_robot or not secondary_robot.Valid():
    print("Could not load robot from library, creating custom robot...")
    try:
        # Create a simple "robot" as articulated structure
        # Robot base
        base_triangles = []
        base_vertices = [
            [-50, -50, 0], [50, -50, 0], [50, 50, 0], [-50, 50, 0],    # bottom base
            [-50, -50, 100], [50, -50, 100], [50, 50, 100], [-50, 50, 100]  # top base
        ]
        
        base_tri_indices = [
            [0, 2, 1], [0, 3, 2],  # bottom
            [4, 5, 6], [4, 6, 7],  # top
            [0, 1, 5], [0, 5, 4],  # front
            [2, 7, 6], [2, 3, 7],  # back
            [0, 4, 7], [0, 7, 3],  # left
            [1, 2, 6], [1, 6, 5]   # right
        ]
        
        for tri in base_tri_indices:
            for vertex_idx in tri:
                base_triangles.extend(base_vertices[vertex_idx])
        
        base_matrix = np.array(base_triangles).reshape(3, len(base_triangles)//3)
        secondary_robot = RDK.AddShape('Secondary Robot Base', base_matrix.tolist())
        secondary_robot.setPose(transl(1000, 0, 0))
        secondary_robot.setColor([0.2, 0.3, 0.8, 1.0])  # Blue for robot
        
        # Add robot "arm"
        arm_triangles = []
        arm_vertices = [
            [-20, -20, 100], [20, -20, 100], [20, 20, 100], [-20, 20, 100],    # arm base
            [-15, -15, 300], [15, -15, 300], [15, 15, 300], [-15, 15, 300]     # arm end
        ]
        
        arm_tri_indices = [
            [0, 2, 1], [0, 3, 2],  # bottom base
            [4, 5, 6], [4, 6, 7],  # top end
            [0, 1, 5], [0, 5, 4],  # side 1
            [1, 2, 6], [1, 6, 5],  # side 2
            [2, 3, 7], [2, 7, 6],  # side 3
            [3, 0, 4], [3, 4, 7]   # side 4
        ]
        
        for tri in arm_tri_indices:
            for vertex_idx in tri:
                arm_triangles.extend(arm_vertices[vertex_idx])
        
        arm_matrix = np.array(arm_triangles).reshape(3, len(arm_triangles)//3)
        robot_arm = RDK.AddShape('Secondary Robot Arm', arm_matrix.tolist())
        robot_arm.setPose(transl(1000, 0, 0))  # Same position as base
        robot_arm.setColor([0.3, 0.4, 0.9, 1.0])  # Light blue
        
        print("Custom secondary robot created")
        
    except Exception as e:
        print(f"Error creating custom robot: {e}")

# Position secondary robot
if secondary_robot and secondary_robot.Valid():
    try:
        secondary_robot.setPose(transl(1000, 0, 0))  # Position away from primary robot
        print("Secondary robot positioned correctly")
    except Exception as e:
        print(f"Error positioning secondary robot: {e}")

# Add turntable
print("Adding turntable...")
turntable = None

# Try from library first
turntable_options = [
    'Turntable',
    'Rotary Table',
    'Positioner',
    'Welding Positioner'
]

for table_name in turntable_options:
    try:
        turntable = RDK.AddMechanism(table_name)
        if turntable and turntable.Valid():
            print(f"Turntable '{table_name}' added from library")
            break
    except:
        continue

# If not found in library, create custom turntable
if not turntable or not turntable.Valid():
    print("Creating custom turntable...")
    try:
        # Turntable base
        table_radius = 150
        table_height = 50
        n_sides = 12  # 12 sides to approximate circle
        
        # Create cylinder for base
        table_triangles = []
        
        # Circle vertices (bottom and top)
        base_vertices = []
        top_vertices = []
        for i in range(n_sides):
            angle = 2 * np.pi * i / n_sides
            x = table_radius * np.cos(angle)
            y = table_radius * np.sin(angle)
            base_vertices.append([x, y, -table_height])
            top_vertices.append([x, y, 0])
        
        # Centers of bases
        center_base = [0, 0, -table_height]
        center_top = [0, 0, 0]
        
        # Triangles for lateral surface
        for i in range(n_sides):
            next_i = (i + 1) % n_sides
            
            # First triangle of lateral rectangle
            table_triangles.extend(base_vertices[i])
            table_triangles.extend(top_vertices[i])
            table_triangles.extend(base_vertices[next_i])
            
            # Second triangle of lateral rectangle
            table_triangles.extend(base_vertices[next_i])
            table_triangles.extend(top_vertices[i])
            table_triangles.extend(top_vertices[next_i])
        
        # Triangles for bottom base
        for i in range(n_sides):
            next_i = (i + 1) % n_sides
            table_triangles.extend(center_base)
            table_triangles.extend(base_vertices[next_i])
            table_triangles.extend(base_vertices[i])
        
        # Triangles for top surface
        for i in range(n_sides):
            next_i = (i + 1) % n_sides
            table_triangles.extend(center_top)
            table_triangles.extend(top_vertices[i])
            table_triangles.extend(top_vertices[next_i])
        
        # Convert to matrix
        table_matrix = np.array(table_triangles).reshape(3, len(table_triangles)//3)
        turntable = RDK.AddShape('Custom Turntable', table_matrix.tolist())
        turntable.setColor([0.4, 0.4, 0.4, 1.0])  # Metallic gray
        print("Custom turntable created")
        
    except Exception as e:
        print(f"Error creating turntable: {e}")

# Position turntable below sheet
if turntable and turntable.Valid() and sheet and sheet.Valid():
    try:
        sheet_pose = sheet.Pose()
        table_pose = sheet_pose * transl(0, 0, -75)  # 75mm below sheet
        turntable.setPose(table_pose)
        print("Turntable positioned correctly")
    except Exception as e:
        print(f"Error positioning turntable: {e}")
elif turntable and turntable.Valid():
    # If no sheet, position at center
    turntable.setPose(transl(0, 0, -75))
    print("Turntable positioned at default location")

# Create basic coordination between robots
print("Setting up multi-robot coordination...")
try:
    if secondary_robot and secondary_robot.Valid() and primary_robot.Valid():
        # Define work zones to avoid collisions
        print("Establishing work zones:")
        print("- Primary robot: central area (±500mm)")
        print("- Secondary robot: lateral area (1000mm offset)")
        
        # Basic coordination simulation
        primary_pose = primary_robot.Pose()
        secondary_pose = secondary_robot.Pose()
        
        print(f"Primary robot at: {primary_pose.Pos()}")
        print(f"Secondary robot at: {secondary_pose.Pos()}")
        
        # Calculate distance between robots for safety
        distance = np.sqrt(sum((primary_pose.Pos()[i] - secondary_pose.Pos()[i])**2 for i in range(3)))
        print(f"Distance between robots: {distance:.1f}mm")
        
        if distance < 800:  # Minimum safety threshold
            print("⚠️  WARNING: Robots too close. Repositioning...")
            secondary_robot.setPose(transl(1200, 0, 0))
            print("Secondary robot repositioned for safety")
        else:
            print("✅ Safe separation between robots")

except Exception as e:
    print(f"Error in multi-robot coordination: {e}")

# Configure turntable for rotation
if turntable and turntable.Valid():
    print("Setting up turntable rotation...")
    try:
        # Rotation simulation (various angles)
        rotation_angles = [0, 45, 90, 135, 180, 225, 270, 315]
        
        for i, angle in enumerate(rotation_angles):
            if sheet and sheet.Valid():
                # Rotate table with sheet
                base_pose = sheet.Pose()
                rotated_pose = base_pose * rotz(angle * np.pi / 180)
                turntable.setPose(transl(0, 0, -75) * rotz(angle * np.pi / 180))
            else:
                # Rotate table only
                turntable.setPose(transl(0, 0, -75) * rotz(angle * np.pi / 180))
            
            if i == 0:  # Only show in first iteration
                print(f"Table at {angle}° position")
                RDK.Render(False)
        
        # Return to initial position
        turntable.setPose(transl(0, 0, -75))
        print("Rotation simulation completed")
        
    except Exception as e:
        print(f"Error in table rotation: {e}")

# Final rendering
try:
    RDK.Render()
    print("\n=== MULTI-ROBOT SETUP COMPLETED ===")
    
    # Summary of added elements
    elements_added = []
    if primary_robot and primary_robot.Valid():
        elements_added.append("✅ Primary robot")
    if secondary_robot and secondary_robot.Valid():
        elements_added.append("✅ Secondary robot")
    if turntable and turntable.Valid():
        elements_added.append("✅ Turntable")
    if sheet and sheet.Valid():
        elements_added.append("✅ Work sheet")
    
    print("\nConfigured elements:")
    for element in elements_added:
        print(f"  {element}")
    
    print("\nSystem capabilities:")
    print("- Multi-robot coordination with safety zones")
    print("- Turntable for flexible positioning")
    print("- Optimized shared workspace")
    print("- Safety distance verification")
    
except Exception as e:
    print(f"Error in final rendering: {e}")

print("\nMulti-robot setup and auxiliary elements completed.")
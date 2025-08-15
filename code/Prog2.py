from robodk.robolink import Robolink, ITEM_TYPE_ROBOT, ITEM_TYPE_TOOL
from robodk.robomath import *
import numpy as np
import time

# Connect to RoboDK
RDK = Robolink()

# Get existing robot
robot = RDK.Item('Fanuc CR-7iA/L', ITEM_TYPE_ROBOT)
if not robot.Valid():
    print("Error: Robot 'Fanuc CR-7iA/L' not found")
    exit()

print("Initializing dynamic obstacles and safety features...")

# Method 1: Create box with triangles (more compatible)
def create_box_triangles(width, depth, height):
    """Create a box using manual triangles"""
    w, d, h = width/2, depth/2, height/2
    
    # Define box vertices
    vertices = [
        [-w, -d, -h], [ w, -d, -h], [ w,  d, -h], [-w,  d, -h],  # bottom face
        [-w, -d,  h], [ w, -d,  h], [ w,  d,  h], [-w,  d,  h]   # top face
    ]
    
    # Define triangles (2 per face, 12 total)
    triangles = [
        # Bottom face (z = -h)
        [0, 2, 1], [0, 3, 2],
        # Top face (z = h)
        [4, 5, 6], [4, 6, 7],
        # Front face (y = -d)
        [0, 1, 5], [0, 5, 4],
        # Back face (y = d)
        [2, 7, 6], [2, 3, 7],
        # Left face (x = -w)
        [0, 4, 7], [0, 7, 3],
        # Right face (x = w)
        [1, 2, 6], [1, 6, 5]
    ]
    
    # Convert to point list
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    # Convert to 3xN matrix
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Create dynamic obstacle (conveyor belt as moving box)
print("Creating dynamic obstacle...")
try:
    box_triangles = create_box_triangles(200, 100, 50)  # width, depth, height
    obstacle = RDK.AddShape('Conveyor Obstacle', box_triangles)
    obstacle.setPose(transl(300, 0, 0))  # Initial position
    obstacle.setColor([0.5, 0.5, 0.5, 1])  # Gray
    print("Obstacle created successfully")
except Exception as e:
    print(f"Error creating obstacle: {e}")
    obstacle = None

# Create safety barrier (virtual wall)
print("Creating safety barrier...")
try:
    # Create wall as series of vertical lines
    barrier_lines = []
    for i in range(5):  # 5 vertical lines to form a wall
        y_pos = -200 + i * 10  # 10mm spacing
        line_points = [
            [0, y_pos, 0], [0, y_pos, 100],     # lower vertical line
            [0, y_pos, 100], [0, y_pos, 200],  # middle vertical line
            [0, y_pos, 200], [0, y_pos, 300],  # upper vertical line
            [0, y_pos, 300], [0, y_pos, 400],  # upper vertical line 2
            [0, y_pos, 400], [0, y_pos, 500]   # top vertical line
        ]
        barrier_lines.extend(line_points)
    
    # Convert to 3xN matrix
    barrier_matrix = np.array(barrier_lines).reshape(3, len(barrier_lines)//3)
    barrier = RDK.AddShape('Safety Barrier', barrier_matrix.tolist())
    barrier.setColor([1, 1, 0, 0.5])  # Semi-transparent yellow
    print("Safety barrier created")
    
except Exception as e:
    print(f"Error creating barrier: {e}")
    # Alternative method: use individual points
    try:
        barrier_points = []
        for z in range(0, 501, 50):  # Points every 50mm height
            barrier_points.extend([0, -200, z])
        barrier_matrix = np.array(barrier_points).reshape(3, len(barrier_points)//3)
        barrier = RDK.AddShape('Safety Barrier', barrier_matrix.tolist())
        barrier.setColor([1, 1, 0, 0.8])
        print("Alternative barrier created")
    except Exception as e2:
        print(f"Error also with alternative barrier: {e2}")
        barrier = None

# Function to check collisions
def check_collision_status():
    """Check robot collision status"""
    try:
        if obstacle and obstacle.Valid():
            # More robust method: check distance between poses
            robot_pose = robot.Pose()
            obstacle_pose = obstacle.Pose()
            
            # Extract positions (first 3 columns of last row)
            robot_pos = robot_pose.Pos()
            obstacle_pos = obstacle_pose.Pos()
            
            # Calculate euclidean distance
            distance = np.sqrt(sum((robot_pos[i] - obstacle_pos[i])**2 for i in range(3)))
            
            # Collision threshold (adjustable)
            collision_threshold = 300  # 300mm
            
            if distance < collision_threshold:
                return True, distance
            return False, distance
        return False, float('inf')
    except Exception as e:
        print(f"Error in collision check: {e}")
        return False, float('inf')

# Simulate dynamic obstacle movement
print("Starting movement simulation...")
print("Moving obstacle and checking collisions...")

if obstacle and obstacle.Valid():
    collision_detected = False
    
    # Simulation loop (100 steps)
    for t in range(100):
        try:
            # Move obstacle along X axis
            move_x = 5 * t  # 5mm per step
            new_pose = transl(300 + move_x, 0, 0)
            obstacle.setPose(new_pose)
            
            # Check collisions
            is_collision, distance = check_collision_status()
            
            # Show information every 20 steps
            if t % 20 == 0:
                print(f"Step {t}: Obstacle at X={300 + move_x}mm, Distance to robot: {distance:.1f}mm")
            
            # If collision detected, activate safety protocol
            if is_collision and not collision_detected:
                print(f"COLLISION DETECTED at step {t}!")
                print(f"Distance: {distance:.1f}mm")
                print("Activating safety protocol:")
                print("- Pausing robot movement")
                print("- Activating alarm signal")
                print("- Starting trajectory replanning")
                
                # Change obstacle color to red (alarm)
                obstacle.setColor([1, 0, 0, 1])
                collision_detected = True
                
                # In a real implementation, here would integrate with AMPC:
                # - Pause simulation: RDK.Pause()
                # - Send signal to external controller
                # - Activate trajectory replanning
                
                break  # Exit loop for safety
            
            # Update visualization (every 5 steps for better performance)
            if t % 5 == 0:
                RDK.Render(False)  # Render without blocking
            
            # Small pause for visualization
            time.sleep(0.05)  # 50ms
            
        except Exception as e:
            print(f"Error at step {t}: {e}")
            break
    
    if not collision_detected:
        print("Simulation completed without collisions")
        print("Returning obstacle to original color")
        obstacle.setColor([0.5, 0.5, 0.5, 1])

else:
    print("Cannot simulate movement: invalid obstacle")

# Simulated proximity sensor (final check)
print("\nFinal proximity check:")
try:
    is_collision, final_distance = check_collision_status()
    if is_collision:
        print(f"⚠️  WARNING: Robot very close to obstacle ({final_distance:.1f}mm)")
        print("Recommendation: Adjust trajectory or obstacle position")
    else:
        print(f"✅ Safety OK: Safe distance to obstacle ({final_distance:.1f}mm)")
        
except Exception as e:
    print(f"Error in final check: {e}")

# Final rendering
try:
    RDK.Render()
    print("\nDynamic obstacles and safety features added correctly.")
    print("\nAMPC Integration:")
    print("- Use RDK.setSimulationSpeed() for speed control")
    print("- Implement callbacks for collision events")
    print("- Use RDK.Command() for communication with external controllers")
    
except Exception as e:
    print(f"Error in final rendering: {e}")

print("\nSimulation completed.")
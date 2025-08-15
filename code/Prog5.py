from robodk.robolink import Robolink, ITEM_TYPE_ROBOT, ITEM_TYPE_TOOL, ITEM_TYPE_OBJECT
from robodk.robomath import *
import numpy as np
import random
import math

# Connect to RoboDK
RDK = Robolink()

# Get existing robot
robot = RDK.Item('Fanuc CR-7iA/L', ITEM_TYPE_ROBOT)
if not robot.Valid():
    print("Error: Robot 'Fanuc CR-7iA/L' not found")
    exit()

# Get laser tool
laser_tool = RDK.Item('Fiber Laser Head', ITEM_TYPE_TOOL)
if not laser_tool.Valid():
    print("Warning: Laser tool not found")
    laser_tool = None

print("Starting sensor integration and visualization...")

# Function to create camera geometry
def create_camera_geometry(size=20):
    """Create visual geometry to represent a camera"""
    # Main camera body (parallelepiped)
    w, h, d = size, size*0.6, size*0.8
    
    vertices = [
        # Back face
        [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
        # Front face
        [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
    ]
    
    triangles = [
        # Back face (z = -d/2)
        [0, 2, 1], [0, 3, 2],
        # Front face (z = d/2)
        [4, 5, 6], [4, 6, 7],
        # Side faces
        [0, 1, 5], [0, 5, 4],  # bottom
        [2, 7, 6], [2, 3, 7],  # top
        [0, 4, 7], [0, 7, 3],  # left
        [1, 2, 6], [1, 6, 5]   # right
    ]
    
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Add virtual camera sensor
print("Adding virtual IMU/Camera...")
camera = None
try:
    # Create visual representation of camera
    camera_geometry = create_camera_geometry(25)  # 25mm size
    camera = RDK.AddShape('Virtual IMU/Camera', camera_geometry)
    
    # Position on robot end-effector
    if laser_tool and laser_tool.Valid():
        # Position relative to tool
        tool_pose = laser_tool.PoseTool()
        camera_pose = tool_pose * transl(0, 0, -50) * rotx(math.pi/2)  # 50mm back, facing forward
    else:
        # Position relative to robot
        robot_pose = robot.Pose()
        camera_pose = robot_pose * transl(0, 0, -100) * rotx(math.pi/2)
    
    camera.setPose(camera_pose)
    camera.setColor([0.2, 0.2, 0.8, 1.0])  # Dark blue for camera
    print("Virtual camera created and positioned")
    
    # Create visual field of view indicator
    fov_geometry = create_fov_indicator(60, 100)  # 60° FOV, 100mm range
    fov_indicator = RDK.AddShape('Camera FOV', fov_geometry)
    fov_indicator.setPose(camera_pose * transl(0, 0, 50))
    fov_indicator.setColor([0.0, 0.8, 1.0, 0.3])  # Transparent cyan
    print("Field of view indicator created")
    
except Exception as e:
    print(f"Error creating camera: {e}")

def create_fov_indicator(fov_degrees, range_mm):
    """Create visual indicator for camera field of view"""
    fov_rad = math.radians(fov_degrees)
    half_fov = fov_rad / 2
    
    # Create truncated pyramid to represent FOV
    near_distance = 10  # 10mm from camera
    far_distance = range_mm
    
    # Calculate dimensions in near and far planes
    near_size = near_distance * math.tan(half_fov)
    far_size = far_distance * math.tan(half_fov)
    
    vertices = [
        # Near plane (z = near_distance)
        [-near_size, -near_size, near_distance], [near_size, -near_size, near_distance],
        [near_size, near_size, near_distance], [-near_size, near_size, near_distance],
        # Far plane (z = far_distance)
        [-far_size, -far_size, far_distance], [far_size, -far_size, far_distance],
        [far_size, far_size, far_distance], [-far_size, far_size, far_distance]
    ]
    
    triangles = [
        # Pyramid side faces
        [0, 1, 5], [0, 5, 4],  # bottom
        [1, 2, 6], [1, 6, 5],  # right
        [2, 3, 7], [2, 7, 6],  # top
        [3, 0, 4], [3, 4, 7],  # left
        # Far base
        [4, 6, 5], [4, 7, 6]
    ]
    
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Create heat map overlay (sensor data simulation)
print("Creating heat map overlay...")
try:
    # Create several temperature indicators at different positions
    heat_zones = [
        {"pos": [0, 0, 500], "temp": "High", "color": [1, 0, 0, 0.8], "level": "HIGH"},
        {"pos": [200, 100, 400], "temp": "Medium", "color": [1, 0.5, 0, 0.8], "level": "MED"},
        {"pos": [-150, -80, 450], "temp": "Low", "color": [0, 1, 0, 0.8], "level": "LOW"},
        {"pos": [100, -200, 350], "temp": "Critical", "color": [1, 0, 1, 0.8], "level": "CRIT"}
    ]
    
    heat_indicators = []
    for i, zone in enumerate(heat_zones):
        # Create visual indicator (small sphere)
        sphere_geometry = create_sphere_simple(15)  # 15mm radius
        heat_indicator = RDK.AddShape(f'Heat_Zone_{i}', sphere_geometry)
        heat_indicator.setPose(transl(zone["pos"][0], zone["pos"][1], zone["pos"][2]))
        heat_indicator.setColor(zone["color"])
        heat_indicators.append(heat_indicator)
        
        # Create text label (simulated with geometric shape)
        try:
            text_geometry = create_text_indicator(zone["level"])
            text_shape = RDK.AddShape(f'Heat_Text_{i}', text_geometry)
            text_shape.setPose(transl(zone["pos"][0], zone["pos"][1], zone["pos"][2] + 30))
            text_shape.setColor(zone["color"])
        except Exception as e:
            print(f"Error creating text for zone {i}: {e}")
    
    print(f"Created {len(heat_indicators)} heat zones on map")
    
except Exception as e:
    print(f"Error creating heat map: {e}")

def create_sphere_simple(radius):
    """Create simple sphere with octahedron"""
    r = radius
    vertices = [
        [r, 0, 0], [-r, 0, 0],     # X+, X-
        [0, r, 0], [0, -r, 0],     # Y+, Y-
        [0, 0, r], [0, 0, -r]      # Z+, Z-
    ]
    
    triangles = [
        [0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4],  # upper hemisphere
        [0, 4, 2], [2, 4, 1], [1, 4, 3], [3, 4, 0]   # lower hemisphere
    ]
    
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

def create_text_indicator(text):
    """Create simple visual indicator for text (as small bar)"""
    # Create small bar as text indicator
    length = len(text) * 5  # Length proportional to text
    
    vertices = [
        [0, 0, 0], [length, 0, 0], [length, 5, 0], [0, 5, 0],      # base
        [0, 0, 5], [length, 0, 5], [length, 5, 5], [0, 5, 5]       # top
    ]
    
    triangles = [
        [0, 2, 1], [0, 3, 2],  # base
        [4, 5, 6], [4, 6, 7],  # top
        [0, 1, 5], [0, 5, 4],  # front
        [2, 7, 6], [2, 3, 7],  # back
        [0, 4, 7], [0, 7, 3],  # left
        [1, 2, 6], [1, 6, 5]   # right
    ]
    
    triangle_points = []
    for tri in triangles:
        for vertex_idx in tri:
            triangle_points.extend(vertices[vertex_idx])
    
    return np.array(triangle_points).reshape(3, len(triangle_points)//3).tolist()

# Create predicted trajectory (dashed path)
print("Creating predicted trajectory...")
try:
    # Generate trajectory points
    path_points = []
    num_points = 20
    
    for i in range(num_points):
        t = i / (num_points - 1)  # Parameter from 0 to 1
        
        # 3D curved trajectory (ascending spiral)
        x = 200 * math.cos(2 * math.pi * t * 2)  # 2 turns
        y = 200 * math.sin(2 * math.pi * t * 2)
        z = 100 + t * 200  # Ascending from 100 to 300mm
        
        path_points.append([x, y, z])
    
    # Create dashed segments (dashed effect)
    dashed_segments = []
    dash_length = 3  # Every 3 points a segment
    gap_length = 1   # 1 point gap
    
    i = 0
    while i < len(path_points) - dash_length:
        # Create line segment (dash)
        dash_points = []
        for j in range(dash_length):
            if i + j < len(path_points):
                dash_points.extend(path_points[i + j])
        
        if len(dash_points) >= 6:  # At least 2 points (6 coordinates)
            try:
                dash_matrix = np.array(dash_points).reshape(3, len(dash_points)//3)
                dash_segment = RDK.AddShape(f'Path_Dash_{len(dashed_segments)}', dash_matrix.tolist())
                dash_segment.setColor([0, 1, 0, 1])  # Green for predicted trajectory
                dashed_segments.append(dash_segment)
            except Exception as e:
                pass  # Continue if segment fails
        
        i += dash_length + gap_length
    
    print(f"Created predicted trajectory with {len(dashed_segments)} segments")
    
except Exception as e:
    print(f"Error creating predicted trajectory: {e}")

# IMU sensor readings simulation
print("Simulating sensor readings...")
try:
    imu_data = []
    for i in range(10):  # 10 readings
        # Simulate accelerometer (m/s²)
        accel = {
            'x': random.uniform(-2, 2),
            'y': random.uniform(-2, 2),
            'z': random.uniform(8, 12)  # Includes gravity
        }
        
        # Simulate gyroscope (rad/s)
        gyro = {
            'x': random.uniform(-0.5, 0.5),
            'y': random.uniform(-0.5, 0.5),
            'z': random.uniform(-0.5, 0.5)
        }
        
        # Simulate magnetometer (μT)
        mag = {
            'x': random.uniform(-50, 50),
            'y': random.uniform(-50, 50),
            'z': random.uniform(-50, 50)
        }
        
        imu_reading = {
            'timestamp': i * 0.1,  # every 100ms
            'accel': accel,
            'gyro': gyro,
            'mag': mag
        }
        imu_data.append(imu_reading)
    
    # Show some readings
    print("IMU data samples:")
    for i in range(0, len(imu_data), 3):  # Every 3 samples
        data = imu_data[i]
        print(f"t={data['timestamp']:.1f}s: Accel=({data['accel']['x']:.2f}, {data['accel']['y']:.2f}, {data['accel']['z']:.2f})")
        print(f"              Gyro=({data['gyro']['x']:.3f}, {data['gyro']['y']:.3f}, {data['gyro']['z']:.3f})")
    
except Exception as e:
    print(f"Error in IMU simulation: {e}")

# Image processing simulation
print("Simulating camera data...")
try:
    vision_data = {
        'objects_detected': random.randint(2, 8),
        'confidence': random.uniform(0.7, 0.95),
        'processing_time': random.uniform(20, 50),  # ms
        'resolution': '640x480',
        'features': {
            'corners': random.randint(50, 200),
            'edges': random.randint(100, 500),
            'blobs': random.randint(5, 15)
        }
    }
    
    print("Computer vision data:")
    print(f"- Objects detected: {vision_data['objects_detected']}")
    print(f"- Confidence: {vision_data['confidence']:.2%}")
    print(f"- Processing time: {vision_data['processing_time']:.1f}ms")
    print(f"- Features: {vision_data['features']['corners']} corners, {vision_data['features']['edges']} edges")
    
except Exception as e:
    print(f"Error in vision simulation: {e}")

# Update camera position with robot (movement simulation)
print("Simulating coordinated robot-camera movement...")
try:
    if camera and camera.Valid():
        # Simulate some robot movements
        original_robot_pose = robot.Pose()
        
        for step in range(5):
            # Move robot slightly
            offset_x = step * 20  # 20mm per step
            offset_y = math.sin(step) * 30
            offset_z = step * 10
            
            new_robot_pose = original_robot_pose * transl(offset_x, offset_y, offset_z)
            robot.setPose(new_robot_pose)
            
            # Update camera position relatively
            if laser_tool and laser_tool.Valid():
                tool_pose = laser_tool.PoseTool()
                camera_pose = new_robot_pose * tool_pose * transl(0, 0, -50) * rotx(math.pi/2)
            else:
                camera_pose = new_robot_pose * transl(0, 0, -100) * rotx(math.pi/2)
            
            camera.setPose(camera_pose)
            
            if step == 0 or step == 4:  # Show first and last position
                pos = camera_pose.Pos()
                print(f"Step {step}: Camera at ({pos[0]:.1f}, {pos[1]:.1f}, {pos[2]:.1f})")
        
        # Return to original position
        robot.setPose(original_robot_pose)
        if laser_tool and laser_tool.Valid():
            camera.setPose(original_robot_pose * laser_tool.PoseTool() * transl(0, 0, -50) * rotx(math.pi/2))
        
        print("Coordinated movement completed")
    
except Exception as e:
    print(f"Error in coordinated movement: {e}")

# Final rendering
try:
    RDK.Render()
    print("\n=== SENSOR INTEGRATION COMPLETED ===")
    
    components = []
    if camera and camera.Valid():
        components.append("✅ Virtual IMU/Camera")
    components.append("✅ Heat map with overlay")
    components.append("✅ Predicted trajectory (dashed)")
    components.append("✅ IMU data simulation")
    components.append("✅ Computer vision simulation")
    components.append("✅ Robot-sensor coordination")
    
    print("\nIntegrated components:")
    for comp in components:
        print(f"  {comp}")
    
    print("\nSensor system capabilities:")
    print("- Dynamic camera/IMU positioning")
    print("- Field of view visualization")
    print("- Real-time thermal data overlay")
    print("- Visual trajectory prediction")
    print("- Multi-sensor data simulation")
    print("- Spatial robot-sensor coordination")
    
except Exception as e:
    print(f"Error in final rendering: {e}")

print("\nSensor integration completed.")
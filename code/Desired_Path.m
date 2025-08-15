% ——————————————————————————————————————————————————————————————
% This script extracts (the first time) or loads (on subsequent runs)
% the perimeter of 'Trayectoria_deseada.png', scales it to 618×618 mm,
% and plots it in fluorescent green with Palatino Linotype and a true minus sign,
% extending the Y-axis height for extra headroom.
% ——————————————————————————————————————————————————————————————

% 1) Set up file paths
scriptFullPath = mfilename('fullpath');
[scriptDir, ~, ~] = fileparts(scriptFullPath);
imgFile = fullfile(scriptDir, 'Desired_Path.png');
matFile = fullfile(scriptDir, 'Desired_Path.mat');

% 2) Load pre-computed contour if available
if isfile(matFile)
    S    = load(matFile, 'x_mm', 'y_mm');
    x_mm = S.x_mm;
    y_mm = S.y_mm;
else
    % 3) Verify image exists
    if ~isfile(imgFile)
        error('Could not find image file "%s". Make sure it is in the same folder as this script.', imgFile);
    end

    % 4) Read and binarize the image
    I  = imread(imgFile);
    G  = rgb2gray(I);
    BW = imbinarize(G, 200/255);

    % 5) Extract the exterior boundary
    B          = bwboundaries(BW, 'noholes');
    contour_px = B{1};
    rows = contour_px(:,1);
    cols = contour_px(:,2);

    % 6) Compute bounding box and scaling factor
    minRow = min(rows);  maxRow = max(rows);
    Hpx    = maxRow - minRow;
    scale  = 618 / Hpx;   % mm per pixel

    % 7) Convert pixel indices to millimeters (origin at lower-left)
    x_mm = (cols - min(cols)) * scale;
    y_mm = (maxRow - rows) * scale;

    % 8) Save for future runs
    save(matFile, 'x_mm', 'y_mm');
end

% —————— Rotation of Desired Trajectory by 90 Degrees Clockwise ——————

% Apply rotation matrix to the coordinates (90 degrees clockwise)
rotation_matrix = [0 1; -1 0];  % 90-degree clockwise rotation matrix
rotated_coords = (rotation_matrix * [x_mm'; y_mm']);  % Transpose to match the matrix dimensions

% Extract rotated coordinates
x_mm_rotated = rotated_coords(1, :);
y_mm_rotated = rotated_coords(2, :);

% 9) Plot the rotated contour in fluorescent green and extend Y-axis
hF = figure('Name','Scaled Perimeter (618×618 mm)','Color','w');
hA = axes(hF);
plot(hA, x_mm_rotated, y_mm_rotated, 'LineWidth', 2, 'Color', [0 1 0]);  % fluorescent green

% 10) Configure axes appearance
hA.FontName             = 'Palatino Linotype';
hA.FontSize             = 14;             % tick label size
hA.TickLabelInterpreter = 'tex';          % use true minus sign
hA.Box                  = 'on';
hA.GridLineStyle        = '-';
hA.MinorGridLineStyle   = ':';
hA.GridAlpha            = 0.3;
hA.MinorGridAlpha       = 0.1;
grid(hA, 'on');
grid(hA, 'minor');

% 11) Set axis limits and aspect ratio
%axis equal;                         % set 1:1 aspect
axis([-100 700 -700 100]);            % set x to [−100,700] and set y to [−700,100]
axis manual;                        % lock limits so they aren't autoscaled

% 12) Label axes and title
xlabel(hA, 'x [mm]', ...
    'FontName','Palatino Linotype','FontSize',16,'Interpreter','tex');
ylabel(hA, 'y [mm]', ...
    'FontName','Palatino Linotype','FontSize',16,'Interpreter','tex');

print('Desired_Path', '-dtiff', '-r600');
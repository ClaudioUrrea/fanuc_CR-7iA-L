%% Comparative Performance Analysis Plot
clear; clc; close all;

% Data from Table 2
scenarios = {'Nominal', 'Uncertain Payload', 'Disturbances', 'Obstacles'};
rmse_ampc = [0.014, 0.013, 0.016, 0.011];
rmse_non = [0.020, 0.022, 0.025, 0.018];
rmse_baselines = [0.015, 0.014, 0.013]; % [004, 016, 028]
energy_ampc = [125, 132, 140, 128];
comp_time_ampc = [0.6, 0.4, 0.5, 0.7];

% Figure setup
hF = figure('Position', [100, 100, 1200, 400], 'Name', 'Comparative Performance Analysis', 'Color', 'w');

% Define exact subplot positions manually for perfect uniformity
subplot_width = 0.26;
subplot_height = 0.65;
subplot_bottom = 0.26;
subplot_left = [0.065, 0.4, 0.736];

% Subplot 1: RMSE Comparison
hA1 = subplot('Position', [subplot_left(1), subplot_bottom, subplot_width, subplot_height]);
bar_data = [rmse_ampc; rmse_non; rmse_baselines(2)*ones(1,4); rmse_baselines(1)*ones(1,4); rmse_baselines(3)*ones(1,4)]';
bar(bar_data);
set(gca, 'XTickLabel', scenarios);
ylabel('RMSE (m)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('RMSE Comparison', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
legend('AMPC', 'Non-Adaptive', '[16]', '[20]', '[25]', 'FontName', 'Palatino Linotype', 'FontSize', 14, 'Interpreter', 'tex');
grid on; 
set(hA1, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA1, 'minor');
ylim(hA1, [0 0.054]);

% Subplot 2: Energy Consumption
hA2 = subplot('Position', [subplot_left(2), subplot_bottom, subplot_width, subplot_height]);
bar(energy_ampc);
set(gca, 'XTickLabel', scenarios);
ylabel('Energy (J)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Energy Consumption', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
grid on; 
set(hA2, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA2, 'minor');

% Subplot 3: Computation Time
hA3 = subplot('Position', [subplot_left(3), subplot_bottom, subplot_width, subplot_height]);
h_box = boxplot(comp_time_ampc, scenarios);
ylabel('Computation Time (ms)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Computation Time', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
grid on;
set(h_box(6,:), 'LineWidth', 2.0, 'Color', [0.8 0.1 0.1]); % Thicker, darker red median lines
set(h_box(1,:), 'LineWidth', 2.0); % Thicker box outlines
set(h_box(2,:), 'LineWidth', 2.0); % Thicker whiskers
set(h_box(3,:), 'LineWidth', 2.0); % Thicker lower whiskers
set(h_box(4,:), 'LineWidth', 2.0); % Thicker upper whiskers
set(h_box(5,:), 'LineWidth', 2.0); % Thicker box lines
set(hA3, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA3, 'minor');
ylim(hA3, [0.35 0.75]);

% Force all subplots to have exactly the same position after creation
set(hA1, 'Position', [subplot_left(1), subplot_bottom, subplot_width, subplot_height]);
set(hA2, 'Position', [subplot_left(2), subplot_bottom, subplot_width, subplot_height]);
set(hA3, 'Position', [subplot_left(3), subplot_bottom, subplot_width, subplot_height]);

% Save figure
print('Figure6_ComparativePerformance', '-dpng', '-r300');
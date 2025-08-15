%% Enhanced API Latency Analysis
% Measures and analyzes RoboDK API call latencies with uncertainty modeling

clear; clc; close all;

%% Simulation Parameters
n_cycles = 100;                   % Number of measurement cycles
warmup_cycles = 10;               % Warmup cycles to exclude
base_latency_mean = 2.5;          % Base latency mean (ms)
base_latency_std = 0.3;           % Base latency std deviation (ms)

% Network uncertainty parameters
network_delay_mean = 1.2;         % Additional network delay mean (ms)
network_delay_std = 0.8;          % Network delay std deviation (ms)
packet_loss_prob = 0.05;          % Probability of packet loss/retry

%% Initialize Arrays
latencies_nom = zeros(n_cycles, 1);     % Nominal latencies
latencies_unc = zeros(n_cycles, 1);     % Uncertain latencies
api_success = true(n_cycles, 1);        % API call success flags

fprintf('Measuring API latencies over %d cycles...\n', n_cycles);

%% Simulate API Latency Measurements
for i = 1:n_cycles
    % Progress indicator
    if mod(i, 20) == 0
        fprintf('Completed %d/%d cycles\n', i, n_cycles);
    end
    
    % Simulate nominal API call latency
    tic;
    % Simulate actual API call with realistic base latency
    base_latency = max(0.1, normrnd(base_latency_mean, base_latency_std));
    pause(base_latency / 1000); % Convert ms to seconds for pause
    measured_time = toc;
    
    latencies_nom(i) = measured_time * 1000; % Convert to ms
    
    % Simulate uncertain conditions
    uncertain_delay = 0;
    
    % Add network jitter/congestion
    network_jitter = normrnd(network_delay_mean, network_delay_std);
    uncertain_delay = uncertain_delay + max(0, network_jitter);
    
    % Simulate occasional packet loss/retry (adds significant delay)
    if rand < packet_loss_prob
        retry_delay = exprnd(10); % Exponential distribution for retry delay
        uncertain_delay = uncertain_delay + retry_delay;
        api_success(i) = false;
    end
    
    % Add system load variability
    system_load_factor = 1 + 0.3 * rand; % 0-30% additional load
    uncertain_delay = uncertain_delay * system_load_factor;
    
    latencies_unc(i) = latencies_nom(i) + uncertain_delay;
end

%% Remove Warmup Cycles
if warmup_cycles > 0
    latencies_nom = latencies_nom(warmup_cycles+1:end);
    latencies_unc = latencies_unc(warmup_cycles+1:end);
    api_success = api_success(warmup_cycles+1:end);
    fprintf('Excluded %d warmup cycles from analysis\n', warmup_cycles);
end

%% Statistical Analysis
stats_nom = compute_latency_stats(latencies_nom, 'Nominal');
stats_unc = compute_latency_stats(latencies_unc, 'Uncertain');

% Compute percentiles
percentiles = [50, 90, 95, 99];
p_nom = prctile(latencies_nom, percentiles);
p_unc = prctile(latencies_unc, percentiles);

%% Display Results
fprintf('\n=== LATENCY ANALYSIS RESULTS ===\n');
fprintf('Measurement cycles: %d (after warmup)\n', length(latencies_nom));
fprintf('API failures: %d (%.1f%%)\n', sum(~api_success), 100*mean(~api_success));
fprintf('\nNOMINAL CONDITIONS:\n');
display_stats(stats_nom, p_nom, percentiles);
fprintf('\nUNCERTAIN CONDITIONS:\n');
display_stats(stats_unc, p_unc, percentiles);

%% FIGURE 1: Distribution and Comparison (Subplots 1, 2, 3)
hF1 = figure('Position', [100, 100, 1400, 500], 'Name', 'RoboDK API Latency Analysis - Distribution and Comparison', 'Color', 'w');

% Define standardized subplot positions for Figure 1 (horizontal layout)
subplot_width = 0.24;
subplot_height = 0.65;
subplot_left = [0.08, 0.38, 0.68];
subplot_bottom = 0.20;

% Subplot 1: Histograms with better binning
hA1 = subplot('Position', [subplot_left(1), subplot_bottom, subplot_width, subplot_height]);
edges = 0:0.5:max([latencies_nom; latencies_unc])+1;
h1 = histogram(latencies_nom, 'BinEdges', edges, 'FaceColor', [0.2 0.6 1], ...
               'FaceAlpha', 0.7, 'EdgeColor', 'none');
hold on;
h2 = histogram(latencies_unc, 'BinEdges', edges, 'FaceColor', [1 0.4 0.2], ...
               'FaceAlpha', 0.7, 'EdgeColor', 'none');
xlabel('Latency (ms)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
ylabel('Frequency', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('API Call Latency Distribution', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
legend('Nominal', 'Uncertain', 'Location', 'northeast', 'FontName', 'Palatino Linotype', 'FontSize', 14, 'Interpreter', 'tex');
grid on;
set(hA1, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA1, 'minor');
ylim(hA1, [0 22]);

% Subplot 2: Box plots for comparison
hA2 = subplot('Position', [subplot_left(2), subplot_bottom, subplot_width, subplot_height]);
h_box = boxplot([latencies_nom, latencies_unc], 'Labels', {'Nominal', 'Uncertain'});
ylabel('Latency (ms)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Latency Box Plots', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
% Improve boxplot line thickness
set(h_box(6,:), 'LineWidth', 2.0, 'Color', [0.8 0.1 0.1]); % Thicker median lines
set(h_box(1,:), 'LineWidth', 2.0); % Thicker box outlines
set(h_box(2,:), 'LineWidth', 2.0); % Thicker whiskers
set(h_box(3,:), 'LineWidth', 2.0); % Thicker lower whiskers
set(h_box(4,:), 'LineWidth', 2.0); % Thicker upper whiskers
set(h_box(5,:), 'LineWidth', 2.0); % Thicker box lines
grid on;
set(hA2, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA2, 'minor');

% Subplot 3: Time series plot
hA3 = subplot('Position', [subplot_left(3), subplot_bottom, subplot_width, subplot_height]);
plot(1:length(latencies_nom), latencies_nom, 'b.-', 'MarkerSize', 4, 'LineWidth', 1.5);
hold on;
plot(1:length(latencies_unc), latencies_unc, 'r.-', 'MarkerSize', 4, 'LineWidth', 1.5);
% Highlight failed API calls
failed_idx = find(~api_success(warmup_cycles+1:end));
if ~isempty(failed_idx)
    scatter(failed_idx, latencies_unc(failed_idx), 80, 'rx', 'LineWidth', 2);
end
xlabel('Cycle Number', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
ylabel('Latency (ms)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Latency Time Series', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
legend('Nominal', 'Uncertain', 'Failed Calls', 'Location', 'northeast', 'FontName', 'Palatino Linotype', 'FontSize', 14, 'Interpreter', 'tex');
grid on;
set(hA3, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA3, 'minor');
xlim(hA3, [0 91]);
ylim(hA3, [0 45]);

%% FIGURE 2: Statistical Analysis (Subplots 4, 5, 6)
hF2 = figure('Position', [150, 150, 1400, 500], 'Name', 'RoboDK API Latency Analysis - Statistical Analysis', 'Color', 'w');

% Define standardized subplot positions for Figure 2 (horizontal layout)
subplot_width = 0.24;
subplot_height = 0.65;
subplot_left = [0.08, 0.38, 0.68];
subplot_bottom = 0.20;

% Subplot 4: Cumulative distribution
hA4 = subplot('Position', [subplot_left(1), subplot_bottom, subplot_width, subplot_height]);
[f_nom, x_nom] = ecdf(latencies_nom);
[f_unc, x_unc] = ecdf(latencies_unc);
stairs(x_nom, f_nom, 'b-', 'LineWidth', 1.5);
hold on;
stairs(x_unc, f_unc, 'r-', 'LineWidth', 1.5);
xlabel('Latency (ms)', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
ylabel('Cumulative Probability', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Cumulative Distribution Function', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
legend('Nominal', 'Uncertain', 'Location', 'southeast', 'FontName', 'Palatino Linotype', 'FontSize', 14, 'Interpreter', 'tex');
grid on;
set(hA4, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA4, 'minor');
ylim(hA4, [0 1.02]);

% Subplot 5: Q-Q plot for normality check
hA5 = subplot('Position', [subplot_left(2), subplot_bottom, subplot_width, subplot_height]);
qqplot(latencies_nom);
% Improve Q-Q plot line thickness - moderate improvement
drawnow; % Ensure plot is fully rendered
lines = findobj(hA5, 'Type', 'line');
for i = 1:length(lines)
    line = lines(i);
    color = get(line, 'Color');
    % Check for red line (reference line)
    if length(color) == 3 && abs(color(1) - 1) < 0.1 && abs(color(2) - 0) < 0.1 && abs(color(3) - 0) < 0.1
        set(line, 'LineWidth', 2.5, 'Color', [0.8 0.1 0.1]); % Moderate red line
    % Check for blue line (data points line)
    elseif length(color) == 3 && abs(color(1) - 0) < 0.1 && abs(color(2) - 0) < 0.1 && abs(color(3) - 1) < 0.1
        set(line, 'LineWidth', 2.5, 'Color', [0.1 0.1 0.8]); % Moderate blue line
    % For any other lines, make them moderately thicker
    else
        current_width = get(line, 'LineWidth');
        set(line, 'LineWidth', max(1.5, current_width * 1.5));
    end
end
xlabel('Standard Normal Quantiles', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
ylabel('Sample Quantiles', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
title('Q-Q Plot: Nominal Latencies', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');
grid on;
set(hA5, 'FontName', 'Palatino Linotype', 'FontSize', 14, 'TickLabelInterpreter', 'tex', 'Box', 'on', 'GridLineStyle', '-', 'MinorGridLineStyle', ':', 'GridAlpha', 0.3, 'MinorGridAlpha', 0.1);
grid(hA5, 'minor');

% Subplot 6: Statistical summary table
hA6 = subplot('Position', [subplot_left(3)-0.02, subplot_bottom, subplot_width, subplot_height]);
axis off;
stats_table = create_stats_table(stats_nom, stats_unc, p_nom, p_unc, percentiles);
text(-0.1, 0.96, stats_table, 'FontSize', 16, 'FontName', 'Palatino Linotype', ...
     'VerticalAlignment', 'top', 'Units', 'normalized', 'Interpreter', 'tex');
title('Statistical Summary', 'FontName', 'Palatino Linotype', 'FontSize', 16, 'Interpreter', 'tex');

%% Save Results
% Save Figure 1
figure(hF1);
print('Figure4A_LatencyDistribution', '-dpng', '-r300');

% Save Figure 2
figure(hF2);
print('Figure4B_LatencyStatistics', '-dpng', '-r300');

% Save data for further analysis
save('latency_data.mat', 'latencies_nom', 'latencies_unc', 'api_success', ...
     'stats_nom', 'stats_unc');

fprintf('\nResults saved to:\n');
fprintf('- Figure4A_LatencyDistribution.png (Distribution and Comparison)\n');
fprintf('- Figure4B_LatencyStatistics.png (Statistical Analysis)\n');
fprintf('- latency_data.mat (Data file)\n');

%% Functions
function stats = compute_latency_stats(data, label)
    stats.label = label;
    stats.mean = mean(data);
    stats.median = median(data);
    stats.std = std(data);
    stats.min = min(data);
    stats.max = max(data);
    stats.iqr = iqr(data);
    stats.cv = stats.std / stats.mean; % Coefficient of variation
    stats.n = length(data);
end

function display_stats(stats, percentiles_vals, percentiles_labels)
    fprintf('Mean: %.2f ms\n', stats.mean);
    fprintf('Median: %.2f ms\n', stats.median);
    fprintf('Std Dev: %.2f ms\n', stats.std);
    fprintf('Min/Max: %.2f / %.2f ms\n', stats.min, stats.max);
    fprintf('IQR: %.2f ms\n', stats.iqr);
    fprintf('CV: %.3f\n', stats.cv);
    for i = 1:length(percentiles_labels)
        fprintf('P%d: %.2f ms\n', percentiles_labels(i), percentiles_vals(i));
    end
end

function table_str = create_stats_table(stats_nom, stats_unc, p_nom, p_unc, percentiles)
    table_str = sprintf('    %-12s       %8s    %8s\n', 'Metric',  '   Nominal',  '  Uncertain');
    table_str = [table_str sprintf('    %-12s    %8s    %8s\n', '------------------', '-------------', '-------------')];
    table_str = [table_str sprintf('    %-12s   %8.2f         %8.2f\n','Mean (ms)', stats_nom.mean, stats_unc.mean)];
    table_str = [table_str sprintf('    %-12s  %8.2f         %8.2f\n','Median (ms)', stats_nom.median, stats_unc.median)];
    table_str = [table_str sprintf('    %-12s      %8.2f          %8.2f\n', 'Std Dev',        stats_nom.std,  stats_unc.std)];
    table_str = [table_str sprintf('    %-12s     %8.2f          %8.2f\n', 'Min (ms)',    stats_nom.min, stats_unc.min)];
    table_str = [table_str sprintf('    %-12s     %8.2f         %8.2f\n', 'Max (ms)',    stats_nom.max, stats_unc.max)];
    
    for i = 1:length(percentiles)
        label = sprintf('P%d (ms)', percentiles(i));
        table_str = [table_str sprintf('    %-12s      %8.2f          %8.2f\n', label, p_nom(i), p_unc(i))];
    end
    
    table_str = [table_str sprintf('    %-12s          %8.3f          %8.3f\n', 'CV', stats_nom.cv, stats_unc.cv)];
end
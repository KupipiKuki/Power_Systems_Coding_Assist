% MATPOWER 8.1 case9 AC power-flow smoke example.
% Run from a MATLAB or Octave session with MATPOWER on the path.

define_constants;
mpc = loadcase('case9');
results = runpf(mpc);

if ~results.success
    error('MATPOWER AC power flow did not converge for case9.');
end

bus_ids = results.bus(:, BUS_I);
vm_pu = results.bus(:, VM);
if numel(vm_pu) ~= 9 || any(~isfinite(vm_pu)) || any(vm_pu <= 0)
    error('case9 returned invalid bus voltage magnitudes.');
end

fprintf('BusID\tVoltagePU\n');
fprintf('%d\t%.6f\n', [bus_ids, vm_pu].');

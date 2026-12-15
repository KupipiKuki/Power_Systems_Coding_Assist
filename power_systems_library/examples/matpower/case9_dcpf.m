% MATPOWER 8.1: lossless DC power flow on case9.
define_constants;
r = rundcpf(loadcase('case9'), mpoption('verbose', 0, 'out.all', 0));
assert(r.success, 'DC power flow failed');
assert(all(isfinite(r.bus(:, VA))), 'Nonfinite bus angle');
balance = sum(r.gen(:, PG)) - sum(r.bus(:, PD));
assert(abs(balance) < 1e-6, 'DC generation/load imbalance');
assert(max(abs(r.branch(:, PF) + r.branch(:, PT))) < 1e-6, 'Nonzero DC branch losses');
fprintf('DC balance residual %.9g MW; bus angles (ID, deg):\n', balance);
fprintf('%d %.6f\n', r.bus(:, [BUS_I VA])');

% MATPOWER 8.1: AC OPF on the bundled case9 with MIPS.
define_constants;
opt = mpoption('model', 'AC', 'opf.ac.solver', 'MIPS', 'verbose', 0, 'out.all', 0);
r = runopf(loadcase('case9'), opt);
assert(r.success && isfinite(r.f), 'AC OPF failed or returned an invalid objective');
tol = 1e-3;
assert(all(r.bus(:, VM) >= r.bus(:, VMIN) - tol & r.bus(:, VM) <= r.bus(:, VMAX) + tol), 'Voltage limit violation');
assert(all(r.gen(:, PG) >= r.gen(:, PMIN) - tol & r.gen(:, PG) <= r.gen(:, PMAX) + tol), 'Active power limit violation');
assert(all(r.gen(:, QG) >= r.gen(:, QMIN) - tol & r.gen(:, QG) <= r.gen(:, QMAX) + tol), 'Reactive power limit violation');
rated = r.branch(:, RATE_A) > 0;
assert(all(hypot(r.branch(rated, PF), r.branch(rated, QF)) <= r.branch(rated, RATE_A) + tol), 'From-end rating violation');
assert(all(hypot(r.branch(rated, PT), r.branch(rated, QT)) <= r.branch(rated, RATE_A) + tol), 'To-end rating violation');
fprintf('MIPS AC OPF objective %.6f; total generation %.6f MW\n', r.f, sum(r.gen(:, PG)));

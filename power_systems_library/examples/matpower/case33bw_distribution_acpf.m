% MATPOWER 8.1: balanced AC power flow on the Baran-Wu distribution feeder.
define_constants;
mpc = loadcase('case33bw');
active = mpc.branch(:, BR_STATUS) > 0;
bus_ids = mpc.bus(:, BUS_I);
[ok_from, from] = ismember(mpc.branch(active, F_BUS), bus_ids);
[ok_to, to] = ismember(mpc.branch(active, T_BUS), bus_ids);
nb = numel(bus_ids);
assert(nb == 33 && nnz(active) == nb - 1 && all(ok_from & ok_to), 'Unexpected feeder topology');
ref = find(mpc.bus(:, BUS_TYPE) == REF);
assert(isscalar(ref), 'Expected exactly one reference bus');
adj = sparse([from; to], [to; from], 1, nb, nb);
seen = false(nb, 1);
seen(ref) = true;
for k = 1:nb - 1
    seen = seen | (adj * double(seen) > 0);
end
assert(all(seen), 'In-service branches do not connect all buses to the reference');

opt = mpoption('pf.alg', 'PQSUM', 'verbose', 0, 'out.all', 0);
r = runpf(mpc, opt);
assert(r.success == 1, 'Radial power flow failed');
assert(all(isfinite(r.bus(:, VM))) && all(r.bus(:, VM) > 0), 'Invalid bus voltages');
[min_vm, row] = min(r.bus(:, VM));
loss_mw = sum(r.branch(active, PF) + r.branch(active, PT));
balance = sum(r.gen(r.gen(:, GEN_STATUS) > 0, PG)) - sum(r.bus(:, PD)) - loss_mw;
assert(loss_mw > 0 && abs(balance) < 1e-5, 'Feeder active-power balance failed');
fprintf('case33bw PQSUM: buses=%d active_branches=%d min_bus=%d min_vm_pu=%.9f loss_mw=%.9f\n', ...
    nb, nnz(active), r.bus(row, BUS_I), min_vm, loss_mw);


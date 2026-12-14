# MATPOWER Coding Guide

Use for MATPOWER work in MATLAB or GNU Octave. MATPOWER is a MATLAB-language package for steady-state power-system simulation and optimization.

Official references:
- Documentation: https://matpower.org/doc/
- Source: https://github.com/MATPOWER/matpower
- Start with the User's Manual and Reference Manual; use function help and release notes for version-specific behavior.

Typical workflows:
- Build or edit a case struct with baseMVA, bus, gen, branch, and optional cost/data fields.
- Run AC power flow with runpf, DC power flow with rundcpf or suitable options, and OPF with runopf.
- Configure behavior with mpoption and inspect convergence and result fields.
- Use MOST for multi-period scheduling and related problems when needed.

Guardrails:
- Case matrices have defined column constants; prefer idx_bus, idx_gen, and idx_brch constants over unexplained numeric positions.
- Bus IDs are case data identifiers; do not assume array row number always equals bus number.
- Check bus types, generator status, reference-bus availability, branch status, and limits.
- Verify field units and conventions in the manual. Power data are generally MW/MVAr on a system MVA base.
- runpf solves a power flow and does not enforce all operational limits as an optimization problem. Use OPF for constrained dispatch and check solver status.
- Do not assume an optional solver is installed or available in both MATLAB and Octave.
- Check results.success and relevant constraint/flow fields before treating a result as valid.

Example shape:

    define_constants;
    mpc = loadcase('case9');
    mpopt = mpoption('verbose', 0, 'out.all', 0);
    results = runpf(mpc, mpopt);
    if ~results.success
        error('MATPOWER power flow did not converge');
    end

Confirm signatures and option names against the installed MATPOWER version before extending this pattern.

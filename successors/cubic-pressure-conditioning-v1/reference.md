# Complete PR pressure-conditioning boundary

Last updated: 2026-11-17

The [EN-02 producer](../../../storage-density/successors/cubic-gas-thermodynamics-v1/README.md)
supplies pure-fluid PR departures added coherently to one NIST molar ideal
chemical reference. Its [frozen model reference](../../../storage-density/successors/cubic-gas-thermodynamics-v1/reference.md)
records primary equations, parameter provenance and physical limits. This
consumer reads pinned JSON/source bytes without importing EN-02 code.
The earlier [ideal-gas consumer](../pressure-conditioning-v1/README.md) remains
immutable and is the matched model-form comparator.

All streams share one temperature. H2 and half a mole O2 start at100000Pa,
condition to their reactor pressures, then form one mole H2O. Water conditions
back to100000Pa. Initial/final composition and T,p are identical for every
pressure profile at a given T. Formation anchors, molar R and all-reactant mass
stay those of the producer; IF97 absolute properties are never substituted.

For each pure stream, `dmu=v dp` at constant T. Therefore signed reversible work
on n moles is `n integral(v dp)=n delta_mu`. The steady-flow first law is
`q_into=delta_h-w_on`; reversible isothermal heat is `T delta_s`, with
`delta_s=-n integral((dv/dT)_p dp)` from the Maxwell relation.
Unlike the old ideal-gas stage, PR enthalpy can vary with pressure, so assuming
`q_into=-w_on` would omit an actual model term. These equations are thermodynamic
derivations under the declared steady-flow, negligible kinetic/potential-energy
boundary; they are not measured equipment maps.

Authored directional work efficiencies impose `w_actual=w_rev/etaC` for
compression and `w_actual=etaE*w_rev` for expansion, retaining negative recovered
work. Lost work is `L=w_actual-w_rev>=0`; actual heat follows the first law and
`Sgen=L/T`. Efficiencies1 and0.8 are sensitivity choices, not measurements,
isentropic efficiencies or adiabatic device models.

The reference reactor gives gross work `-deltaG` and rejected heat `-T deltaS`.
The complete boundary gives `Wnet=Wgross-sum(w_actual)` and
`Qout=Qreactor-sum(q_into)`. Telescoping chemical potentials gives
`Wnet=Wreference(PR,T,100000Pa)-sum(L)` for every pressure profile.
Consequently, gross pressure benefit cannot establish a reversible net benefit.
First law: `Wnet+Qout=-deltaH_reference`. Second law:
`deltaS_reference+Qout/T=sum(Sgen)`. Signed heat is retained.

The independent audit integrates actual molar volume over log pressure, and
its implicit temperature derivative for caloric changes. It reconstructs the
NIST reference using the already frozen AE-03 rational Shomate helper, with
independent PR zero-pressure departures. It shares the selected EOS and source
parameters but uses no producer Python code or primary endpoint-subtraction
implementation. Gaussian32/64 refinement checks arithmetic only.

This reference cycle excludes feed heating/cooling between different T, air
separation, mixtures, kinetics, dissociation, cryogenics, containment, equipment
mass, fuel-cell delivery, shaft conversion and flight performance. PR model
spread is no calibrated uncertainty or empirical validation. The old exposed
cases are reused; exact replay is no new independent confirmation.

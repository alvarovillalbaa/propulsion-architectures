# Same-temperature pressure conditioning boundary

This successor extends the standard-state chemical reference into a bounded
ideal-gas calculation. Each comparison begins with separated pure H2 and O2
reservoirs at the same temperature `T` and reference pressure `p0=100000 Pa`,
forms one mole of gaseous water, and returns that product to `T,p0`.
All pressure-conditioning work and heat are inside the accounting boundary.
There is no upstream feed-heating, actual-air separation, installed equipment
or environmental exergy model. Different temperatures are separate reference
cases, not a claim that supplying hot reactants or a hot bath is free.

The one-mole reaction is `H2 + 0.5 O2 → H2O(g)`, with two moles of transferred
electrons. Signed stoichiometric coefficients are negative for reactants.
For ideal-gas activities `a_i=p_i/p0`, each species has

`mu_i(T,p_i) = h_i(T) - T*s_i°(T) + R*T*ln(a_i)`.

The reaction quantities therefore obey

- `dH = sum(nu_i*h_i(T))`, independent of pressure in this model.
- `dS = sum(nu_i*s_i°(T)) - R*ln(Q)`, where
  `ln(Q)=ln(a_H2O)-ln(a_H2)-0.5*ln(a_O2)`.
- `dG = dH-T*dS = dG°+R*T*ln(Q)`.
- Reversible electrical work `Wgross=-dG` and voltage `Erev=Wgross/(2F)`.
- Reversible reactor heat rejected `Qcell,out=-dH-Wgross=-T*dS`.

Heat rejected is signed: negative means heat enters the modeled reactor.
Pressure changes must correct entropy as well as Gibbs energy. Correcting
Gibbs energy while retaining standard entropy would break the heat/entropy
identity. A reversible reference voltage supplies no kinetics, actual current,
power, stack efficiency or demonstrated device performance.

Species enthalpy uses the published Shomate increment plus that same fit's
298.15 K formation-enthalpy coefficient. The resulting `h_i(T)` shares a fixed
reference datum; it is not the species' formation enthalpy relative to elements
already at `T`. In particular, H2 and O2 carry sensible enthalpy away from the
reference temperature and cannot both be set to zero in this ledger.
The supported common fit interval is 500–1000 K. O2 changes fit at 700 K;
the selected branch and any coefficient-fit jumps must remain visible.
No liquid-water or below-domain gas-water extrapolation is permitted.

For a pure ideal stream with amount `n`, reversible isothermal work input for
`p_in → p_out` is `w*=n*R*T*ln(p_out/p_in)`. Reactants move from `p0` to their
reactor pressures; product water moves from its reactor pressure back to `p0`.
Compression has positive work input and expansion negative input. Summing
these legs gives

`Wcond,rev = R*T*(ln(a_H2)+0.5*ln(a_O2)-ln(a_H2O)) = -R*T*ln(Q)`.

Consequently, in exact real arithmetic,

`Wnet,rev = Wgross-Wcond,rev = -dG°`.

This is a boundary identity, not a newly discovered empirical pressure gain.
Changing pressure alone cannot improve the reversible net work between these
same-temperature, same-pressure endpoint streams. Omitting a conditioning leg
changes the boundary and cannot support the matched comparison.

The sensitivity case uses explicitly authored isothermal work efficiencies.
For each leg, compression input is `w_actual=w*/eta_c` when `w*>0`;
expansion input is `w_actual=eta_e*w*` when `w*<0`. Identity legs remain zero.
Dividing a negative expansion input by an efficiency below one would fabricate
extra recovered work. These parameters are neither measured equipment maps
nor isentropic efficiencies.

For `0<eta_c,eta_e<=1`, define lost work
`L=sum(w_actual-w*)>=0`. Then

- `Wnet = -dG°-L`.
- Conditioning heat rejected is `Qcond,out=Wcond,actual`, because ideal-gas
  stream enthalpy does not change during each isothermal leg.
- `Qtotal,out+Wnet=-dH` and `Qtotal,out=-T*dS°+L`.
- Total entropy generation for the shared-temperature bath is `Sgen=L/T>=0`.

The prescribed reaction/species set, ideal-gas law and central property fits
are assumptions of this reference. No equilibrium dissociation, fugacity,
phase-change, transient rating, compressor mass, cooling hardware, tank,
installation or aircraft feasibility is established. Long Decimal output
represents arithmetic precision, not physical uncertainty or source accuracy.

Primary property definitions and domains come from NIST's
[H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Type=JANAFG&Table=on),
[O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Type=JANAFG&Table=on)
and [gas-water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Type=JANAFG&Table=on)
Shomate pages, inspected on 2026-11-17. NIST's
[2022 CODATA listing](https://physics.nist.gov/cuu/Constants/Table/allascii.txt)
identifies the exact SI defining constants used to derive `R=N_A*k_B` and
`F=N_A*e`, and the 100000 Pa standard-state pressure. The
[IUPAC Nernst definition](https://goldbook.iupac.org/terms/view/09068) supports
the activity/potential convention; its indexed primary text was inspected,
while direct page retrieval returned 403. No permission boundary was bypassed.

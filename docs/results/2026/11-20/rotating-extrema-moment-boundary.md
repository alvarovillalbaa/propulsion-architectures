# External load moment and influence units

The rotating-extrema study retains the exact mathematical load classes of
load-shape-bounds-v1. Their aerodynamic constraints are

```text
F_aero = integral q_aero(s) ds
M_aero = integral s*q_aero(s) ds, with s measured from the root.
```

Thus M is the prescribed external first moment about the root. The fixed body
load contributes its own unchanged external force and moment. At zero speed
the external total moment equals the elastic root bending reaction. In the
centrifugally stiffened operator their balance includes the restoring term:

```text
M_elastic_root = M_external_total - integral N(s)*y'(s) ds.
```

The source term called `aerodynamic_root_moment_N_m` identifies the external
load moment. Matching it across candidate load shapes preserves that first
moment. Elastic root reaction can change with shape and speed; a future study
constrained by an independently measured root reaction would need a different
admission/identification problem. All frozen formulas, load classes and results
retain this external-moment definition.

The operator tape stores the unit tip-force adjoint. Its node quantity is
u=w', with units 1/N; w has units m/N. These are influence quantities per unit
force. The loaded-class endpoint results have units m. Layer coordinates are m,
EI is N*m² and N is the axial tension in N. Loaded blade slope or deflection
profiles would require their own forcing calculation; the retained unit-adjoint
nodes serve the continuous tip-displacement integrals in this study.

The rotating-extrema findings and artifacts remain conditional static-model
evidence, without a measured force, reaction, aerodynamic cap or rotor admission.

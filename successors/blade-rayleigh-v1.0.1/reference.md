# Same Rayleigh model; finer crossing discretizations

The [frozen v1 derivation](../blade-rayleigh-v1/reference.md) owns the model,
primary-source reading limits, rotary mass/spin terms, damping semantics,
energy decomposition and exact reported-field bounds. No physical equation,
load, material input, damping parameter or field-bound rule changes here.

The original first audit has four failures at16 elements: root-RPM gaps exceed
the prespecified1e-7 comparison tolerance. This successor keeps that tolerance
and moves only crossing meshes to32/64/128. The independent polynomial orders
stay12/18/24. Response meshes stay16/32/64 because their original response gates
passed. All paired conditions are exposed inputs, not fresh empirical validation.
Read [deviation](deviation.json) for raw first-result identities and scope.

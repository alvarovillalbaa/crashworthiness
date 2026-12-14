# ME-09 · Staged crush at equal thickness budget

**Can a staged absorber reduce maximum transmitted force at equal mass?**

Nominal and minimax screens both chose a **1.05 / 0.95** thickness split. Their worst modeled peak fell from **126.67 to 118.69 kN** versus the uniform split. Stroke ran out in **16 of 54** held-out cases, compared with **15 of 54** for the uniform reference. The largest unabsorbed work rose from 4.51 to 4.56 kJ.

## What was measured

Two independently prescribed sequential zones each have 100 mm stroke. A shared error transfers thickness between them at fixed sum. Equal mass assumes identical zone lengths, perimeter and density. Resistance grows with the 1.5 power of thickness and the square of the angle cosine. It rises linearly by 20% within each zone. These are authored response laws. The order of collapse is imposed.

Eleven splits compete on a central event or 16 training combinations. Ranking minimizes the count of exhausted strokes, then peak force, then residual work. New material factors, angles, thickness transfers and impact energies define 54 cases per arm. The case tuple gives strength factor, angle in degrees, thickness transfer and energy in kJ. Inverting the force integral gives displacement. Midpoint quadrature independently recovers absorbed work to within 10⁻⁹ kJ.

Peak force covers the modeled stroke only. When the stroke runs out, the model has no post-collapse response. The result cannot predict vehicle intrusion, occupant injury or compliance. A next study should compare a measured force–displacement trace and model post-stroke behavior before ranking designs.

## Scope and reproducibility

The [NHTSA crash simulation resources](https://www.nhtsa.gov/crash-simulation-vehicle-models) show the broader validation context. No full vehicle or restraint model was used.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.

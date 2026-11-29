# Rank over small finite fields

For a large rank, kernel or echelon-form calculation, record the field,
matrix dimensions, density, backend, operation and available memory. A
measurement from a different field or representation can give a misleading
estimate. See the [computation guide](computation.md).

## Budget for elimination

SageMath 10.9 uses packed dense storage for GF(2) and GF(16). M4RI uses one
bit per entry over GF(2), and M4RIE uses four over GF(16). Other fields can
use different representations. Sparse elimination can introduce nonzero entries
in positions that were initially zero.

Allow room for copies and temporary storage. On dense square GF(16) matrices
in the upstream measurements, in-place `echelonize()` peaked at 2.3 to 2.4
times the stored matrix size. The peaks for `rank()` and `echelon_form()`
were 3.3 to 3.5 times the stored size. Measure the chosen operation in the
configured compute environment before committing to the full size.

## Decide what a sample can establish

The rank of a subset of rows is a lower bound on the rank of the full
matrix. If that bound reaches the number of columns or another proved upper
bound, it establishes the exact rank. A smaller value can establish a
threshold claim if it meets the threshold. It leaves the full rank open
otherwise. Keep the row indices and the field representation so another
reader can check the bound.

## Reuse a lower degree when the algebra permits it

For a homogeneous system generated in degree δ, at each degree d ≥ δ the
rows of the degree-(d + 1) Macaulay matrix are spanned by the products of the
variables with a basis of the degree-d row space. This permits reuse of a
saved basis. Check the hypotheses before applying the same construction to
inhomogeneous equations. [Bardet, Faugère and Salvy, Proposition 8](https://doi.org/10.1016/j.jsc.2014.09.025)

## Check the estimate on an additional size

Use representative dimensions and density. Record elapsed time and peak memory
at two or three sizes, then check the estimate at one further size. The Atlas
run measured 1.1 seconds for a dense GF(16) rank at 8,000 × 8,000 and 6.3
seconds at 16,000 × 16,000 on the same machine. Keep those timings attached
to that backend and machine. [Atlas measurements and source details](https://github.com/regenscheid/crypto-analysis-skills-general/blob/8a9261b8df97e4fe4e8f6799e1017228936d259d/skills/crypto-investigate/reference/rank-over-small-fields.md)

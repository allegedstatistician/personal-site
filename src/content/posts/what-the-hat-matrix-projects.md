---
title: What the hat matrix projects
date: 2026-09-14
dek: Least squares as geometry, one picture at a time.
ink:
  image: ../../assets/ink/mountain.webp
---

<!-- Placeholder post that shows maths, code and footnotes. Replace it with your own, or delete the file. -->

Ordinary least squares is usually taught as calculus: write down the squared error, differentiate, set it to zero. The geometry is quicker. The fitted values are the point in the column space of $X$ closest to $y$, and the matrix that takes $y$ there has a name.

$$
\hat{y} = Hy, \qquad H = X(X^\top X)^{-1}X^\top
$$

$H$ puts the hat on $y$. It is symmetric and idempotent, $H^2 = H$, which is what makes it a projection: applying it twice changes nothing, because a point already in the column space is its own closest point.

## In code

You never form $H$ in practice. A QR decomposition gives the same projection without inverting anything, and `np.linalg.qr` is one line:[^lapack]

```python
import numpy as np

def hat_diag(X):
    """Leverage of each row: the diagonal of H, without forming H."""
    Q, _ = np.linalg.qr(X)            # X = QR, so H = QQᵀ
    return np.einsum("ij,ij->i", Q, Q)
```

The diagonal entries $h_{ii}$ are the leverages. They sum to the number of columns,[^trace] so an average row has leverage $p/n$, and a row far above that is pulling the fit toward itself.

## What it leaves

Whatever the projection does not reach is the residual. It sits at a right angle to every column, which is the whole content of the normal equations:

$$
e = (I - H)\,y, \qquad X^\top e = 0
$$

Seen this way, fitting a regression is dropping a perpendicular, and every diagnostic is a question about the shadow and what was left out of it.

[^lapack]: NumPy hands this to LAPACK, which uses Householder reflections; that is the numerically stable route.

[^trace]: The trace of a projection equals its rank, and a design matrix with independent columns has rank equal to its column count.

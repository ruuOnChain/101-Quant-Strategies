"""Hierarchical risk parity

Edge: Inverting a covariance matrix amplifies its errors. Clustering assets first and splitting risk
    down the tree uses the correlation structure without inverting anything.
Rules: Cluster on correlation distance, order the assets by the tree, then split capital recursively
    by inverse cluster variance. Monthly.
Breaks: Small data changes can flip the tree and cause turnover.
Source: classic | López de Prado (2016), Building Diversified Portfolios that Outperform Out of
    Sample
"""
import numpy as np
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform

from quant101.sdk import Market, cov_at, expanding_months, strategy


@strategy("allocation", "multi_asset", effect="premium", grid={"n": [126, 378], "method": ["average", "ward"]})
def signal(m: Market, n: int = 252, method: str = "single"):
    def solve(t, cols):
        C = cov_at(m, t, n, cols)
        if len(cols) < 3:
            return 1 / np.diag(C) / (1 / np.diag(C)).sum()
        sd = np.sqrt(np.diag(C))
        rho = np.clip(C / np.outer(sd, sd), -1, 1)
        dist = np.sqrt((1 - rho) / 2)
        np.fill_diagonal(dist, 0.0)
        order = leaves_list(linkage(squareform(dist, checks=False), method))

        def var(ix):
            iv = 1 / np.diag(C)[ix]
            iv /= iv.sum()
            return iv @ C[np.ix_(ix, ix)] @ iv

        w, todo = np.ones(len(cols)), [order]
        while todo:
            ix = todo.pop()
            if len(ix) < 2:
                continue
            a, b = ix[: len(ix) // 2], ix[len(ix) // 2:]
            k = 1 - var(a) / (var(a) + var(b))
            w[a] *= k
            w[b] *= 1 - k
            todo += [a, b]
        return w

    return expanding_months(m, solve, n)

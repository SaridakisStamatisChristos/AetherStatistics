from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from .canonical import canonical
from .errors import AetherStatsError, require
from .experiments.runner import MonteCarloOptions, monte_carlo
from .methods import conjugate, descriptive, distributions, regression, resampling, tests
from .methods.common import Empty


@dataclass(frozen=True)
class Method:
    id: str
    title: str
    parameters: Any
    run: Any
    roles: tuple[str, ...] = ()
    assumptions: tuple[str, ...] = ("Independent experimental units; independence is not established by a diagnostic.",)
    reference: str = "https://docs.scipy.org/doc/scipy/reference/stats.html"
    version: str = "1.0"

    def to_dict(self):
        return {"id": self.id, "title": self.title, "version": self.version,
                "roles": list(self.roles), "parameters": self.parameters.model_json_schema(),
                "assumptions": list(self.assumptions), "references": [self.reference],
                "output_schema": "aether.analysis.result.v1", "limits": {"rows": 1000000, "memory_mib": 512},
                "missing_policies": ["error", "drop_complete_cases"], "provider": "NumPy/SciPy/statsmodels"}


class Registry:
    def __init__(self):
        self.methods = {}

    def register(self, method):
        require(method.id not in self.methods, "Duplicate method registration", "DUPLICATE_METHOD")
        self.methods[method.id] = method

    def get(self, method_id, version="1.0"):
        require(method_id in self.methods, "Unknown method", "UNKNOWN_METHOD")
        method = self.methods[method_id]
        require(version == method.version, "Unsupported method version", "UNSUPPORTED_VERSION")
        return method

    def validate(self, spec):
        canonical(spec.to_dict())
        method = self.get(spec.method, spec.method_version)
        try:
            params = method.parameters.model_validate(spec.parameters)
        except ValidationError as e:
            err = e.errors(include_url=False, include_context=False)[0]
            raise AetherStatsError("INVALID_PARAMETER", err["msg"], field=".".join(map(str, err["loc"]))) from e
        validate_combinations(method.id,params)
        return method, params


def validate_combinations(method_id,p):
    """Cheap cross-field domain checks before a worker or scientific allocation."""
    if method_id.startswith('distribution.') and method_id!='distribution.fit':
        family=method_id.split('.',1)[1]
        distributions.provider(family,p)
        require(p.interval is None or p.interval[0]<=p.interval[1],'Interval bounds reversed',field='interval')
    if method_id in {'inference.binomial','bayes.beta_binomial'}:
        require(p.k<=p.n,'Success count exceeds trials',field='k')
    if method_id=='bayes.gamma_poisson':
        require(len(p.counts)==len(p.exposures),'Count/exposure lengths differ',field='exposures')
    if method_id=='inference.multiplicity':
        require(len(p.p_values)==len(p.hypothesis_ids)==len(set(p.hypothesis_ids)),
                'Declare one unique hypothesis ID per p-value',field='hypothesis_ids')
    if method_id in {'inference.fisher','inference.chi_square'}:
        width=len(p.counts[0])
        require(2<=width<=128 and all(len(row)==width for row in p.counts),'Contingency shape',field='counts')
        require(all(sum(row)>0 for row in p.counts) and all(sum(row[j] for row in p.counts)>0 for j in range(width)),
                'Zero contingency marginal',field='counts')
        require(sum(sum(row) for row in p.counts)<=1_000_000_000,'Count budget','RESOURCE_LIMIT')
        require(method_id!='inference.fisher' or (len(p.counts)==width==2),'Fisher requires 2 x 2')
        require(method_id!='inference.chi_square' or p.alternative=='two-sided','Chi-square is not directional')
    if method_id=='experiment.monte_carlo':
        require(p.observations*p.repetitions<=100_000_000,'Experiment work budget','RESOURCE_LIMIT')
        require(p.estimator!='variance' or p.observations>=2,'Variance requires n>=2')
        require(p.estimator!='u_squared' or p.generator=='uniform','U squared requires Uniform(0,1)')
    if method_id=='distribution.fit' and p.bins is not None:
        require(all(a<b for a,b in zip(p.bins,p.bins[1:])),'Bins must increase',field='bins')


def build_registry():
    r = Registry()
    def add(id, title, params, fn, roles=(), assumptions=None, reference=None):
        kwargs: dict[str, Any] = {}
        if assumptions is not None:
            kwargs["assumptions"] = tuple(assumptions)
        if reference:
            kwargs["reference"] = reference
        r.register(Method(id, title, params, fn, tuple(roles), **kwargs))
    add("descriptive.summary", "Descriptive summary", descriptive.SummaryOptions, descriptive.summary, ("x",))
    add("descriptive.frequencies", "Categorical frequencies", Empty, descriptive.frequencies, ("x",))
    add("descriptive.covariance", "Complete-row covariance and correlation", Empty, descriptive.covariance, ("columns",))
    add("descriptive.grouped", "Grouped descriptive summaries", descriptive.GroupSummaryOptions, descriptive.grouped, ("response", "group"))
    for family in distributions.DEFINITIONS:
        add("distribution."+family, family.replace("_", " ").title(), distributions.MODELS[family],
            distributions.adapter(family), assumptions=["Declared parametric probability model."])
    add("distribution.fit", "Normal / exponential maximum likelihood", distributions.FitOptions, distributions.fit, ("x",))
    add("inference.one_sample_t", "One-sample Student t", tests.MeanOptions, tests.one_sample, ("x",))
    add("inference.paired_t", "Paired Student t", tests.PairOptions, tests.paired, ("x", "y", "key"))
    for pooled, name in [(False, "welch_t"), (True, "pooled_t")]:
        add("inference."+name, "Pooled t (equal variance)" if pooled else "Welch mean difference",
            tests.GroupOptions, tests.independent(pooled), ("response", "group"),
            ["Independent groups and units; approximate normality of means.",
             "Equal population variances explicitly assumed." if pooled else "Unequal variances allowed."])
    add("inference.binomial", "Exact binomial test", tests.BinomialOptions, tests.binomial)
    add("inference.chi_square", "Pearson chi-square independence", tests.ContingencyOptions, tests.contingency())
    add("inference.fisher", "Fisher exact 2 x 2", tests.ContingencyOptions, tests.contingency(True))
    add("inference.anova", "One-way independent ANOVA", tests.AnovaOptions, tests.anova, ("response", "group"),
        ["Independent units, homoscedastic normal errors; no automatic post hoc inference."])
    add("inference.pearson", "Pearson correlation inference", tests.CorrelationOptions, tests.correlation(), ("x", "y"))
    add("inference.spearman", "Spearman rank inference", tests.CorrelationOptions, tests.correlation(True), ("x", "y"))
    add("inference.multiplicity", "Holm / Benjamini-Hochberg", tests.MultiplicityOptions, tests.multiplicity)
    add("regression.ols", "Ordinary least squares", regression.OLSOptions, regression.ols, ("response", "predictors"),
        ["Independent homoscedastic normal errors for classical intervals.", "Full-rank design; no held-out prediction claim."],
        "https://www.statsmodels.org/stable/regression.html")
    add("bayes.beta_binomial", "Beta–Binomial update", conjugate.BetaBinomial, conjugate.beta_binomial)
    add("bayes.gamma_poisson", "Gamma–Poisson update", conjugate.GammaPoisson, conjugate.gamma_poisson)
    add("bayes.normal_mean", "Normal mean, known observation variance", conjugate.NormalMean, conjugate.normal_mean, ("x",))
    add("resampling.bootstrap", "Percentile / basic bootstrap", resampling.BootstrapOptions, resampling.bootstrap, ("x",))
    add("resampling.permutation", "Independent-label permutation", resampling.PermutationOptions, resampling.permutation, ("response", "group"))
    add("experiment.monte_carlo", "Fixed-plan Monte Carlo", MonteCarloOptions, monte_carlo)
    return r

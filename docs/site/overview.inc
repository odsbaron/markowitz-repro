<section id="abstract">
<h2><span>01</span>Abstract</h2>
<p>Can a proportional cut in every stock position replace reoptimization under a 10% volatility limit? We replicated eight rules from <a href="https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf">Boyd et al. (2024)</a> and compared the two approaches on 74 stocks. In both comparisons, reoptimization reduced maximum drawdown and the mean absolute gap from the target for all ten noise seeds. It also led to more frequent overshoots.</p>
<p class="note">All simulations share one market history from September 2006 to September 2023. Synthetic forecasts use future returns and full-sample variance. The universe has survivorship bias and the simulation excludes market impact.</p>
</section>
<section id="drawdown">
<h2><span>02</span>Scaling and drawdown</h2>
<p>Scaling keeps the relative positions fixed. Reoptimization lets them change. With the same 10% limit on annualized stressed volatility, realized volatility rose from 5.95% to 8.77%, yet maximum drawdown fell from <b class="plum">49.70%</b> to <b class="blue">26.68%</b> in the first simulation.</p>
<figure>
<div class="figure-head"><a href="docs/site/figures/monthly.svg" download>SVG ↓</a><strong>Figure 1</strong>Worst daily drawdown in each month</div>
<div id="plot" tabindex="0" role="slider" aria-label="Monthly drawdown. Use the arrow keys to change the month." aria-valuemin="1" aria-valuemax="205" aria-valuenow="1">
<img src="docs/site/figures/monthly.svg" width="900" height="321" alt="Scaling reaches its deepest loss in May 2012, and covariance protection in January 2008.">
<div class="cursor" hidden><output></output></div>
</div>
<figcaption>Losses from the running peak increase downward. Hover, tap or use the arrow keys to inspect <a href="evidence/drawdown.csv">all 205 months</a>. <a href="docs/site/figures/monthly.svg">Open vector figure</a></figcaption>
</figure>
<div class="scroll" tabindex="0">
<table id="scaling"><caption>Table 1. Two paired comparisons under the same stressed risk limit (seed 1)</caption>
<thead><tr><th>Portfolio</th><th>Volatility</th><th>Max drawdown</th><th>Gap (pp)</th><th>Above target</th></tr></thead>
<tbody>
@SCALING@
</tbody></table></div>
<p class="note">Volatility is annualized. The gap averages absolute deviations from 10% over 4,184 overlapping windows of 252 returns. Above target counts the share of windows exceeding 10%. <a href="article.html#tab:scaling">Report, Table 5</a> · <a href="evidence/scaling.csv">Simulation data</a></p>
<p>Neither portfolio in the first pair penalizes mean uncertainty. The scaled basic portfolio had no overshoots in any of the ten simulations. Both portfolios in the second pair penalize mean uncertainty. Scaling that portfolio still left 11 windows above target for seed 1.</p>
</section>
<section id="replication">
<h2><span>03</span>Replication</h2>
<p><strong>39 of 48</strong> estimates matched the original Table 1. We compared eight rules on six metrics, rounding the Sharpe ratio to two decimal places and other metrics to one. The nine discrepancies below use the unrounded local estimate minus the published value.</p>
<div class="scroll" tabindex="0">
<table id="gaps"><caption>Table 2. All differences at published precision</caption>
<thead><tr><th>Portfolio</th><th>Metric</th><th>Published</th><th>Replication</th><th>Difference</th></tr></thead>
<tbody>
@GAPS@
</tbody></table></div>
<p class="note">Differences in returns and drawdowns are in percentage points. Turnover and leverage are multiples. Annual replay uses the authors’ saved parameters. <a href="article.html#mismatches">Appendix C</a> · <a href="evidence/replication.csv">All 48 estimates</a></p>
<p>The turnover-limited portfolio missed the published maximum drawdown by 0.55 percentage points. Tighter solver tolerances left it at 24.45%. Switching to an uncentered second moment moved it to 23.41%, further from the published 25.0%. Neither check explained the gap.</p>
</section>
<section id="cost">
<h2><span>04</span>The cost of overshooting</h2>
<p>Does it pay to protect against mean uncertainty as well as covariance uncertainty? Let <i>U</i> and <i>O</i> denote average undershooting and overshooting across all windows, including zeros. The loss is <i>U + λO</i>. Changing λ rescores the same portfolios without changing their weights.</p>
<figure>
<div class="figure-head"><a id="save-loss" download="loss.svg" hidden>SVG ↓</a><strong>Figure 2</strong>Loss as the cost of overshooting rises</div>
<div class="parameters" hidden>
<label>Window <select id="window" aria-label="Number of returns"><option value="126">126</option><option value="252" selected>252</option><option value="504">504</option></select></label>
<label>Seed <select id="seed" aria-label="Forecast noise seed"></select></label>
<label class="range">Penalty λ <input type="range" id="lambda" min="0" max="6" step="0.01" value="2"><output for="lambda">2.00</output></label>
<button type="button" id="reset">Reset</button></div>
<div id="loss-figure"><img src="docs/site/figures/asymmetric.svg" alt="The two loss functions intersect at a relative penalty of 1.834 for the baseline simulation."></div>
<figcaption id="outcome" aria-live="polite">For seed 1 and 252 returns, the two loss curves cross at λ ≈ 1.834. Covariance protection alone gives the smaller loss at twice the penalty.</figcaption>
</figure>
<p>At equal cost, joint protection gave a smaller loss for all ten seeds using 252 returns. Doubling the penalty cut this to six. For seed 1, changing how we estimate risk and handle repeated quotes shifted the crossing from 1.834 to 1.971. <a href="article.html#tab:crossings">Appendix D</a> · <a href="evidence/contrasts.csv">Paired results</a></p>
</section>
<section id="materials">
<h2><span>05</span>Research materials</h2>
<dl class="files">
<dt>Study</dt><dd><a href="article.html">Full article</a><a href="report/Report.pdf">Report (26 pages)</a><a href="article.html#references">References</a><a href="article.html#appendix">Methods and disclosure</a></dd>
<dt>Talk</dt><dd><a href="index.html">Web presentation</a><a href="presentation/Portfolio_Risk.pdf">Slides (PDF)</a><a href="presentation/Portfolio_Risk.pptx" download>Editable PowerPoint</a><a href="presentation/Rehearsal.html">Rehearsal and Q&amp;A</a></dd>
<dt>Replication</dt><dd><a href="https://github.com/odsbaron/markowitz-repro/blob/main/docs/reproduce.md">Run the experiments</a><a href="https://github.com/odsbaron/markowitz-repro/tree/main/evidence">12 data tables</a><a href="reference/sources.json">Input checksums</a><a href="https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf">Original paper</a></dd>
<dt>Chinese</dt><dd><a href="zh.html">Interactive guide</a><a href="report/Guide-zh.pdf">Four-page guide</a><a href="report/Markowitz-Collection.pdf">Bilingual collection</a></dd>
</dl>
<p class="note">To read offline, <a href="https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip">download and unzip the repository</a> and open <code>overview.html</code>. External references require an internet connection.</p>
</section>

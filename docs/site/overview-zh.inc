<section id="abstract">
<h2><span>01</span>摘要</h2>
<p>把组合的事前风险上限设为年化 10%，等比例缩仓能替代重新优化吗？我们复现了 <a href="https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf">Boyd 等人（2024）</a>的八种配置规则，再用 74 只股票比较两种做法。在两组配对的十个噪声种子下，重新优化都降低了最大回撤，并缩小了滚动波动率与目标的平均绝对偏差，同时也增加了超标频率。</p>
<p class="note">十个种子共用 2006 年 9 月至 2023 年 9 月的行情，只改变预测噪声。人工预测使用未来五期收益和全样本方差，股票池存在幸存者偏差，模拟未计市场冲击。结果仅用于比较配置规则。</p>
</section>
<section id="drawdown">
<h2><span>02</span>缩仓与回撤</h2>
<p>等比例缩仓保留原持仓比例。重新优化允许模型改变不同股票的相对权重。以种子 1 为例，两种做法遵守相同的压力风险上限，重新优化后年化波动率从 5.95% 升至 8.77%，最大回撤却从 <b class="plum">49.70%</b> 降至 <b class="blue">26.68%</b>。</p>
<figure>
<div class="figure-head"><strong>图 1</strong>等比例缩仓与重新优化的月内最深回撤<a href="docs/site/figures/monthly-zh.svg" download>SVG ↓</a></div>
<div id="plot" tabindex="0" role="slider" aria-label="按月查看回撤，左右方向键切换" aria-valuemin="1" aria-valuemax="205" aria-valuenow="1">
<img src="docs/site/figures/monthly-zh.svg" width="900" height="321" alt="紫色实线为等比例缩仓，最深回撤出现在 2012 年 5 月。蓝色虚线为协方差保护，最深回撤出现在 2008 年 1 月。">
<div class="cursor" hidden><output></output></div>
</div>
<figcaption>曲线向下表示损失加深。每月取净值相对历史高点的最大跌幅，保留全部 <a href="evidence/drawdown.csv">205 个月</a>。移动指针、轻触或用方向键查看单月数据。<a href="docs/site/figures/monthly-zh.svg">查看矢量原图</a></figcaption>
</figure>
<div class="scroll" tabindex="0">
<table id="scaling"><caption>表 1　相同压力风险上限下的两组配对（种子 1）</caption>
<thead><tr><th>策略</th><th>年化波动率</th><th>最大回撤</th><th>平均偏差¹</th><th>超标窗口占比</th></tr></thead>
<tbody>
@SCALING@
</tbody></table></div>
<p class="note">¹ 每个窗口含 252 期收益，偏差为实现年化波动率与 10% 之差的绝对值，取 4,184 个重叠窗口的平均，单位为百分点。前两行不惩罚均值误差，后两行保留同一均值惩罚。<a href="article.html#tab:scaling">英文报告表 5</a> · <a href="evidence/scaling.csv">逐路径数据</a></p>
<p>若只关心是否超标，基础组合缩仓在十个种子下均未超标。加入均值惩罚再缩仓时，种子 1 仍有 11 个窗口超标。若同时关心偏离目标的程度，两组中重新优化的平均偏差都更小。</p>
</section>
<section id="replication">
<h2><span>03</span>复现差异</h2>
<p>我们按原论文表 1 的显示精度核对八种策略、每种六项指标。夏普比率保留两位小数，其余保留一位。<strong>48 项中有 39 项一致。</strong> 其余九项如下，按本地未舍入值减去原文印刷值计算差额。</p>
<div class="scroll" tabindex="0">
<table id="gaps"><caption>表 2　与原文显示值不一致的九项结果</caption>
<thead><tr><th>策略</th><th>指标</th><th>原文</th><th>本地复现</th><th>差额</th></tr></thead>
<tbody>
@GAPS@
</tbody></table></div>
<p class="note">收益率和回撤的差额用百分点表示，换手与杠杆用倍数，夏普比率无量纲。年度参数回放使用作者存档参数。<a href="article.html#mismatches">附录 C</a> · <a href="evidence/replication.csv">完整 48 项对照</a></p>
<p>换手受限组合的最大回撤相差约 0.55 个百分点。收紧求解器容差后，回撤仍为 24.45%。将风险估计改为未中心化二阶矩后，回撤变为 23.41%，与原文的差距进一步扩大。两项检验都未能解释这处差异。</p>
</section>
<section id="cost">
<h2><span>04</span>超标成本</h2>
<p>如果高于目标比低于目标更难接受，哪种保护更合适？这里比较单独保护协方差与同时保护均值和协方差。把全部窗口的平均不足记作 <i>U</i>，平均超额记作 <i>O</i>，损失为 <i>U + λO</i>。调节 λ 只改变评分，持仓保持不变。</p>
<figure>
<div class="figure-head"><strong>图 2</strong>超标成本与两种策略的损失<a id="save-loss" download="loss.svg" hidden>SVG ↓</a></div>
<div class="parameters" hidden>
<label>窗口 <select id="window"><option value="126">126 期</option><option value="252" selected>252 期</option><option value="504">504 期</option></select></label>
<label>种子 <select id="seed" aria-label="预测噪声种子"></select></label>
<label class="range">超标成本 λ <input type="range" id="lambda" min="0" max="6" step="0.01" value="2"><output for="lambda">2.00</output></label>
<button type="button" id="reset">重置</button></div>
<div id="loss-figure"><img src="docs/site/figures/asymmetric.svg" alt="基准下两条损失线在相对超标成本 1.834 附近相交"></div>
<figcaption id="outcome" aria-live="polite">在 252 期窗口、种子 1 下，损失交点在 λ ≈ 1.834。超标成本加倍时，协方差保护的损失更小。</figcaption>
</figure>
<p>固定 252 期窗口，等权计价时联合保护在十个种子中均胜出。将超标成本加倍后只在六个种子中胜出。若再改变风险估计与重复行情日的交易规则，种子 1 的交点可由 1.834 移至 1.971。<a href="article.html#tab:crossings">附录 D</a> · <a href="evidence/contrasts.csv">配对差值</a></p>
</section>
<section id="materials">
<h2><span>05</span>研究材料</h2>
<dl class="files">
<dt>阅读</dt><dd><a href="article.html">英文全文</a><a href="report/Guide-zh.pdf">中文导读</a><a href="report/Report.pdf">26 页报告</a><a href="report/Markowitz-Collection.pdf">50 页合订本</a></dd>
<dt>汇报</dt><dd><a href="presentation/Portfolio_Risk.pdf">20 页投影版</a><a href="presentation/Portfolio_Risk.pptx" download>可编辑 PPTX</a><a href="presentation/Rehearsal-zh.html">排练与 26 道答辩题</a></dd>
<dt>复核</dt><dd><a href="docs/replication-audit.html">估计与执行</a><a href="docs/index.html#evidence">12 张结果表</a><a href="https://github.com/odsbaron/markowitz-repro/blob/main/docs/reproduction.md">复现指南</a><a href="docs/collection.csv">文件校验值</a></dd>
<dt>来源</dt><dd><a href="https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf">Boyd 等人原文</a><a href="article.html#references">参考文献</a><a href="docs/history/reading.html">论文精读</a><a href="article.html#appendix">复现与 AI 辅助说明</a></dd>
</dl>
<p class="note">下载<a href="https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip">仓库 ZIP</a> 后解压，在浏览器中打开根目录的 <code>zh.html</code> 即可离线阅读。原论文和代码仓库外链需要联网。</p>
</section>

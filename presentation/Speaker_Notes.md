# 三人排练与逐页英文讲稿

建议总长 15 分钟。每人 5 分钟，A 为 OuDaisong，B 为 WangYiming，C 为 Guoyuhong。以上分工供排练，讲者可调整。可先按每分钟 100 个英文单词试读，再按图表解说和交接情况调速。

## 1 · A · 30 秒 · Mean and Covariance Uncertainty in Robust Portfolio Optimization

开场先说清研究对象和模拟信号。

A portfolio with a ten percent risk limit realized more than fourteen percent volatility in our simulation. We ask whether protecting expected returns or protecting the covariance matrix does more to close this gap. We replicate Boyd and colleagues and vary the two protections independently.

## 2 · A · 35 秒 · How closely does realized risk track the target?

区分模型预测风险与事后波动率。

The first bar is the annualized forecast limit. The second is realized volatility for the basic portfolio, at fourteen point four seven percent. Joint protection brings it to nine point zero three percent. To separate the two effects, we first need to understand how a risk limit affects portfolio weights.

## 3 · A · 55 秒 · Portfolio choice under a volatility constraint

从式（1）出发，用柯西–施瓦茨不等式，说明正向共线与风险约束取等如何确定式（2）。

In Equation one, w denotes stock weights, c the cash weight, mu expected returns, and tau the daily volatility limit. The matrix B factors the estimated covariance. Cash absorbs the residual budget. Apply Cauchy–Schwarz to the covariance-scaled weights and the inverse-scaled return forecast. Equality fixes the portfolio direction. The risk limit fixes its scale. Equation two shows why a long and a short position with nearly offsetting estimated risks can both become large. Peak gross leverage reached nine point three three times net asset value.

## 4 · A · 55 秒 · Worst-case expected return

逐项取下界，再说明同一个误差向量可以同时达到所有下界。

Equation three minimizes expected return over a box of forecast errors. For a long position the adverse error is negative. For a short position it is positive. This gives a penalty on absolute weights. The implementation sets a common radius equal to the twentieth percentile of absolute forecasts each day. In a fully invested long-only portfolio the weights sum to one, so this penalty is constant. Here short sales and cash make gross exposure a choice variable.

## 5 · A · 65 秒 · Worst-case variance and attainment

从式（4）的逐项上界推到式（5），说明秩一扰动为何能取等号。

Let s denote the vector of forecast volatilities. Delta is the covariance error, and eta is the relative error bound. By the triangle inequality, the contribution of every pair of positions is bounded by the product of their absolute weights and their volatility scales, multiplied by eta. To attain Equation four, give each volatility the sign of its position. Multiply the resulting vector by its transpose and scale by eta. This matrix is positive semidefinite, satisfies every entrywise bound and attains equality. Equation five follows after adding nominal variance and taking the square root.

## 6 · A · 60 秒 · Equivalent second-order cone program

解释式（6）的辅助变量和锥约束，说明两个不确定性参数同时归零时得到式（1），再交给 B。

Equation six combines the two results. Each entry of u bounds the absolute value of a stock weight. The objective subtracts the worst-case expected return loss. The cone stacks the nominal exposure vector and the additional exposure induced by covariance uncertainty. Replacing u by the absolute weights can only reduce this norm and cannot reduce the objective, since volatilities and uncertainty radii are nonnegative. For a positive worst-case optimum the risk budget must bind. If it were slack, scaling up would improve return. The formal argument is in slide nineteen. WangYiming will now explain our test.

## 7 · B · 55 秒 · Data and construction of the return forecast

强调未来五日收益和幸存者偏差。

Equation seven defines the common forecast. The bar over r denotes the next five days’ average simple return. We add Gaussian noise with seed one in the baseline, then multiply the sum by zero point fifteen squared. The noise scale uses the variance of the forward average over the input sample. All rules use identical draws. The covariance estimate uses historical returns instead. Execution includes the quoted half-spread, cash interest and short financing. The signal uses future information and the stock panel retains survivors, so this design measures differences in portfolio construction.

## 8 · B · 60 秒 · Replication at the reported precision

说明一致率是逐格舍入比较。

The original paper reports eight strategies and six metrics per strategy. We compare the local results at the precision used in print. Thirty-nine entries match. For the basic strategy, all six match. For joint protection, the only difference is annual turnover, four hundred fifty-eight point seven here versus four hundred fifty-eight point eight in print. The largest drawdown difference is in the turnover-limited strategy. It persists with tighter solver tolerances. We also rebuilt the cash accounts from positions. That check supports accounting consistency while leaving the published discrepancies visible.

## 9 · B · 55 秒 · A leverage constraint as a benchmark

提醒杠杆上限约束的是成交前权重。

Before adding a more complex model, we should ask whether a simple limit does the job. A leverage cap delivers a smaller drawdown and a higher Sharpe ratio than joint protection in this sample. Its volatility is eleven point eight five percent. If we care about closeness to ten percent, joint protection performs better. The small difference between the planned limit of one point six and measured peak leverage comes from using post-execution net asset value. A spread payment changes the denominator. This comparison helps define what we want from the extension.

## 10 · B · 60 秒 · A two-by-two experiment

只改变两项半径。用 6.97% 与 10% 解释名义和压力风险，详见第 21 页。

We rerun four conditions through one optimizer. We vary the mean penalty and covariance adjustment independently. Every baseline solve returns optimal. Look at what the covariance constraint buys us. Without protection, a portfolio using its full nominal budget would average over twenty-four percent under stress. With covariance protection alone, nominal risk averages six point nine seven percent. The extra allowance for estimation error brings the stressed forecast to ten percent. Both are forecasts. The next slide measures realized volatility.

## 11 · B · 70 秒 · How covariance protection changes volatility

讲清平均下降与条件效应，交给 C。

Read the two lines from left to right. With no protection against mean errors, turning on covariance protection reduces annualized volatility from fourteen point four seven to eight point seven seven percent. When mean protection is present, the reduction is four point nine percentage points. The lines cross. Mean protection lowers volatility on the left and raises it slightly on the right. The difference in these two effects is zero point eight percentage points, calculated before rounding. The interaction is positive in each complete year. Guoyuhong will show why the higher-volatility portfolio can still be a better match for our target.

## 12 · C · 50 秒 · Why does joint protection track risk more closely?

先读比例，再读偏差。U、O 的分母都包含所有窗口。

The two rows answer different questions. With covariance protection alone, volatility exceeds target in fewer windows. With both protections, the portfolio gets closer to ten percent in nearly seventy-eight percent of windows. To see why, split the gap into two parts, counting zeros. Joint protection saves about sixteen hundredths of a point below target and adds nine hundredths above. The net gain is small. Adjacent observations share two hundred and fifty-one returns.

## 13 · C · 60 秒 · How costly is excess risk?

指向交点。先说明横轴是相对成本，再给出等权和双倍超额成本下的选择。

Imagine a mandate that charges one unit for a point below target and lambda units for a point above it. Each portfolio gives a straight line. The intercept measures undershooting. The slope measures overshooting. The joint rule starts lower but rises faster. Equating the lines gives a crossing near one point eight three. At equal costs we choose joint protection. At twice the cost we prefer covariance alone. This is a retrospective comparison of two fixed portfolios. We have not estimated an investor’s preferences.

## 14 · C · 45 秒 · Does the interaction persist across years?

区分 0.735 和 0.80，解释年度平均与全期计算。

Now return to the interaction. We subtract the effect of mean protection without covariance protection from its effect with covariance protection. Each of the sixteen annual contrasts is positive. The average rises slightly between the two eight-year blocks. Pooling the daily returns gives a different number because the standard deviation of pooled returns also reflects differences in annual means.

## 15 · C · 45 秒 · How sensitive is the interaction to the radii?

每个点都匹配三个对照组。参数网格只使用种子 1。

We also move both uncertainty radii. The horizontal axis varies the covariance coefficient. Each line fixes a percentile of absolute forecasts. The wide vertical separation suggests that the mean radius matters more here. All nine comparisons use the same forecast noise, so the differences here come from changing the radii. The interaction is positive in all nine settings and ranges from 0.410 to 1.203 points. Joint protection reduces the absolute gap in all nine settings. A positive interaction alone does not settle which portfolio tracks the risk budget better.

## 16 · C · 55 秒 · Forecast noise and window length

十个种子配对比较。重点说明 252 和 504 日窗口下，双倍超额成本会给出相反选择。

We next hold the radii fixed and change the Gaussian draws. Each seed supplies the same signal to all four portfolios. The interaction is positive for 10 of 10 seeds, ranging from 0.725 to 0.878 percentage points. At double cost with a two hundred and fifty-two day window, joint protection wins in six of ten simulations. The last column isolates seed one. At a cost ratio of two, the shorter windows favor covariance alone. The five hundred and four day window favors joint protection. These checks vary the measurement window and noise, while retaining one history of market returns.

## 17 · C · 45 秒 · When does joint protection improve risk control?

总结后邀请提问。第 18 页是文献，第 19–26 页按需调用。

Covariance protection explains most of the baseline volatility reduction. Adding mean protection improves average tracking by reducing undershooting. It also lowers baseline drawdown, although a simple leverage cap limits that loss even further. Choosing between the two protections requires a view on how much excess risk costs. Future information, survivorship and omitted market impact limit the interpretation to a controlled simulation. Thank you. We welcome questions.

# 附页索引

第 18 页文献，第 19 页 KKT，第 20 页九项复现差异，第 21 页名义风险与压力风险，第 22 页回撤，第 23 页软约束，第 24 页换手惩罚，第 25 页调参路径，第 26 页年度波动率。

# 答辩准备

## 1　为什么基础模型满足约束，波动率还会超过 10%？

The constraint acts on the forecast covariance at each decision. Realized returns can depart from that estimate. The basic portfolio reached 9.33 times gross leverage, making those errors costly.

报告式（1）与表 4。区分当日预测与事后收益序列。

## 2　最坏协方差能达到上界吗？

Yes. Set each component of v equal to the asset volatility times the sign of its position. The outer product ηvvᵀ is positive semidefinite, respects every entrywise bound and attains the upper bound.

报告式（4）至（5）。先证明逐项上界，再给出达到上界的矩阵。

## 3　绝对值和根号为什么还能做凸优化？

Introduce u above both w and its negative. Stack the nominal factor exposures and the extra linear risk exposure in one norm. The bound is a second-order cone and u can always be reduced to the absolute weights.

报告式（6）。关键是非负系数与二阶锥。

## 4　均值保护为何可能完全不起作用？

With equal radii, no cash and a fully invested long-only mandate, gross exposure is fixed at one. The mean penalty is then a constant. Cash and shorts make it relevant here.

报告式（3）。不要漏掉等半径条件。

## 5　单独保护协方差表现最好吗？

It produces the lowest volatility among the four, at 8.77%. Both protections give 9.03%, a smaller average rolling distance to target and a lower maximum drawdown. The preferred rule depends on the loss function.

报告表 3 至表 5。最低波动和追踪目标是不同问题。

## 6　有没有必要直接限制杠杆？

It is a credible alternative. The leverage cap gives a 14.93% drawdown and a Sharpe of 1.86, but volatility reaches 11.85%. We retain it as a separate benchmark.

报告表 2。不能说双重鲁棒在八个策略中回撤最低。

## 7　39/48 能否算完整复现？

It is a count of rounded cells. Nine still differ, including turnover-limited drawdown at 24.45% versus 25.0%. The gap survived tighter tolerances.

报告附录 C。不要把舍入一致率解释成正确率。

## 8　为什么换手惩罚差一倍？

The paper and fixed-parameter script give different coefficients. Keeping the same turnover units, halving the penalty lifts annual turnover from 28.03 to 88.88. A unit conversion is possible, but the historical reason is unverified.

报告表 6。区分推测和实测。

## 9　为何独立调参和回放不同？

Trial three changes the sign of the training improvement. The CVXPY run selects trial 26 and stops at trial 34. The selected test Sharpe ratio is 4.516, compared with 5.985 for the replay.

报告参数选择小节。示例测试分数与全期 Sharpe 要分开。

## 10　这些收益能用来实盘吗？

No. The signal uses future returns, the stock universe has survivorship bias and the cost model omits impact. The exercise compares optimizers conditional on common artificial inputs.

报告方法与局限小节。必须主动披露合成信号。

## 11　为何有 252 和 260.95 两种年化口径？

The four hard-budget runs and the reported performance use observed rows per elapsed year. The soft model sets daily penalties using 252. The rolling diagnostic uses 252 observations for window length and the observed factor for annualization.

报告方法小节。区分窗口长度、目标和绩效折算。

## 12　滚动窗口这么多，能说差异显著吗？

Adjacent windows share 251 returns. We use the frequencies descriptively. Ten noise draws share the same historical returns. Statistical inference would also need to account for dependence.

报告表 4 与表 5。未做独立样本显著性检验。

## 13　为什么 1.834 不是通用阈值？

Subtract the two losses and set the difference to zero. The intercept advantage divided by the extra slope is 1.834 at seed one with 252 returns. The same calculation gives 2.499 with 504 returns.

式（9）和（10），第 13、16 页。

## 14　风险预算一定用满吗？

Positive homogeneity gives f equal to the multiplier times risk at an optimum. If the optimal value is positive, complementary slackness forces the risk limit to bind. Zero exposure can be optimal when every forecast lies inside its mean radius.

报告附录 B，第 19 页。

## 15　交互效应为正意味着什么？

Adding mean protection reduces volatility less, or raises it more, with covariance protection active. This statement concerns a difference of effects and does not determine which rule has lower tracking loss.

式（11），第 14 页。

## 16　为什么是 52 条路径？

Ten paired seeds give forty paths. At seed one we add eight joint settings, two new mean-only settings and two new covariance-only settings. Identical controls are reused.

第 15、16 页。没有把九组参数和十个种子做全交叉。

## 17　为什么十个种子仍不能证明统计显著？

They resample artificial forecast noise while all policies face the same market history. The experiment checks simulation sensitivity. It does not identify uncertainty across independent market histories.

第 16 页，区分噪声与市场路径。

## 18　压力风险 24.13% 与实际波动率 14.47% 有何区别？

The first averages daily worst-case risk forecasts for the basic holdings under a specified uncertainty set. The second is the annualized standard deviation of realized daily portfolio returns.

第 21 页，压力情景不是对实际波动的点预测。

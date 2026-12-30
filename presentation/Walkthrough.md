# Robust Portfolio Optimization

[Watch the lecture](https://odsbaron.github.io/markowitz-repro/video.html) · [Present the slides](https://odsbaron.github.io/markowitz-repro/) · [English subtitles](Walkthrough.srt)

Each timestamp opens the corresponding part of the video. Use the step links to rehearse at your own pace.

## 01 · Robust Portfolio Optimization

[00:00](https://odsbaron.github.io/markowitz-repro/video.html?t=0) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-1)

Suppose a portfolio breaks its risk limit. Should we cut every position in half, or choose a different mix of stocks?

## 02 · What does a 10% risk limit buy?

[00:10](https://odsbaron.github.io/markowitz-repro/video.html?t=10.4) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-2)

Start with the gray bar. Ten percent is a limit on forecast volatility. What happened after the trades?

[00:19](https://odsbaron.github.io/markowitz-repro/video.html?t=19.08) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-2-step-2)

The basic portfolio realized fourteen point four seven percent volatility. That’s well above the forecast limit.

[00:26](https://odsbaron.github.io/markowitz-repro/video.html?t=26.8) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-2-step-3)

Protecting both estimates brought volatility down to nine point zero three percent. Which adjustment did most of the work?

## 03 · Where the return line meets the risk limit

[00:36](https://odsbaron.github.io/markowitz-repro/video.html?t=36.08) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-3)

Each point represents two stock weights. The blue ellipse contains all the choices that fit our risk budget, tau.

[00:45](https://odsbaron.github.io/markowitz-repro/video.html?t=45.28) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-3-step-2)

Every portfolio on the purple line has the same expected return. Move that line out until it just touches the ellipse.

[00:55](https://odsbaron.github.io/markowitz-repro/video.html?t=55.12) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-3-step-3)

At that point, the return gradient is parallel to the risk gradient. Multiply by the inverse covariance matrix to get the optimal direction.

[01:05](https://odsbaron.github.io/markowitz-repro/video.html?t=65.84) · [Step 4](https://odsbaron.github.io/markowitz-repro/#slide-3-step-4)

Now stretch the blue ray until it reaches the boundary. The risk budget determines how much to invest.

## 04 · Forecast errors pull in opposite directions

[01:14](https://odsbaron.github.io/markowitz-repro/video.html?t=74.92) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-4)

Consider a long position. A negative forecast error hurts us most, so we move left to the lower bound.

[01:24](https://odsbaron.github.io/markowitz-repro/video.html?t=84.08) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-4-step-2)

For a short position the sign flips. The higher the stock return, the more the short loses.

[01:32](https://odsbaron.github.io/markowitz-repro/video.html?t=92.4) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-4-step-3)

The box allows both errors at once. At the upper left corner, the penalty is the sum of the error bounds times the absolute positions.

## 05 · One shock reaches the variance bound

[01:44](https://odsbaron.github.io/markowitz-repro/video.html?t=104.4) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-5)

Can one covariance shock make every term as bad as possible? Start by giving each stock’s volatility the sign of its weight.

[01:54](https://odsbaron.github.io/markowitz-repro/video.html?t=114.6) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-5-step-2)

Turn the column into a row. The inner product with our weights now adds up volatility times absolute exposure.

[02:03](https://odsbaron.github.io/markowitz-repro/video.html?t=123.56) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-5-step-3)

Multiply the column by the row. The diagonal entries are positive, and the cross terms are negative for this pair.

[02:13](https://odsbaron.github.io/markowitz-repro/video.html?t=133.08) · [Step 4](https://odsbaron.github.io/markowitz-repro/#slide-5-step-4)

Multiply this matrix by eta. The shock meets the entrywise bounds and adds exactly the worst possible variance.

## 06 · Two sources of risk share one budget

[02:22](https://odsbaron.github.io/markowitz-repro/video.html?t=142.12) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-6)

Picture the risk budget as a right triangle. The horizontal side measures nominal volatility, here eight percent.

[02:30](https://odsbaron.github.io/markowitz-repro/video.html?t=150.48) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-6-step-2)

The vertical side comes from the covariance shock. Its contribution to variance is six percent squared.

[02:38](https://odsbaron.github.io/markowitz-repro/video.html?t=158.24) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-6-step-3)

Add the two squares and take the square root. Eight squared plus six squared gives one hundred, so stressed volatility is ten percent.

## 07 · Scaling keeps stock proportions fixed

[02:49](https://odsbaron.github.io/markowitz-repro/video.html?t=169.4) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-7)

The original portfolio holds sixty percent in stock A and forty percent in stock B. Its stressed risk is twenty percent.

[02:59](https://odsbaron.github.io/markowitz-repro/video.html?t=179.32) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-7-step-2)

Divide the ten percent budget by twenty percent. Risk scales with the weights, so the multiplier is one half.

[03:08](https://odsbaron.github.io/markowitz-repro/video.html?t=188.4) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-7-step-3)

We end up with thirty percent in A, twenty in B, and fifty in cash. Reoptimization can change the ratio between the stocks.

## 08 · What does the forecast know?

[03:19](https://odsbaron.github.io/markowitz-repro/video.html?t=199.72) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-8)

Our simulation covers seventy-four stocks. At each trading close, we estimate covariance using prices available through that close.

[03:28](https://odsbaron.github.io/markowitz-repro/video.html?t=208.48) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-8-step-2)

Now look to the right of the trading date. We use the next five returns to construct a noisy forecast.

[03:37](https://odsbaron.github.io/markowitz-repro/video.html?t=217.88) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-8-step-3)

Within a seed, every rule sees the same noise. The future returns and full-sample variance make this a controlled simulation.

## 09 · 39 of 48 estimates match the paper

[03:47](https://odsbaron.github.io/markowitz-repro/video.html?t=227.8) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-9)

We checked eight portfolio rules against six reported statistics each. A check mark means agreement at the paper’s printed precision.

[03:57](https://odsbaron.github.io/markowitz-repro/video.html?t=237.28) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-9-step-2)

For joint protection, only turnover differs. Across the whole table, nine estimates differ.

[04:04](https://odsbaron.github.io/markowitz-repro/video.html?t=244.04) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-9-step-3)

Look at the turnover-limited row. Maximum drawdown was twenty-four point four five percent, against twenty-five percent in the paper.

## 10 · Switch each protection on and off

[04:13](https://odsbaron.github.io/markowitz-repro/video.html?t=253.6) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-10)

We can isolate each adjustment by switching it on separately. Start in the upper left with both protections off.

[04:22](https://odsbaron.github.io/markowitz-repro/video.html?t=262.68) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-10-step-2)

Move down the first column. The mean penalty alone lowers realized volatility slightly, to thirteen point nine four percent.

[04:31](https://odsbaron.github.io/markowitz-repro/video.html?t=271.8) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-10-step-3)

Now read across the first row. Covariance protection alone takes volatility to eight point seven seven percent.

[04:39](https://odsbaron.github.io/markowitz-repro/video.html?t=279.96) · [Step 4](https://odsbaron.github.io/markowitz-repro/#slide-10-step-4)

With both adjustments on, volatility is just over nine percent. Let’s compare the two rows directly.

## 11 · How much does covariance protection change risk?

[04:48](https://odsbaron.github.io/markowitz-repro/video.html?t=288.32) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-11)

Follow the solid blue line. Without a mean penalty, covariance protection cuts realized volatility by five point seven percentage points.

[04:57](https://odsbaron.github.io/markowitz-repro/video.html?t=297.92) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-11-step-2)

On the dashed line, the decline is four point nine points. The two lines cross because the mean penalty changes direction.

[05:07](https://odsbaron.github.io/markowitz-repro/video.html?t=307.84) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-11-step-3)

Subtract the two reductions. The interaction is about eight tenths of a percentage point, and it stays positive across all ten seeds.

## 12 · Which portfolio lost more from its peak?

[05:18](https://odsbaron.github.io/markowitz-repro/video.html?t=318.6) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-12)

The dashed line shows proportional scaling. Volatility was only five point nine five percent, yet by May twenty twelve the portfolio had lost nearly half its peak value.

[05:31](https://odsbaron.github.io/markowitz-repro/video.html?t=331.48) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-12-step-2)

Now follow the solid blue line. With covariance protection, the portfolio reached its worst loss earlier, in January two thousand eight.

[05:41](https://odsbaron.github.io/markowitz-repro/video.html?t=341.52) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-12-step-3)

That’s a difference of twenty-three point zero two percentage points between the two maximum drawdowns. The trade-off was more frequent overshooting.

## 13 · How does the optimizer use the risk budget?

[05:51](https://odsbaron.github.io/markowitz-repro/video.html?t=351.8) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-13)

The blue portion is nominal variance. The purple portion is the uncertainty charge, which uses just over half the budget under covariance protection alone.

[06:03](https://odsbaron.github.io/markowitz-repro/video.html?t=363.04) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-13-step-2)

With joint protection, the purple share falls to about forty-seven percent. This leaves more room for nominal risk.

[06:11](https://odsbaron.github.io/markowitz-repro/video.html?t=371.76) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-13-step-3)

Across ten seeds, nominal risk rose in all but one daily comparison, even though gross exposure fell every time.

## 14 · Can more overshoots mean better tracking?

[06:21](https://odsbaron.github.io/markowitz-repro/video.html?t=381.32) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-14)

Measure the distance below and above ten percent separately. The blue and purple segments add up to the average absolute error.

[06:31](https://odsbaron.github.io/markowitz-repro/video.html?t=391.2) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-14-step-2)

Adding mean protection cuts average shortfall by more than it increases average overshoot.

[06:37](https://odsbaron.github.io/markowitz-repro/video.html?t=397.6) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-14-step-3)

The joint rule ends up closer to target in nearly seventy-eight percent of windows. What if exceeding the target costs more?

## 15 · When does the preferred rule change?

[06:47](https://odsbaron.github.io/markowitz-repro/video.html?t=407.72) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-15)

Let lambda be the relative cost of overshooting. The blue line starts at mean shortfall and rises at the rate of mean overshoot.

[06:58](https://odsbaron.github.io/markowitz-repro/video.html?t=418.44) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-15-step-2)

Joint protection starts lower but rises faster. Its smaller shortfall helps when the two errors cost the same.

[07:07](https://odsbaron.github.io/markowitz-repro/video.html?t=427) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-15-step-3)

At the crossing, the shortfall saved exactly offsets the extra overshoot. Divide the saving by the increase to get about one point eight three.

[07:18](https://odsbaron.github.io/markowitz-repro/video.html?t=438.16) · [Step 4](https://odsbaron.github.io/markowitz-repro/#slide-15-step-4)

At twice the cost, covariance protection alone wins by less than two hundredths of a percentage point for this seed.

## 16 · The threshold varies across forecasts

[07:28](https://odsbaron.github.io/markowitz-repro/video.html?t=448) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-16)

Does that choice hold for other forecasts? Each bar marks the break-even cost for one noise seed. The dashed line is twice the cost.

[07:39](https://odsbaron.github.io/markowitz-repro/video.html?t=459.12) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-16-step-2)

The ten seeds share one market history. With two hundred and fifty-two returns per window, six bars clear the line.

[07:48](https://odsbaron.github.io/markowitz-repro/video.html?t=468.64) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-16-step-3)

Window length matters too. With five hundred and four returns per window, joint protection wins for all ten seeds at double cost.

## 17 · Execution can narrow the margin

[07:59](https://odsbaron.github.io/markowitz-repro/video.html?t=479.4) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-17)

For seed one, we also varied execution. On dates with repeated prices and volumes, we either traded or held the number of shares fixed.

[08:10](https://odsbaron.github.io/markowitz-repro/video.html?t=490.76) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-17-step-2)

The bottom pair uses uncentered second moments. Holding shares brings the crossing close to two.

[08:18](https://odsbaron.github.io/markowitz-repro/video.html?t=498.12) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-17-step-3)

Covariance protection alone wins all four comparisons at double cost. Its narrowest lead is less than three thousandths of a percentage point.

## 18 · Is 10% a ceiling or a target?

[08:28](https://odsbaron.github.io/markowitz-repro/video.html?t=508.8) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-18)

So what does ten percent mean? If it is a ceiling, proportional scaling of the basic portfolio avoided every rolling exceedance in this simulation.

[08:39](https://odsbaron.github.io/markowitz-repro/video.html?t=519.92) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-18-step-2)

If it is a target, reoptimization tracked it more closely and reduced maximum drawdown across all ten seeds.

[08:48](https://odsbaron.github.io/markowitz-repro/video.html?t=528.48) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-18-step-3)

The objective changes the choice. Future information, survivor selection and omitted market impact limit how far we can generalize these results.

## 19 · Why the risk limit binds

[08:58](https://odsbaron.github.io/markowitz-repro/video.html?t=538.88) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-19)

One final detail explains the risk budget. Suppose a portfolio maximizes net forecast return, earns a positive value, and leaves some risk unused.

[09:09](https://odsbaron.github.io/markowitz-repro/video.html?t=549.84) · [Step 2](https://odsbaron.github.io/markowitz-repro/#slide-19-step-2)

Scale every stock weight by the budget divided by current risk. The multiplier exceeds one, and unrestricted cash absorbs the change.

[09:19](https://odsbaron.github.io/markowitz-repro/video.html?t=559.76) · [Step 3](https://odsbaron.github.io/markowitz-repro/#slide-19-step-3)

We now meet the risk limit exactly and earn a higher objective value. That contradicts optimality, so a positive optimum uses the full budget.

## 20 · References and research materials

[09:31](https://odsbaron.github.io/markowitz-repro/video.html?t=571.4) · [Step 1](https://odsbaron.github.io/markowitz-repro/#slide-20)

The report gives all nine replication differences. The linked code and data let you check each comparison. Thank you.

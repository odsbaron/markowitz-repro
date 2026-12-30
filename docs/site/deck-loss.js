(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const windows = JSON.parse(byId("deck-data").textContent).windows;
  const cost = byId("cost-input");
  const period = byId("length-input");
  const marker = byId("loss-marker");
  const bars = byId("seed-bars");
  const loss = ([under, over], lambda) => under + lambda * over;

  function updateCost() {
    const lambda = Number(cost.value);
    const {cov, both} = windows["252-1"];
    const c = loss(cov, lambda), j = loss(both, lambda);
    const {left, dx, origin, dy} = marker.dataset;
    marker.setAttribute("transform", `translate(${Number(left) + dx * lambda} 0)`);
    const [blue, plum] = marker.querySelectorAll("circle");
    blue.setAttribute("cy", origin - dy * c);
    plum.setAttribute("cy", origin - dy * j);

    const winner = c < j ? "Covariance only" : "Joint protection";
    byId("cost-value").value = lambda.toFixed(2);
    byId("cost-result").textContent = c === j ? "Both rules have equal loss."
      : `${winner} wins by ${Math.abs(c - j).toFixed(5)} pp.`;
  }

  function updateSeeds() {
    const {base, dy} = bars.dataset;
    const crossings = [];
    let wins = 0;
    for (const group of bars.querySelectorAll("[data-seed]")) {
      const {cov, both} = windows[`${period.value}-${group.dataset.seed}`];
      const crossing = (cov[0] - both[0]) / (both[1] - cov[1]);
      crossings.push(crossing);
      const jointWins = loss(both, 2) < loss(cov, 2);
      if (jointWins) wins++;
      group.setAttribute("fill", jointWins ? "#a32874" : "#143dff");
      const rect = group.querySelector("rect"), label = group.querySelector("text");
      const height = crossing * dy;
      rect.setAttribute("height", height);
      rect.setAttribute("y", base - height);
      label.setAttribute("y", base - Math.max(height, 2 * dy) - 9);
      label.textContent = crossing.toFixed(3);
    }
    const low = Math.min(...crossings).toFixed(3), high = Math.max(...crossings).toFixed(3);
    byId("seed-wins").textContent = `${wins} / 10`;
    byId("seed-result").textContent =
      `Break-even costs range from ${low} to ${high}. Seed 1 crosses at ${crossings[0].toFixed(3)}.`;
    byId("seed-chart").setAttribute("aria-label",
      `Break-even costs by forecast seed for ${period.value} returns. Joint protection wins ${wins} of 10 at λ = 2.`);
  }

  cost.addEventListener("input", updateCost);
  period.addEventListener("change", updateSeeds);
  updateCost();
  updateSeeds();
})();

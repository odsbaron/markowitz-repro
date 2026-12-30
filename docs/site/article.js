"use strict";

const english = document.documentElement.lang === "en";
const byId = id => document.getElementById(id);
const sections = [...document.querySelectorAll("article > section")];
const chapters = [...document.querySelectorAll("aside nav a")];
function highlight() {
  const limit = document.querySelector("header").offsetHeight + 48;
  const atEnd = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2;
  const current = atEnd ? sections.length - 1 : Math.max(0, sections.filter(s => s.getBoundingClientRect().top < limit).length - 1);
  chapters.forEach((link, i) => {
    if (i === current) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("scroll", highlight, {passive: true});
window.addEventListener("load", highlight);

function monthly(months) {
  const plot = byId("plot"), bar = plot.querySelector(".cursor");
  let pos = 0;
  function show(i) {
    pos = Math.max(0, Math.min(months.length - 1, Math.round(i)));
    const [date, basic, cov] = months[pos];
    const basicText = (english ? "Scaled basic " : "等比例缩仓 ") + basic.toFixed(2) + "%";
    const covText = (english ? "Covariance only " : "协方差保护 ") + cov.toFixed(2) + "%";
    const x = 58 + 824 * pos / (months.length - 1);
    bar.hidden = false;
    bar.style.left = (100 * x / 900) + "%";
    bar.classList.toggle("flip", x > 450);
    bar.querySelector("output").innerHTML = date + '<br><span class="plum">' + basicText + '</span><br><span class="blue">' + covText + "</span>";
    plot.setAttribute("aria-valuenow", pos + 1);
    plot.setAttribute("aria-valuetext", [date, basicText, covText].join(english ? ", " : "，"));
  }
  function locate(event) {
    const bounds = plot.getBoundingClientRect();
    show(((event.clientX - bounds.left) * 900 / bounds.width - 58) * (months.length - 1) / 824);
  }
  plot.addEventListener("pointermove", locate);
  plot.addEventListener("pointerdown", locate);
  plot.addEventListener("pointerleave", e => { if (e.pointerType !== "touch") bar.hidden = true; });
  plot.addEventListener("focus", () => show(pos));
  plot.addEventListener("blur", () => {bar.hidden = true;});
  plot.addEventListener("keydown", event => {
    const keys = {ArrowLeft: pos-1, ArrowRight: pos+1, ArrowDown: pos-1, ArrowUp: pos+1,
                  PageUp: pos+12, PageDown: pos-12, Home: 0, End: months.length-1};
    if (event.key === "Escape") bar.hidden = true;
    if (Object.hasOwn(keys, event.key)) {
      event.preventDefault();
      show(keys[event.key]);
    }
  });
}

function sensitivity(costs) {
  const slider = byId("lambda"), period = byId("window"), seed = byId("seed");
  const download = byId("save-loss");
  const holder = byId("loss-figure");
  const blue = "#303984", plum = "#8b386f";
  const seeds = Array.from({length: 10}, (_,i) => i + 1);
  for (const i of seeds) seed.add(new Option(i,i));
  document.querySelector(".parameters").hidden = false;
  download.hidden = false;
  const loss = ([under, over], lambda) => under + lambda * over;
  function render() {
    const lambda = Number(slider.value);
    const {cov, both} = costs[period.value + "-" + seed.value];
    const cross = (cov[0] - both[0]) / (both[1] - cov[1]);
    const delta = loss(cov,lambda) - loss(both,lambda);
    const count = seeds.filter(i => {
      const pair = costs[period.value + "-" + i];
      return loss(pair.both,lambda) < loss(pair.cov,lambda);
    }).length;
    slider.nextElementSibling.value = lambda.toFixed(2);
    const choice = delta === 0 ? "两者损失相同" : (delta > 0 ? "联合保护" : "协方差保护") +
      "的损失低 " + Math.abs(delta).toFixed(5) + " 个百分点";
    const label = english ? period.value + " returns, seed " + seed.value + ", λ* ≈ " + cross.toFixed(3) : period.value + " 期窗口，种子 " + seed.value + "，交点 λ ≈ " + cross.toFixed(3);
    const winner = delta > 0 ? "joint protection" : "covariance protection alone";
    const difference = delta === 0 ? "the rules tie" : winner + " lowers loss by " + Math.abs(delta).toFixed(5) + " percentage points";
    byId("outcome").textContent = english ? label + ". At λ = " + lambda.toFixed(2) + ", " + difference +
      ". Joint protection wins for " + count + " of 10 seeds." : label + "。当 λ = " + lambda.toFixed(2) + " 时，" + choice +
      "。十个种子中，联合保护胜出 " + count + " 次。";
    const w = holder.clientWidth < 600 ? 440 : 860;
    const left = 49, right = w-20;
    const x = n => left + (right-left) * n / 6;
    const min = Math.floor(Math.min(cov[0], both[0])*2)/2;
    const max = Math.ceil(Math.max(loss(cov,6),loss(both,6))*2)/2;
    const y = n => 228 - 180 * (n-min)/(max-min);
    const parts = ['<svg viewBox="0 0 '+w+' 282" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="'+label+'">',
      '<rect width="100%" height="100%" fill="white"/><g font-family="Arial,Kaiti SC,STKaiti,KaiTi,serif" font-size="16">'];
    const text = (a,b,t,color="#354260",anchor="middle") =>
      parts.push('<text x="'+a+'" y="'+b+'" text-anchor="'+anchor+'" fill="'+color+'">'+t+'</text>');
    const path = (d,stroke,width=1,dash="none") =>
      parts.push('<path d="'+d+'" stroke="'+stroke+'" stroke-width="'+width+'" fill="none" stroke-dasharray="'+dash+'"/>');
    const point = (a,b,color) =>
      parts.push('<circle cx="'+a+'" cy="'+b+'" r="4.8" fill="'+color+'" stroke="white" stroke-width="1.2"/>');
    for (let tick=min; tick<=max; tick+=(max-min > 3 ? 1 : .5)) {
      path('M'+left+' '+y(tick)+'H'+right,"#d6dce8");
      text(left-8,y(tick)+5,tick.toFixed(1),"#354260","end");
    }
    for (let n=0;n<=6;n++) text(x(n),250,n);
    text(w/2,277,english ? "Relative cost of overshooting λ" : "相对超标成本 λ");
    text(6,22,english ? "Loss (pp)" : "损失（百分点）","#354260","start");
    path('M'+x(lambda)+' 44V228',"#52576d",1.2,"3 4");
    [[cov,blue,english ? "Covariance only" : "协方差保护","6 3"],[both,plum,english ? "Joint" : "联合保护","none"]].forEach(([rule,col,legend,dash],i) => {
      path("M"+left+" "+y(rule[0])+"L"+right+" "+y(loss(rule,6)),col,2.6,dash);
      const a=english ? w-283+i*185 : w-253+i*137;
      path("M"+a+" 17h31",col,2.6,dash);
      text(a+39,22,legend,col,"start");
    });
    point(x(cross),y(loss(cov,cross)),"#151e47");
    [cov,both].forEach((rule,i) => point(x(lambda),y(loss(rule,lambda)),i?plum:blue));
    const tagX = cross < 2.8 ? x(cross) : x(cross) - 12;
    const tagY = y(loss(cov,cross)) - 32;
    path("M"+x(cross)+" "+(y(loss(cov,cross))-6)+"V"+(tagY+9),"#29304c");
    parts.push('<rect x="'+(tagX-49)+'" y="'+(tagY-15)+'" width="98" height="21" fill="white"/>');
    text(tagX,tagY,"λ* = "+cross.toFixed(3),"#151e47");
    parts.push('</g></svg>');
    const svg = parts.join("");
    holder.innerHTML = svg;
    download.href = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
    download.download = "loss-" + period.value + "-seed-" + seed.value + ".svg";
  }
  for (const control of [period,seed,slider]) control.addEventListener("input",render);
  byId("reset").addEventListener("click", () => {
    slider.value = 2; period.value = 252; seed.value = 1; render();
  });
  window.addEventListener("resize",render);
  render();
}

if (byId("observations")) {
  const data = JSON.parse(byId("observations").textContent);
  monthly(data.months);
  sensitivity(data.costs);
}

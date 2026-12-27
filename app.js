// DNF Mobile Market: deliberately no fabricated market prices.
const CONFIG = Object.freeze({ refreshTargetMs: 60_000, providerConfigured: false });
const refreshButton = document.querySelector("#refresh");
const search = document.querySelector("#search");
const category = document.querySelector("#category");
function renderEmpty() {
  document.querySelector("#market-body").innerHTML =
    '<tr><td colspan="5" class="empty"><b>◇　等待接入行情接口</b><small>目前没有可验证的韩服手游实时行情数据。</small></td></tr>';
}
function checkProvider() {
  if (!CONFIG.providerConfigured) {
    refreshButton.disabled = true;
    refreshButton.textContent = "↻ 暂无可检查的数据源";
    refreshButton.title = "完成公开数据源适配后启用";
    document.querySelector(".warning p").textContent =
      "尚无已验证的手游公开接口；不会用端游 API 或虚构价格代替。";
  }
}
search.addEventListener("input", renderEmpty);
category.addEventListener("change", renderEmpty);
refreshButton.addEventListener("click", checkProvider);
renderEmpty();
checkProvider();
// TODO: Add a provider adapter only after verifying public endpoint, terms,
// pagination, coverage and rate limits for DNF Mobile KR specifically.
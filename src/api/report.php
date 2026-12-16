<?php
// Monthly SEO report for the client. Opened with a long random link; read-only.
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow'); header('Cache-Control: no-store'); header('Referrer-Policy: no-referrer');
$t = isset($_GET['t']) ? (string)$_GET['t'] : ''; $r = null; $ym = '';
if (preg_match('/^[a-f0-9]{40}$/', $t) && rs_rate('report-view', 60, 600)) {
  $f = dirname(__DIR__) . '/data/admin/reports.json'; $j = is_file($f) ? json_decode(file_get_contents($f), true) : null;
  foreach (is_array($j) ? $j : array() as $m => $row) if (isset($row['token']) && hash_equals($row['token'], $t)) { $r = $row; $ym = $m; }
}
function e($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
function n($v, $d = 0) { return $v === null ? '—' : number_format((float)$v, $d); }
function delta($now, $prev) { if ($prev === null || $now === null) return ''; if (!$prev) return $now ? '<span class="up">new</span>' : ''; $p = round(($now - $prev) / $prev * 100); return $p == 0 ? '<span class="eq">no change</span>' : '<span class="' . ($p > 0 ? 'up' : 'down') . '">' . ($p > 0 ? '▲ +' : '▼ ') . $p . '%</span>'; }
function lines($s) { $o = ''; foreach (preg_split('/\r?\n/', trim((string)$s)) as $l) if (trim($l) !== '') $o .= '<li>' . e(ltrim($l, "-•* \t")) . '</li>'; return $o; }
if (!$r) { http_response_code(404); echo '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Not found</title><p style="font:16px system-ui;margin:40px">This report link is not valid.</p>'; exit; }
$A = $r['frozen']; $S = $A['stats']; $P = $A['prev_stats']; $L = $A['leads']; $PL = $A['prev_leads'];
$sf = dirname(__DIR__) . '/data/admin/settings.json'; $s = is_file($sf) ? json_decode(file_get_contents($sf), true) : array(); $biz = !empty($s['business_name']) ? $s['business_name'] : 'Reliable Source Plumbing & Drains Ltd.';
$label = date('F Y', strtotime($ym . '-01')); $plabel = date('F', strtotime($A['prev_month'] . '-01')); $host = preg_replace('/[^A-Za-z0-9.\-]/', '', preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST']));
$max = max(1, $S['daily'] ? max($S['daily']) : 1); $ctr = ($r['gsc_clicks'] !== null && $r['gsc_impressions']) ? $r['gsc_clicks'] / $r['gsc_impressions'] * 100 : null;
$has_gsc = $r['gsc_clicks'] !== null || $r['gsc_impressions'] !== null || $r['gsc_position'] !== null; $has_gbp = $r['gbp_views'] !== null || $r['gbp_calls'] !== null || $r['reviews'] !== null;
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>SEO report · <?= e($label) ?> · <?= e($biz) ?></title>
<style>
*{box-sizing:border-box}body{margin:0;background:#EEF1F4;color:#14181F;font:14.5px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:860px;margin:0 auto;padding:14px 12px 30px}
.bar{display:flex;justify-content:flex-end;padding:6px 4px 14px}.bar button{font:inherit;font-weight:600;border:1px solid #D0D5DD;border-radius:99px;background:#fff;padding:8px 16px;cursor:pointer}
.paper{background:#fff;border-radius:12px;box-shadow:0 1px 2px rgba(20,24,31,.06),0 8px 28px rgba(20,24,31,.07);padding:38px 42px}
.top{display:flex;justify-content:space-between;gap:20px;align-items:flex-start;border-bottom:3px solid #14181F;padding-bottom:20px}
.top h1{margin:0;font-size:27px;line-height:1.15}.top p{margin:4px 0 0;color:#4A5565}.by{text-align:right;font-size:13px;color:#4A5565}.by b{display:block;color:#14181F;font-size:15px}
h2{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#4A5565;margin:30px 0 12px;padding-bottom:6px;border-bottom:1px solid #E3E7EC}
.sum{font-size:16px;white-space:pre-line;margin:18px 0 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.kpi{border:1px solid #E3E7EC;border-radius:10px;padding:14px 16px}.kpi b{display:block;font-size:26px;line-height:1.15}.kpi span{display:block;color:#4A5565;font-size:13px}.kpi small{font-size:12.5px;font-weight:600}
.up{color:#17663D}.down{color:#96201B}.eq{color:#4A5565}
.chart{display:flex;align-items:flex-end;gap:3px;height:110px;border-bottom:1.5px solid #D0D5DD;margin-top:6px}.chart i{flex:1;background:#17606B;border-radius:3px 3px 0 0;min-width:3px}
.axis{display:flex;justify-content:space-between;color:#4A5565;font-size:12px;margin-top:4px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:26px}
table{width:100%;border-collapse:collapse}td,th{padding:7px 6px;border-bottom:1px solid #E3E7EC;text-align:left;font-size:13.5px;overflow-wrap:anywhere}th{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#4A5565}td.r,th.r{text-align:right;white-space:nowrap}
ul{margin:0;padding-left:20px}li{margin:5px 0}
.note{color:#4A5565;font-size:12.5px;margin-top:30px;padding-top:14px;border-top:1px solid #E3E7EC}
.ok{color:#17663D;font-weight:600}.warn{color:#8A4B00;font-weight:600}
.foot{text-align:center;color:#5B6573;font-size:11.5px;padding-top:14px}
@media (max-width:640px){.paper{padding:22px 16px}.top,.two{display:block}.by{text-align:left;margin-top:12px}}
@media print{body{background:#fff}.wrap{max-width:none;padding:0}.paper{box-shadow:none;border-radius:0;padding:0}.bar{display:none}h2{break-after:avoid}.kpi,tr,li{break-inside:avoid}}
</style></head><body><div class="wrap">
<div class="bar"><button type="button" data-print>Print / Save PDF</button></div>
<main class="paper">
<div class="top"><div><h1>Monthly SEO report</h1><p><?= e($label) ?> · <?= e($biz) ?> · <?= e($host) ?></p></div><div class="by">Prepared by<b>Satin Graphic INC</b>satingraphic.ca</div></div>
<?php if (trim((string)$r['summary']) !== ''): ?><p class="sum"><?= e($r['summary']) ?></p><?php endif; ?>

<h2>Website visitors</h2>
<div class="kpis">
  <div class="kpi"><b><?= n($S['views']) ?></b><span>Page views</span><small><?= delta($S['views'], $P['views']) ?> <span class="eq">vs <?= e($plabel) ?></span></small></div>
  <div class="kpi"><b><?= n($S['search']) ?></b><span>Visits from search engines</span><small><?= delta($S['search'], $P['search']) ?></small></div>
  <div class="kpi"><b><?= n($L['requests']) ?></b><span>Requests from the website</span><small><?= delta($L['requests'], $PL['requests']) ?></small></div>
  <div class="kpi"><b><?= n($L['estimate']) ?></b><span>Estimate requests</span><small><?= delta($L['estimate'], $PL['estimate']) ?></small></div>
</div>
<?php if ($S['daily']): ?><div class="chart" role="img" aria-label="Page views per day"><?php foreach ($S['daily'] as $d => $v): ?><i title="<?= e($d . ': ' . $v) ?>" style="height:<?= max(2, round($v / $max * 100)) ?>%"></i><?php endforeach; ?></div><div class="axis"><span><?= e(date('M j', strtotime(array_key_first($S['daily'])))) ?></span><span><?= e(date('M j', strtotime(array_key_last($S['daily'])))) ?></span></div><?php endif; ?>
<div class="two">
  <div><h2>Most visited pages</h2><table><?php foreach ($S['pages'] as $p => $v): ?><tr><td><?= e($p) ?></td><td class="r"><?= n($v) ?></td></tr><?php endforeach; if (!$S['pages']) echo '<tr><td>No visits recorded.</td></tr>'; ?></table></div>
  <div><h2>Where visitors came from</h2><table><?php foreach ($S['refs'] as $p => $v): ?><tr><td><?= e($p) ?></td><td class="r"><?= n($v) ?></td></tr><?php endforeach; if (!$S['refs']) echo '<tr><td>No data.</td></tr>'; ?></table>
    <h2>Devices</h2><table><?php foreach ($S['dev'] as $p => $v): ?><tr><td><?= e($p) ?></td><td class="r"><?= $S['views'] ? round($v / $S['views'] * 100) : 0 ?>%</td></tr><?php endforeach; ?></table></div>
</div>

<?php if ($has_gsc): ?><h2>Google Search (Search Console)</h2>
<div class="kpis">
  <div class="kpi"><b><?= n($r['gsc_clicks']) ?></b><span>Clicks from Google</span></div>
  <div class="kpi"><b><?= n($r['gsc_impressions']) ?></b><span>Times shown in results</span></div>
  <div class="kpi"><b><?= $ctr === null ? '—' : n($ctr, 1) . '%' ?></b><span>Click-through rate</span></div>
  <div class="kpi"><b><?= n($r['gsc_position'], 1) ?></b><span>Average position</span></div>
  <?php if ($r['pages_indexed'] !== null): ?><div class="kpi"><b><?= n($r['pages_indexed']) ?></b><span>Pages indexed by Google (of <?= (int)$A['pages_live'] ?>)</span></div><?php endif; ?>
</div><?php endif; ?>
<?php if (trim((string)$r['queries']) !== ''): ?><h2>Top search terms</h2><table><tr><th>Search term</th><th class="r">Clicks</th><th class="r">Position</th></tr><?php foreach (preg_split('/\r?\n/', trim($r['queries'])) as $l): if (preg_match('/^(.*?)\s*[,|;\t]\s*([\d.]+)\s*[,|;\t]\s*([\d.]+)\s*$/', $l, $mm)) $c = array(trim($mm[1]), $mm[2], $mm[3]); else $c = array_map('trim', preg_split('/[|;\t]/', $l)); if ($c[0] === '') continue; ?><tr><td><?= e($c[0]) ?></td><td class="r"><?= e(isset($c[1]) ? $c[1] : '') ?></td><td class="r"><?= e(isset($c[2]) ? $c[2] : '') ?></td></tr><?php endforeach; ?></table><?php endif; ?>

<?php if ($has_gbp): ?><h2>Google Business Profile</h2>
<div class="kpis">
  <?php if ($r['gbp_views'] !== null): ?><div class="kpi"><b><?= n($r['gbp_views']) ?></b><span>Profile views</span></div><?php endif; ?>
  <?php if ($r['gbp_calls'] !== null): ?><div class="kpi"><b><?= n($r['gbp_calls']) ?></b><span>Calls from the profile</span></div><?php endif; ?>
  <?php if ($r['gbp_directions'] !== null): ?><div class="kpi"><b><?= n($r['gbp_directions']) ?></b><span>Direction requests</span></div><?php endif; ?>
  <?php if ($r['reviews'] !== null): ?><div class="kpi"><b><?= n($r['reviews']) ?></b><span>Google reviews<?= $r['rating'] !== null ? ' · ' . n($r['rating'], 1) . ' ★' : '' ?></span></div><?php endif; ?>
</div><?php endif; ?>

<?php if (!empty($r['audit'])): $au = $r['audit']; ?><h2>Website health check</h2>
<p><span class="<?= $au['issues'] ? 'warn' : 'ok' ?>"><?= (int)$au['ok'] ?> of <?= (int)$au['pages'] ?> pages passed every check</span> (title, description, main heading, canonical address, structured data, picture descriptions, indexing).</p>
<?php if ($au['issues']): ?><table><tr><th>Page</th><th>To fix</th></tr><?php foreach ($au['issues'] as $i): ?><tr><td><?= e($i['page']) ?></td><td><?= e($i['issue']) ?></td></tr><?php endforeach; ?></table><?php endif; endif; ?>

<?php if (trim((string)$r['work']) !== ''): ?><h2>Work completed this month</h2><ul><?= lines($r['work']) ?></ul><?php endif; ?>
<?php if (trim((string)$r['plan']) !== ''): ?><h2>Plan for next month</h2><ul><?= lines($r['plan']) ?></ul><?php endif; ?>

<p class="note">Visitor numbers come from the website’s own counter (no cookies; known bots are left out). Search numbers come from Google Search Console and Google Business Profile for the same month. Search rankings move for reasons outside anyone’s control, including Google’s own updates and what competitors do, so no position can be guaranteed; this report shows the work done and the results measured.</p>
</main>
<p class="foot">Satin Graphic INC · 50 Viceroy Rd, Unit 22–23, Vaughan, ON · info@satingraphic.ca</p>
</div><script src="/assets/print.js" defer></script>
</body></html>

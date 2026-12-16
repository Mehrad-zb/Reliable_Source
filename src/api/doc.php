<?php
// Customer view of a quote or invoice. The long random link is the key; nothing here can be changed.
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow'); header('Cache-Control: no-store'); header('Referrer-Policy: no-referrer');
$t = isset($_GET['t']) ? (string)$_GET['t'] : ''; $doc = null; $f = dirname(__DIR__) . '/data/admin/docs.json';
if (preg_match('/^[a-f0-9]{40}$/', $t) && rs_rate('doc-view', 60, 600)) {
  $j = is_file($f) ? json_decode(file_get_contents($f), true) : null;
  foreach (is_array($j) && isset($j['docs']) ? $j['docs'] : array() as $d) if (hash_equals($d['token'], $t)) $doc = $d;
}
function e($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
function m($v) { return ($v < 0 ? '−' : '') . 'CA$' . number_format(abs((float)$v), 2); }
function dt($s) { $x = strtotime($s); return $x ? date('M j, Y', $x) : ''; }
function num($v) { return rtrim(rtrim(number_format((float)$v, 2), '0'), '.'); }
if (!$doc) { http_response_code(404); echo '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Not found</title><p style="font:16px system-ui;margin:40px">This link is not valid. Please ask us for a new one.</p>'; exit; }
// remember the first time the customer opens it (the team's own visits, with the admin cookie, do not count)
if (empty($doc['viewed']) && $doc['status'] !== 'draft' && empty($_COOKIE['rs_admin'])) {
  $h = fopen($f, 'c+'); if ($h) { flock($h, LOCK_EX); $all = json_decode(stream_get_contents($h), true);
    if (is_array($all) && isset($all['docs'])) { foreach ($all['docs'] as &$x) if ($x['token'] === $doc['token'] && empty($x['viewed'])) $x['viewed'] = date('c'); unset($x); ftruncate($h, 0); rewind($h); fwrite($h, json_encode($all, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); }
    flock($h, LOCK_UN); fclose($h); }
}
$sf = dirname(__DIR__) . '/data/admin/settings.json'; $s = is_file($sf) ? json_decode(file_get_contents($sf), true) : array(); if (!is_array($s)) $s = array();
$g = function($k, $def = '') use ($s) { return isset($s[$k]) && $s[$k] !== '' ? $s[$k] : $def; };
$T = rs_doc_totals($doc); $st = rs_doc_status($doc); $inv = $doc['kind'] === 'invoice'; $biz = $g('business_name', 'Reliable Source Plumbing & Drains Ltd.');
$labels = array('draft' => 'Draft', 'sent' => $inv ? 'Unpaid' : 'Sent', 'partial' => 'Partly paid', 'overdue' => 'Overdue', 'paid' => 'Paid', 'void' => 'Void', 'accepted' => 'Accepted', 'declined' => 'Declined', 'invoiced' => 'Invoiced', 'expired' => 'Expired');
$terms = isset($doc['terms']) && $doc['terms'] !== '' ? $doc['terms'] : $g($inv ? 'invoice_note' : 'quote_note', $inv ? 'Payment is due by the due date.' : '');
$host = preg_replace('/[^A-Za-z0-9.\-]/', '', preg_replace('/:\d+$/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : ''));
$word = $inv ? 'Invoice' : 'Quote';
if ($inv) $barline = $st === 'paid' ? 'Paid in full' : ($st === 'void' ? 'This invoice was cancelled' : 'Balance due' . ($doc['due'] ? ' by ' . dt($doc['due']) : ''));
else $barline = $st === 'expired' ? 'This quote has expired' : 'Quote total' . ($doc['due'] && in_array($st, array('draft', 'sent'), true) ? ' · valid until ' . dt($doc['due']) : '');
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title><?= e($word . ' #' . $doc['number'] . ' · ' . $biz) ?></title>
<style>
*{box-sizing:border-box}body{margin:0;background:#EEF1F4;color:#14181F;font:14px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:720px;margin:0 auto;padding:14px 12px 30px}
.bar{display:flex;align-items:center;gap:12px;padding:6px 8px 14px}
.bar .amt{line-height:1.25}.bar .amt span{display:block;color:#3F4854;font-size:13px}.bar .amt b{font-size:18px}
.bar button{margin-left:auto;font:inherit;font-weight:600;border:1px solid #D0D5DD;border-radius:99px;background:#fff;padding:8px 16px;cursor:pointer}
.bar button:hover{background:#14181F;color:#fff;border-color:#14181F}
.st{display:inline-block;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;background:#DCE8FB;color:#1B4FA8}
.st.paid,.st.accepted,.st.invoiced{background:#D8F1E1;color:#17663D}.st.partial{background:#FFE2B8;color:#7A4300}.st.overdue,.st.expired,.st.declined,.st.void{background:#F9D9D7;color:#96201B}.st.draft{background:#E5E8EC;color:#3F4854}
.paper{background:#fff;border-radius:12px;box-shadow:0 1px 2px rgba(20,24,31,.06),0 8px 28px rgba(20,24,31,.07);padding:36px 40px}
.top{display:flex;justify-content:space-between;gap:24px;padding-bottom:22px;border-bottom:1px solid #E3E7EC}
.biz img{display:block;width:92px;height:auto;margin-bottom:8px}.biz b{display:block;font-size:14px}.biz span{display:block;color:#3F4854;font-size:12.5px;white-space:pre-line}
.id{text-align:right}.id h1{margin:0 0 8px;font-size:24px;font-weight:700}
.id table{margin:10px 0 0 auto;width:auto;border-collapse:collapse}.id td{padding:1px 0 1px 12px;font-size:12.5px;border:0}.id td:first-child{color:#5B6573;text-align:right}.id td:last-child{text-align:right}.id tr:last-child td:last-child{font-weight:700}
.mid{display:flex;justify-content:space-between;gap:24px;padding:16px 0 4px}
.lab{font-size:10.5px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:#3F4854;margin:0 0 4px}
.mid p{margin:0;white-space:pre-line;font-size:13px}.mid .r{text-align:right}.mid .r b{font-size:20px}
h2.title{font-size:15px;margin:18px 0 10px}
table.items{width:100%;border-collapse:collapse}
.items th{background:#F1F3F6;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:#3F4854;text-align:left;padding:9px 8px}
.items td{padding:12px 8px;border-bottom:1px solid #E3E7EC;vertical-align:top;font-size:13px}
.items td b{display:block}.items td small{display:block;color:#5B6573;font-size:11.5px;white-space:pre-line;overflow-wrap:anywhere;margin-top:2px}
.n{text-align:right;white-space:nowrap}
.tot{margin:14px 0 0 auto;width:min(100%,300px);font-size:13px}.tot div{display:flex;justify-content:space-between;padding:4px 8px}
.tot .big{border-top:1.5px solid #14181F;font-weight:700;font-size:15px;margin-top:4px;padding-top:9px}.tot .bal{background:#F1F3F6;font-weight:700;font-size:15px;padding:7px 8px}
.sched{margin-top:22px}.sched div{display:flex;justify-content:space-between;gap:16px;padding:6px 0;border-bottom:1px solid #E3E7EC;font-size:13px}
.txt{margin-top:22px}.txt p{margin:0;white-space:pre-line;font-size:13px}
.foot{text-align:center;color:#5B6573;font-size:11.5px;padding-top:14px}
@media (max-width:640px){.paper{padding:22px 16px}.top,.mid{flex-direction:column;gap:14px}.id,.mid .r{text-align:left}.id table{margin-left:0}.id td:first-child{text-align:left;padding-left:0}.items th:nth-child(4),.items td:nth-child(4){display:none}}
@media print{body{background:#fff}.wrap{max-width:none;padding:0}.paper{box-shadow:none;border-radius:0;padding:0}.bar{display:none}}
</style></head><body><div class="wrap">
<div class="bar"><span class="st <?= e($st) ?>"><?= e($labels[$st]) ?></span><div class="amt"><span><?= e($barline) ?></span><b><?= m($inv ? $T['balance'] : $T['total']) ?></b></div><button type="button" data-print>Print / Save PDF</button></div>
<main class="paper">
<div class="top">
  <div class="biz"><img src="/logo.svg" alt=""><b><?= e($biz) ?></b><span><?= e(trim($g('address') . "\n" . $g('email') . "\n" . $g('phone', '289-233-7221'))) ?></span><?php if ($g('hst_number')): ?><span>HST/GST# <?= e($g('hst_number')) ?></span><?php endif; ?></div>
  <div class="id"><h1><?= $word ?></h1><span class="st <?= e($st) ?>"><?= e($labels[$st]) ?></span>
    <table><tr><td>Issue date</td><td><?= e(dt($doc['date'])) ?></td></tr><?php if ($doc['due']): ?><tr><td><?= $inv ? 'Due date' : 'Valid until' ?></td><td><?= e(dt($doc['due'])) ?></td></tr><?php endif; ?><tr><td><?= $word ?> #</td><td><?= e($doc['number']) ?></td></tr></table></div>
</div>
<div class="mid">
  <div><p class="lab"><?= $inv ? 'Bill to' : 'Prepared for' ?></p><p><b><?= e($doc['customer']['name']) ?></b><?= "\n" . e(trim((isset($doc['customer']['company']) ? $doc['customer']['company'] : '') . "\n" . $doc['customer']['address'] . "\n" . $doc['customer']['email'] . "\n" . $doc['customer']['phone'])) ?></p></div>
  <div class="r"><p class="lab"><?= $inv ? 'Amount due' : 'Quote total' ?></p><p><b><?= m($inv ? $T['balance'] : $T['total']) ?></b></p></div>
</div>
<?php if (!empty($doc['title'])): ?><h2 class="title"><?= e($doc['title']) ?></h2><?php endif; ?>
<table class="items"><thead><tr><th>Product or service</th><th class="n">Qty</th><th class="n">Price</th><th>Tax</th><th class="n">Amount</th></tr></thead><tbody>
<?php foreach ($doc['items'] as $i): $nm = isset($i['name']) ? $i['name'] : $i['desc']; $ds = isset($i['name']) ? $i['desc'] : ''; ?><tr><td><b><?= e($nm) ?></b><?php if ($ds !== ''): ?><small><?= e($ds) ?></small><?php endif; ?></td><td class="n"><?= e(num($i['qty'])) ?></td><td class="n"><?= m($i['price']) ?></td><td><?= (!isset($i['taxed']) || $i['taxed']) ? 'HST ' . e(num($doc['tax_rate'])) . '%' : '—' ?></td><td class="n"><?= m($i['qty'] * $i['price']) ?></td></tr>
<?php endforeach; ?></tbody></table>
<div class="tot">
  <div><span>Subtotal</span><span><?= m($T['subtotal']) ?></span></div>
  <?php if ($T['discount'] > 0): ?><div><span>Discount</span><span><?= m(-$T['discount']) ?></span></div><?php endif; ?>
  <div><span>HST (<?= e(num($doc['tax_rate'])) ?>%)</span><span><?= m($T['tax']) ?></span></div>
  <div class="big"><span>Total</span><span><?= m($T['total']) ?></span></div>
  <?php if ($inv): foreach ($doc['payments'] as $p): ?><div><span>Paid <?= e(dt($p['date'])) ?><?= $p['method'] ? ' · ' . e($p['method']) : '' ?></span><span><?= m(-$p['amount']) ?></span></div><?php endforeach; ?>
  <div class="bal"><span>Balance due</span><span><?= m($T['balance']) ?></span></div><?php endif; ?>
</div>
<?php if (!empty($doc['schedule'])): ?><div class="sched"><p class="lab">Payment schedule</p><?php foreach ($doc['schedule'] as $r): ?><div><span><?= e($r['label'] !== '' ? $r['label'] : 'Payment') ?><?= $r['due'] ? ' · due ' . e(dt($r['due'])) : '' ?></span><b><?= m($r['amount']) ?></b></div><?php endforeach; ?></div><?php endif; ?>
<?php if ($doc['notes'] !== ''): ?><div class="txt"><p class="lab">Notes</p><p><?= e($doc['notes']) ?></p></div><?php endif; ?>
<?php if ($terms !== ''): ?><div class="txt"><p class="lab">Terms</p><p><?= e($terms) ?></p></div><?php endif; ?>
</main>
<p class="foot"><?= e($biz) ?> · <?= e($host) ?></p>
</div><script src="/assets/print.js" defer></script>
</body></html>

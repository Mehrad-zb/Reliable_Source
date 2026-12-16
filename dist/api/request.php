<?php
// Receives contact messages and estimate requests. Saved to /data/requests.jsonl; emailed when configured.
require __DIR__ . '/lib.php'; $cfg = rs_settings(require __DIR__ . '/config.php');
if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !rs_same_origin()) rs_json(array('ok' => false, 'error' => 'Not allowed.'), 405);
$in = rs_body();
if (!empty($in['website']) || (isset($in['t']) && (int)$in['t'] < 2500)) rs_json(array('ok' => true));
$r = array('time' => date('c'), 'type' => rs_clean(isset($in['type']) ? $in['type'] : 'contact', 20), 'page' => rs_clean(isset($in['page']) ? $in['page'] : '', 120));
foreach (array('name' => 80, 'phone' => 30, 'email' => 120, 'postal' => 12) as $k => $max) $r[$k] = rs_line(isset($in[$k]) ? $in[$k] : '', $max);
$r['message'] = rs_clean(isset($in['message']) ? $in['message'] : '', 2000);
$r['type'] = rs_line($r['type'], 20); $r['page'] = rs_line($r['page'], 120);
if (strlen($r['name']) < 2) rs_json(array('ok' => false, 'error' => 'Please tell us your name.'), 422);
if (strlen(preg_replace('/\D/', '', $r['phone'])) < 10 && !filter_var($r['email'], FILTER_VALIDATE_EMAIL)) rs_json(array('ok' => false, 'error' => 'Please add a phone number or an email so we can reach you.'), 422);
if (isset($in['estimate']) && is_array($in['estimate'])) $r['estimate'] = json_decode(rs_clean(json_encode($in['estimate']), 3000), true);
if (!rs_rate('request', 5, 900)) rs_json(array('ok' => false, 'error' => 'Too many requests. Please call 289-233-7221.'), 429);
file_put_contents(rs_data() . '/requests.jsonl', json_encode($r, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
if ($cfg['notify_email'] && $cfg['from_email']) {
  $body = ''; foreach ($r as $k => $v) $body .= ucfirst($k) . ': ' . (is_array($v) ? json_encode($v, JSON_PRETTY_PRINT) : $v) . "\n";
  $hdr = 'From: ' . $cfg['from_email'] . (filter_var($r['email'], FILTER_VALIDATE_EMAIL) ? "\r\nReply-To: " . $r['email'] : '');
  @mail($cfg['notify_email'], 'Website ' . $r['type'] . ' from ' . $r['name'], $body, $hdr);
}
rs_json(array('ok' => true));

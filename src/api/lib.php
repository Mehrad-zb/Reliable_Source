<?php
function rs_json($a, $code = 200) { http_response_code($code); header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff'); echo json_encode($a); exit; }
function rs_body() { if ((int)(isset($_SERVER['CONTENT_LENGTH']) ? $_SERVER['CONTENT_LENGTH'] : 0) > 20000) rs_json(array('ok' => false, 'error' => 'Too large.'), 413); $j = json_decode(file_get_contents('php://input', false, null, 0, 20000), true); return is_array($j) ? $j : array(); }
// single-line value: no line breaks, so it can never inject mail headers
function rs_line($s, $max) { return rs_clean(preg_replace('/[\r\n\t]+/', ' ', (string)$s), $max); }
function rs_clean($s, $max) { $s = trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F]/', '', (string)$s)); return function_exists('mb_substr') ? mb_substr($s, 0, $max) : substr($s, 0, $max); }
function rs_data($sub = '') { $d = dirname(__DIR__) . '/data' . ($sub ? "/$sub" : ''); if (!is_dir($d)) @mkdir($d, 0755, true); return $d; }
function rs_same_origin() { $o = isset($_SERVER['HTTP_ORIGIN']) ? parse_url($_SERVER['HTTP_ORIGIN'], PHP_URL_HOST) : null; $h = preg_replace('/:\d+$/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : ''); return !$o || strcasecmp($o, $h) === 0; }
// allow $max actions per $window seconds per visitor
function rs_rate($bucket, $max, $window) {
  $f = rs_data() . '/rate.json'; $ip = hash('sha256', $bucket . '|' . (isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : ''));
  $h = fopen($f, 'c+'); if (!$h) return true; flock($h, LOCK_EX);
  $all = json_decode(stream_get_contents($h), true); if (!is_array($all)) $all = array(); $now = time();
  foreach ($all as $k => $times) { $all[$k] = array_values(array_filter($times, function($t) use ($now, $window) { return $t > $now - $window; })); if (!$all[$k]) unset($all[$k]); }
  $ok = !isset($all[$ip]) || count($all[$ip]) < $max; if ($ok) $all[$ip][] = $now;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($all)); flock($h, LOCK_UN); fclose($h); return $ok;
}
// settings saved in the admin panel override config.php
function rs_settings($cfg) { $f = dirname(__DIR__) . '/data/admin/settings.json'; $s = is_file($f) ? json_decode(file_get_contents($f), true) : null; if (is_array($s)) { foreach (array('notify_email', 'from_email') as $k) if (!empty($s[$k])) $cfg[$k] = $s[$k]; if (isset($s['comments_open'])) $cfg['comments_open'] = (bool)$s['comments_open']; } return $cfg; }
// quotes & invoices: one place for the money maths (used by the admin and by the customer page)
function rs_money($v) { return round((float)$v, 2); }
function rs_doc_totals($d) {
  $sub = 0; $taxable = 0;
  foreach ($d['items'] as $i) { $a = rs_money($i['qty'] * $i['price']); $sub += $a; if (!isset($i['taxed']) || $i['taxed']) $taxable += $a; }
  $disc = min($sub, rs_money(isset($d['discount']) ? $d['discount'] : 0)); $share = $sub > 0 ? ($sub - $disc) / $sub : 0;
  $tax = rs_money($taxable * $share * $d['tax_rate'] / 100); $total = rs_money($sub - $disc + $tax);
  $paid = 0; foreach (isset($d['payments']) ? $d['payments'] : array() as $p) $paid += $p['amount'];
  return array('subtotal' => rs_money($sub), 'discount' => $disc, 'tax' => $tax, 'total' => $total, 'paid' => rs_money($paid), 'balance' => rs_money($total - $paid));
}
function rs_doc_status($d) {
  if ($d['kind'] === 'quote') return ($d['status'] === 'sent' && !empty($d['due']) && strtotime($d['due'] . ' 23:59:59') < time()) ? 'expired' : $d['status'];
  if (in_array($d['status'], array('draft', 'void'), true)) return $d['status'];
  $t = rs_doc_totals($d); if ($t['total'] > 0 && $t['balance'] <= 0.004) return 'paid'; if ($t['paid'] > 0) return 'partial';
  return (!empty($d['due']) && strtotime($d['due'] . ' 23:59:59') < time()) ? 'overdue' : $d['status'];
}

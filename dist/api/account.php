<?php
// Customer accounts: sign up, sign in, and see your own quotes, invoices and current promotions.
// Quotes and invoices are shown only after the email address has been confirmed, so nobody can
// read another customer's documents by signing up with their address.
require __DIR__ . '/lib.php';
$cfg = rs_settings(require __DIR__ . '/config.php');
function ac_fail($msg, $code = 400) { rs_json(array('ok' => false, 'error' => $msg), $code); }
function ac_file() { return rs_data('admin') . '/customers.json'; }
function ac_read() { $f = ac_file(); $j = is_file($f) ? json_decode(file_get_contents($f), true) : null; return is_array($j) && isset($j['customers']) ? $j : array('customers' => array()); }
function ac_edit($fn) {
  $h = fopen(ac_file(), 'c+'); if (!$h) ac_fail('Please try again in a moment.', 500); flock($h, LOCK_EX);
  $d = json_decode(stream_get_contents($h), true); if (!is_array($d) || !isset($d['customers'])) $d = array('customers' => array());
  $out = $fn($d); ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); fflush($h); flock($h, LOCK_UN); fclose($h); return $out;
}
function ac_pass_ok($p) { return is_string($p) && strlen($p) >= 8 && strlen($p) <= 200 && preg_match('/[A-Za-z]/', $p) && preg_match('/\d/', $p); }
function ac_public($c) { return array('name' => $c['name'], 'email' => $c['email'], 'phone' => $c['phone'], 'verified' => !empty($c['verified']), 'marketing' => !empty($c['marketing'])); }
function ac_code() { return str_pad((string)random_int(0, 999999), 6, '0', STR_PAD_LEFT); }
function ac_mail($cfg, $to, $subject, $text) {
  $host = preg_replace('/[^A-Za-z0-9.\-]/', '', preg_replace('/:\d+$/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : ''));
  $from = !empty($cfg['from_email']) ? $cfg['from_email'] : 'no-reply@' . preg_replace('/^www\./', '', $host);
  if (!filter_var($to, FILTER_VALIDATE_EMAIL) || !filter_var($from, FILTER_VALIDATE_EMAIL) || !function_exists('mail')) return false;
  $headers = "From: Reliable Source Plumbing <$from>\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nX-Auto-Response-Suppress: All";
  return @mail($to, '=?UTF-8?B?' . base64_encode(rs_line($subject, 120)) . '?=', $text, $headers, '-f' . $from);
}

$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
session_name('rs_cust');
session_set_cookie_params(array('lifetime' => 0, 'path' => '/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Lax'));
ini_set('session.use_strict_mode', '1'); ini_set('session.use_only_cookies', '1');
$sp = rs_data('admin') . '/csessions'; if (!is_dir($sp)) @mkdir($sp, 0700, true); if (is_dir($sp) && is_writable($sp)) session_save_path($sp);
session_start();
header('Cache-Control: no-store');

$a = isset($_GET['a']) ? preg_replace('/[^a-z_]/', '', $_GET['a']) : ''; $post = $_SERVER['REQUEST_METHOD'] === 'POST';
if (!in_array($_SERVER['REQUEST_METHOD'], array('GET', 'POST'), true)) ac_fail('Not allowed.', 405);
if ($post && !rs_same_origin()) ac_fail('Not allowed.', 403);
$in = $post ? rs_body() : array();
$me = null;
if (!empty($_SESSION['cid'])) {
  if (time() - (int)$_SESSION['seen'] > 14 * 86400) { $_SESSION = array(); session_destroy(); }
  else { $all = ac_read(); foreach ($all['customers'] as $c) if ($c['id'] === $_SESSION['cid'] && $c['pv'] === $_SESSION['pv'] && empty($c['disabled'])) $me = $c; if ($me) $_SESSION['seen'] = time(); else { $_SESSION = array(); session_destroy(); } }
}
$need_post = function() use ($post, &$me) { if (!$post) ac_fail('Not allowed.', 405); if ($me && (!isset($_SERVER['HTTP_X_CSRF']) || !hash_equals($_SESSION['csrf'], (string)$_SERVER['HTTP_X_CSRF']))) ac_fail('Your session expired. Reload the page.', 403); };
$sign_in = function($c) { session_regenerate_id(true); $_SESSION = array('cid' => $c['id'], 'pv' => $c['pv'], 'seen' => time(), 'csrf' => bin2hex(random_bytes(24))); };
$send_code = function($c, $why) use ($cfg) {
  $code = ac_code(); ac_edit(function(&$d) use ($c, $code) { foreach ($d['customers'] as &$x) if ($x['id'] === $c['id']) { $x['code'] = password_hash($code, PASSWORD_DEFAULT); $x['code_exp'] = time() + 1800; $x['code_tries'] = 0; } });
  $text = "Hello {$c['name']},\r\n\r\nYour Reliable Source Plumbing & Drains code is: $code\r\n\r\n" . ($why === 'reset' ? 'Enter it on the website to choose a new password.' : 'Enter it on the website to confirm your email address.') . "\r\nThe code works for 30 minutes. If you did not ask for it, you can ignore this email.\r\n";
  return ac_mail($cfg, $c['email'], $why === 'reset' ? 'Your password reset code' : 'Confirm your email address', $text);
};
$check_code = function($email, $code) {
  return ac_edit(function(&$d) use ($email, $code) {
    foreach ($d['customers'] as &$x) if ($x['email'] === $email) {
      if (empty($x['code']) || $x['code_exp'] < time() || (int)$x['code_tries'] >= 6) return 'That code has expired. Ask for a new one.';
      $x['code_tries'] = (int)$x['code_tries'] + 1;
      if (!password_verify((string)$code, $x['code'])) return 'That code is not right.';
      unset($x['code'], $x['code_exp'], $x['code_tries']); $x['verified'] = true; return $x;
    }
    return 'That code is not right.';
  });
};

if ($a === 'me') rs_json(array('ok' => true, 'user' => $me ? ac_public($me) : null, 'csrf' => $me ? $_SESSION['csrf'] : null));
if ($a === 'register') {
  $need_post();
  if (!empty($in['website']) || (isset($in['t']) && (int)$in['t'] < 2500)) rs_json(array('ok' => true, 'mail' => true)); // bots
  if (!rs_rate('acct-register', 5, 3600)) ac_fail('Too many sign-ups from this connection. Try again later.', 429);
  $name = rs_line(isset($in['name']) ? $in['name'] : '', 80); $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $phone = rs_line(isset($in['phone']) ? $in['phone'] : '', 30); $pass = isset($in['password']) ? (string)$in['password'] : '';
  if (strlen($name) < 2) ac_fail('Please enter your name.', 422);
  if (!filter_var($email, FILTER_VALIDATE_EMAIL)) ac_fail('Please enter a valid email address.', 422);
  if (!ac_pass_ok($pass)) ac_fail('Use at least 8 characters with letters and numbers.', 422);
  $new = array('id' => bin2hex(random_bytes(8)), 'name' => $name, 'email' => $email, 'phone' => $phone, 'pass' => password_hash($pass, PASSWORD_DEFAULT), 'pv' => bin2hex(random_bytes(6)), 'verified' => false, 'marketing' => !empty($in['marketing']), 'marketing_at' => !empty($in['marketing']) ? date('c') : null, 'created' => date('c'));
  $err = ac_edit(function(&$d) use ($new) { if (count($d['customers']) >= 20000) return 'Sign-up is closed for the moment.'; foreach ($d['customers'] as $c) if ($c['email'] === $new['email']) return 'exists'; $d['customers'][] = $new; return null; });
  if ($err === 'exists') ac_fail('That email already has an account. Sign in, or use “Forgot password”.', 409);
  if ($err) ac_fail($err, 409);
  $sign_in($new); $sent = $send_code($new, 'verify');
  rs_json(array('ok' => true, 'mail' => $sent));
}
if ($a === 'login') {
  $need_post();
  if (!rs_rate('acct-login', 10, 900)) ac_fail('Too many attempts. Try again in 15 minutes.', 429);
  $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $pass = isset($in['password']) ? (string)$in['password'] : ''; $hit = null; $all = ac_read();
  foreach ($all['customers'] as $c) if ($c['email'] === $email) $hit = $c;
  $ok = password_verify($pass, $hit ? $hit['pass'] : password_hash('x', PASSWORD_DEFAULT));
  if (!$hit || !$ok || !empty($hit['disabled'])) { usleep(400000); ac_fail('Wrong email or password.', 401); }
  $sign_in($hit); ac_edit(function(&$d) use ($hit) { foreach ($d['customers'] as &$x) if ($x['id'] === $hit['id']) $x['last_login'] = date('c'); });
  rs_json(array('ok' => true));
}
if ($a === 'logout') { $need_post(); $_SESSION = array(); session_destroy(); rs_json(array('ok' => true)); }
if ($a === 'forgot') {
  $need_post(); if (!rs_rate('acct-forgot', 5, 3600)) ac_fail('Too many requests. Try again later.', 429);
  $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $all = ac_read();
  foreach ($all['customers'] as $c) if ($c['email'] === $email && empty($c['disabled'])) $send_code($c, 'reset');
  rs_json(array('ok' => true)); // same answer whether or not the address has an account
}
if ($a === 'reset') {
  $need_post(); if (!rs_rate('acct-reset', 10, 3600)) ac_fail('Too many attempts. Try again later.', 429);
  $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $pass = isset($in['password']) ? (string)$in['password'] : '';
  if (!ac_pass_ok($pass)) ac_fail('Use at least 8 characters with letters and numbers.', 422);
  $r = $check_code($email, isset($in['code']) ? $in['code'] : ''); if (is_string($r)) ac_fail($r, 422);
  $pv = bin2hex(random_bytes(6)); ac_edit(function(&$d) use ($r, $pass, $pv) { foreach ($d['customers'] as &$x) if ($x['id'] === $r['id']) { $x['pass'] = password_hash($pass, PASSWORD_DEFAULT); $x['pv'] = $pv; } });
  $r['pv'] = $pv; $sign_in($r); rs_json(array('ok' => true));
}

if (!$me) ac_fail('Please sign in.', 401);
if ($a === 'verify') { $need_post(); if (!rs_rate('acct-verify', 12, 1800)) ac_fail('Too many attempts. Ask for a new code later.', 429); $r = $check_code($me['email'], isset($in['code']) ? $in['code'] : ''); if (is_string($r)) ac_fail($r, 422); rs_json(array('ok' => true)); }
if ($a === 'resend') { $need_post(); if (!empty($me['verified'])) rs_json(array('ok' => true, 'mail' => true)); if (!rs_rate('acct-resend', 4, 3600)) ac_fail('A code was sent a moment ago. Check your inbox and spam folder.', 429); rs_json(array('ok' => true, 'mail' => $send_code($me, 'verify'))); }
if ($a === 'prefs') {
  $need_post(); $name = rs_line(isset($in['name']) ? $in['name'] : $me['name'], 80); $phone = rs_line(isset($in['phone']) ? $in['phone'] : $me['phone'], 30); $mk = !empty($in['marketing']); if (strlen($name) < 2) ac_fail('Please enter your name.', 422);
  ac_edit(function(&$d) use ($me, $name, $phone, $mk) { foreach ($d['customers'] as &$x) if ($x['id'] === $me['id']) { $x['name'] = $name; $x['phone'] = $phone; if ($mk !== !empty($x['marketing'])) { $x['marketing'] = $mk; $x['marketing_at'] = date('c'); } } });
  rs_json(array('ok' => true));
}
if ($a === 'password') {
  $need_post(); if (!rs_rate('acct-pass', 6, 900)) ac_fail('Too many attempts. Try again later.', 429);
  if (!password_verify(isset($in['current']) ? (string)$in['current'] : '', $me['pass'])) ac_fail('Your current password is not right.', 403);
  $new = isset($in['new']) ? (string)$in['new'] : ''; if (!ac_pass_ok($new)) ac_fail('Use at least 8 characters with letters and numbers.', 422);
  $pv = bin2hex(random_bytes(6)); ac_edit(function(&$d) use ($me, $new, $pv) { foreach ($d['customers'] as &$x) if ($x['id'] === $me['id']) { $x['pass'] = password_hash($new, PASSWORD_DEFAULT); $x['pv'] = $pv; } });
  $_SESSION['pv'] = $pv; rs_json(array('ok' => true));
}
if ($a === 'data') {
  $docs = array();
  if (!empty($me['verified'])) {
    $f = rs_data('admin') . '/docs.json'; $j = is_file($f) ? json_decode(file_get_contents($f), true) : null; $base = ($https ? 'https://' : 'http://') . preg_replace('/[^A-Za-z0-9.:\-]/', '', $_SERVER['HTTP_HOST']);
    foreach (is_array($j) && isset($j['docs']) ? array_reverse($j['docs']) : array() as $d) {
      if ($d['status'] === 'draft' || strtolower($d['customer']['email']) !== $me['email']) continue; $t = rs_doc_totals($d);
      $docs[] = array('kind' => $d['kind'], 'number' => $d['number'], 'title' => isset($d['title']) ? $d['title'] : '', 'date' => $d['date'], 'due' => $d['due'], 'total' => $t['total'], 'balance' => $t['balance'], 'status' => rs_doc_status($d), 'link' => $base . '/api/doc.php?t=' . $d['token']);
    }
  }
  $promos = array(); $pf = rs_data('admin') . '/promos.json'; $pj = is_file($pf) ? json_decode(file_get_contents($pf), true) : null; $today = date('Y-m-d');
  foreach (is_array($pj) ? $pj : array() as $p) if (!empty($p['active']) && ($p['ends'] === '' || $p['ends'] >= $today) && ($p['starts'] === '' || $p['starts'] <= $today)) $promos[] = array('title' => $p['title'], 'text' => $p['text'], 'code' => $p['code'], 'ends' => $p['ends']);
  rs_json(array('ok' => true, 'docs' => $docs, 'promos' => $promos));
}
ac_fail('Unknown action.', 404);

<?php
// Reliable Source admin API. File storage under /data/admin (never web-readable).
require __DIR__ . '/lib.php';
require __DIR__ . '/editor.php';
$cfg = require __DIR__ . '/config.php';

const RS_ROLES = array(
  'owner'   => array('requests', 'requests.delete', 'comments', 'settings', 'members', 'stats', 'billing', 'editor'),
  'manager' => array('requests', 'requests.delete', 'comments', 'settings', 'stats', 'billing', 'editor'),
  'staff'   => array('requests', 'comments'),
);
const RS_IDLE = 7200;      // signed out after 2 hours without activity
const RS_PASS_MIN = 10;

function adm_dir() { return rs_data('admin'); }
function adm_read($name, $def = array()) { $f = adm_dir() . "/$name.json"; if (!is_file($f)) return $def; $j = json_decode(file_get_contents($f), true); return is_array($j) ? $j : $def; }
// read-modify-write under an exclusive lock; $fn gets the data by reference and returns the reply
function adm_edit($name, $fn) {
  $h = fopen(adm_dir() . "/$name.json", 'c+'); if (!$h) rs_json(array('ok' => false, 'error' => 'Storage is not writable.'), 500);
  flock($h, LOCK_EX); $d = json_decode(stream_get_contents($h), true); if (!is_array($d)) $d = array();
  $out = $fn($d);
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); fflush($h); flock($h, LOCK_UN); fclose($h);
  return $out;
}
function adm_fail($msg, $code = 400) { rs_json(array('ok' => false, 'error' => $msg), $code); }
function adm_log($who, $what) { @file_put_contents(adm_dir() . '/audit.jsonl', json_encode(array('time' => date('c'), 'who' => $who, 'what' => $what)) . "\n", FILE_APPEND | LOCK_EX); }
function adm_public_user($u) { return array('id' => $u['id'], 'name' => $u['name'], 'email' => $u['email'], 'role' => $u['role'], 'disabled' => !empty($u['disabled']), 'created' => $u['created'], 'last_login' => isset($u['last_login']) ? $u['last_login'] : null); }
function adm_password_ok($p) { return is_string($p) && strlen($p) >= RS_PASS_MIN && strlen($p) <= 200 && preg_match('/[A-Za-z]/', $p) && preg_match('/\d/', $p); }
function adm_owner_count($users) { $n = 0; foreach ($users as $u) if ($u['role'] === 'owner' && empty($u['disabled'])) $n++; return $n; }
function adm_base() { $https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off'); return ($https ? 'https://' : 'http://') . preg_replace('/[^A-Za-z0-9.:\-]/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : ''); }

// ---- quotes & invoices helpers ----
function doc_money($v) { return rs_money($v); }
function doc_totals($d) { return rs_doc_totals($d); }
function doc_status($d) { return rs_doc_status($d); }
function doc_out($d) { $d['totals'] = doc_totals($d); $d['status_now'] = doc_status($d); $d['link'] = adm_base() . '/api/doc.php?t=' . $d['token']; return $d; }

// ---- session ----
$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
session_name('rs_admin');
session_set_cookie_params(array('lifetime' => 0, 'path' => '/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Strict'));
ini_set('session.use_strict_mode', '1'); ini_set('session.use_only_cookies', '1');
$sp = adm_dir() . '/sessions'; if (!is_dir($sp)) @mkdir($sp, 0700, true); if (is_dir($sp) && is_writable($sp)) session_save_path($sp);
session_start();

$a = isset($_GET['a']) ? preg_replace('/[^a-z_]/', '', $_GET['a']) : '';
$post = $_SERVER['REQUEST_METHOD'] === 'POST';
if (!in_array($_SERVER['REQUEST_METHOD'], array('GET', 'POST'), true)) adm_fail('Not allowed.', 405);
if ($post && !rs_same_origin()) adm_fail('Not allowed.', 403);
$in = ($post && $a !== 'ed_image') ? rs_body() : array();
ed_sync();

$me = null;
if (!empty($_SESSION['uid'])) {
  if (time() - (int)$_SESSION['seen'] > RS_IDLE) { $_SESSION = array(); session_destroy(); }
  else { $store = adm_read('users'); foreach (isset($store['users']) ? $store['users'] : array() as $u) if ($u['id'] === $_SESSION['uid'] && empty($u['disabled']) && $u['pv'] === $_SESSION['pv']) $me = $u; if ($me) $_SESSION['seen'] = time(); else { $_SESSION = array(); session_destroy(); } }
}
$can = function($perm) use (&$me) { return $me && in_array($perm, RS_ROLES[$me['role']], true); };
$need = function($perm) use ($can, &$me) { if (!$me) adm_fail('Please sign in.', 401); if (!$can($perm)) adm_fail('You do not have access to this.', 403); };
$post_only = function() use ($post, &$me) { if (!$post) adm_fail('Not allowed.', 405); if ($me && (!isset($_SERVER['HTTP_X_CSRF']) || !hash_equals($_SESSION['csrf'], (string)$_SERVER['HTTP_X_CSRF']))) adm_fail('Your session expired. Reload the page.', 403); };

// ---- sign in / invitations ----
if ($a === 'me') {
  $store = adm_read('users');
  rs_json(array('ok' => true, 'user' => $me ? adm_public_user($me) : null, 'perms' => $me ? RS_ROLES[$me['role']] : array(), 'csrf' => $me ? $_SESSION['csrf'] : null, 'setup' => empty($store['users'])));
}
if ($a === 'login') {
  $post_only();
  if (!rs_rate('admin-login', 8, 900)) adm_fail('Too many attempts. Try again in 15 minutes.', 429);
  $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $pass = isset($in['password']) ? (string)$in['password'] : '';
  $store = adm_read('users'); $hit = null;
  foreach (isset($store['users']) ? $store['users'] : array() as $u) if ($u['email'] === $email) $hit = $u;
  // always run one verify so timing does not reveal which emails exist
  $ok = password_verify($pass, $hit ? $hit['pass'] : '$2y$10$N9hhPvLRhZ.7vkIIjp2ujOmUTiSPsQECLDqCUcyxQDvZrTna7Qnuu');
  if (!$hit || !$ok || !empty($hit['disabled'])) { adm_log($email, 'login failed'); usleep(400000); adm_fail('Wrong email or password.', 401); }
  session_regenerate_id(true);
  $_SESSION = array('uid' => $hit['id'], 'pv' => $hit['pv'], 'seen' => time(), 'csrf' => bin2hex(random_bytes(24)));
  adm_edit('users', function(&$d) use ($hit) { foreach ($d['users'] as &$u) if ($u['id'] === $hit['id']) { $u['last_login'] = date('c'); } });
  adm_log($email, 'login');
  rs_json(array('ok' => true));
}
if ($a === 'logout') { $post_only(); if ($me) adm_log($me['email'], 'logout'); $_SESSION = array(); session_destroy(); rs_json(array('ok' => true)); }

// An invitation is a one-time link. The first one (owner) is seeded by admin_setup.php and only works while there are no users.
$find_invite = function($token) {
  if (!is_string($token) || !preg_match('/^[a-f0-9]{48}$/', $token)) return null;
  $hash = hash('sha256', $token); $store = adm_read('users');
  foreach (isset($store['invites']) ? $store['invites'] : array() as $i) if (hash_equals($i['hash'], $hash) && $i['expires'] > time()) return $i;
  if (empty($store['users']) && is_file(__DIR__ . '/admin_setup.php')) { $s = require __DIR__ . '/admin_setup.php'; if (is_array($s) && hash_equals($s['hash'], $hash) && $s['expires'] > time()) return array('hash' => $hash, 'email' => '', 'name' => '', 'role' => 'owner', 'expires' => $s['expires'], 'seed' => true); }
  return null;
};
if ($a === 'invite_info') {
  if (!rs_rate('admin-invite', 20, 900)) adm_fail('Too many attempts.', 429);
  $i = $find_invite(isset($_GET['token']) ? $_GET['token'] : '');
  if (!$i) adm_fail('This invitation link is not valid any more.', 404);
  rs_json(array('ok' => true, 'email' => $i['email'], 'name' => $i['name'], 'role' => $i['role']));
}
if ($a === 'accept') {
  $post_only();
  if (!rs_rate('admin-invite', 20, 900)) adm_fail('Too many attempts.', 429);
  $i = $find_invite(isset($in['token']) ? $in['token'] : ''); if (!$i) adm_fail('This invitation link is not valid any more.', 404);
  $name = rs_line(isset($in['name']) ? $in['name'] : '', 80); $email = strtolower(rs_line(!empty($i['email']) ? $i['email'] : (isset($in['email']) ? $in['email'] : ''), 120)); $pass = isset($in['password']) ? (string)$in['password'] : '';
  if (strlen($name) < 2) adm_fail('Please enter your name.', 422);
  if (!filter_var($email, FILTER_VALIDATE_EMAIL)) adm_fail('Please enter a valid email.', 422);
  if (!adm_password_ok($pass)) adm_fail('Use at least ' . RS_PASS_MIN . ' characters with letters and numbers.', 422);
  $err = adm_edit('users', function(&$d) use ($i, $name, $email, $pass) {
    if (!isset($d['users'])) $d['users'] = array(); if (!isset($d['invites'])) $d['invites'] = array();
    if (!empty($i['seed']) && $d['users']) return 'This invitation link is not valid any more.';
    foreach ($d['users'] as $u) if ($u['email'] === $email) return 'That email already has an account.';
    $d['users'][] = array('id' => bin2hex(random_bytes(8)), 'name' => $name, 'email' => $email, 'role' => $i['role'], 'pass' => password_hash($pass, PASSWORD_DEFAULT), 'pv' => bin2hex(random_bytes(6)), 'created' => date('c'));
    $d['invites'] = array_values(array_filter($d['invites'], function($x) use ($i) { return $x['hash'] !== $i['hash']; }));
    return null;
  });
  if ($err) adm_fail($err, 409);
  adm_log($email, 'account created (' . $i['role'] . ')');
  rs_json(array('ok' => true));
}

if (!$me) adm_fail('Please sign in.', 401);

// ---- requests ----
$load_requests = function() {
  $f = rs_data() . '/requests.jsonl'; $out = array(); if (!is_file($f)) return $out;
  $state = adm_read('requests');
  foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $line) {
    $r = json_decode($line, true); if (!is_array($r)) continue; $id = substr(sha1($line), 0, 16);
    $s = isset($state[$id]) ? $state[$id] : array(); if (!empty($s['deleted'])) continue;
    $r['id'] = $id; $r['status'] = isset($s['status']) ? $s['status'] : 'new'; $r['note'] = isset($s['note']) ? $s['note'] : ''; $r['by'] = isset($s['by']) ? $s['by'] : '';
    $out[] = $r;
  }
  return array_reverse($out);
};
if ($a === 'requests') { $need('requests'); rs_json(array('ok' => true, 'requests' => $load_requests(), 'can_delete' => $can('requests.delete'))); }
if ($a === 'request_update') {
  $post_only(); $need('requests');
  $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : ''); $status = isset($in['status']) ? $in['status'] : '';
  if (strlen($id) !== 16 || !in_array($status, array('new', 'contacted', 'booked', 'done', 'spam'), true)) adm_fail('Bad request.', 422);
  $note = rs_clean(isset($in['note']) ? $in['note'] : '', 1000);
  adm_edit('requests', function(&$d) use ($id, $status, $note, $me) { $d[$id] = array('status' => $status, 'note' => $note, 'by' => $me['name'], 'at' => date('c')); });
  rs_json(array('ok' => true));
}
if ($a === 'request_delete') {
  $post_only(); $need('requests.delete');
  $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : ''); if (strlen($id) !== 16) adm_fail('Bad request.', 422);
  adm_edit('requests', function(&$d) use ($id, $me) { $d[$id] = array('deleted' => true, 'by' => $me['name'], 'at' => date('c')); });
  adm_log($me['email'], "request $id removed"); rs_json(array('ok' => true));
}

// ---- blog comments ----
if ($a === 'comments') {
  $need('comments'); $out = array();
  foreach ($cfg['posts'] as $slug) { $f = rs_data('comments') . "/$slug.json"; $list = is_file($f) ? json_decode(file_get_contents($f), true) : array(); foreach (is_array($list) ? $list : array() as $c) { $c['post'] = $slug; $c['hidden'] = !empty($c['hidden']); $out[] = $c; } }
  usort($out, function($x, $y) { return $y['time'] - $x['time']; });
  rs_json(array('ok' => true, 'comments' => $out));
}
if ($a === 'comment_update') {
  $post_only(); $need('comments');
  $slug = isset($in['post']) ? $in['post'] : ''; $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : ''); $op = isset($in['op']) ? $in['op'] : '';
  if (!in_array($slug, $cfg['posts'], true) || !$id || !in_array($op, array('hide', 'show', 'delete'), true)) adm_fail('Bad request.', 422);
  $h = fopen(rs_data('comments') . "/$slug.json", 'c+'); flock($h, LOCK_EX); $all = json_decode(stream_get_contents($h), true); if (!is_array($all)) $all = array();
  foreach ($all as $k => $c) if ($c['id'] === $id) { if ($op === 'delete') unset($all[$k]); else $all[$k]['hidden'] = ($op === 'hide'); }
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode(array_values($all), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); flock($h, LOCK_UN); fclose($h);
  adm_log($me['email'], "comment $id $op"); rs_json(array('ok' => true));
}

// ---- dashboard ----
if ($a === 'dashboard') {
  $reqs = $load_requests(); $counts = array('new' => 0, 'contacted' => 0, 'booked' => 0, 'done' => 0, 'spam' => 0);
  foreach ($reqs as $r) $counts[$r['status']]++;
  $out = array('ok' => true, 'requests' => $counts, 'latest' => array_slice($reqs, 0, 6), 'stats' => null, 'billing' => null);
  if ($can('billing')) {
    $b = array('quotes_open' => 0, 'quotes_open_total' => 0, 'unpaid' => 0, 'unpaid_total' => 0, 'paid_30' => 0, 'recent' => array());
    $docs = adm_read('docs'); $list = isset($docs['docs']) ? $docs['docs'] : array();
    foreach ($list as $d) { $t = doc_totals($d);
      if ($d['kind'] === 'quote' && in_array(doc_status($d), array('draft', 'sent'), true)) { $b['quotes_open']++; $b['quotes_open_total'] += $t['total']; }
      if ($d['kind'] === 'invoice' && $d['status'] !== 'void' && $t['balance'] > 0.004) { $b['unpaid']++; $b['unpaid_total'] += $t['balance']; }
      foreach (isset($d['payments']) ? $d['payments'] : array() as $pm) if (strtotime($pm['date']) > time() - 30 * 86400) $b['paid_30'] += $pm['amount'];
    }
    foreach (array_slice(array_reverse($list), 0, 5) as $d) { $t = doc_totals($d); $b['recent'][] = array('number' => $d['number'], 'kind' => $d['kind'], 'name' => $d['customer']['name'], 'status' => doc_status($d), 'total' => $t['total']); }
    $out['billing'] = $b;
  }
  if ($can('stats')) { $views = array('today' => 0, 'week' => 0); }
  if ($can('stats')) {
    $days = array(); $acc = array('pages' => array(), 'refs' => array(), 'dev' => array()); $total = 0; $cache = array();
    for ($i = 29; $i >= 0; $i--) {
      $day = date('Y-m-d', time() - $i * 86400); $f = rs_data('stats') . '/' . substr($day, 0, 7) . '.json';
      if (!isset($cache[$f])) { $j = is_file($f) ? json_decode(file_get_contents($f), true) : array(); $cache[$f] = is_array($j) ? $j : array(); }
      $d = isset($cache[$f][$day]) ? $cache[$f][$day] : array('views' => 0); $days[] = array('day' => $day, 'views' => (int)$d['views']); $total += (int)$d['views'];
      foreach (array('pages', 'refs', 'dev') as $k) foreach (isset($d[$k]) ? $d[$k] : array() as $name => $n) $acc[$k][$name] = (isset($acc[$k][$name]) ? $acc[$k][$name] : 0) + $n;
    }
    $pages = $acc['pages']; $refs = $acc['refs']; $dev = $acc['dev'];
    arsort($pages); arsort($refs); arsort($dev);
    $n = count($days); $out['stats'] = array('today' => $days[$n - 1]['views'], 'week' => array_sum(array_map(function($x) { return $x['views']; }, array_slice($days, -7))), 'days' => $days, 'total' => $total, 'pages' => array_slice($pages, 0, 10, true), 'refs' => array_slice($refs, 0, 8, true), 'devices' => $dev);
  }
  rs_json($out);
}

// ---- business settings ----
$settings_fields = array('business_name' => 120, 'phone' => 30, 'email' => 120, 'notify_email' => 120, 'from_email' => 120, 'hours' => 300, 'address' => 300, 'service_areas' => 600, 'google_reviews_url' => 300, 'facebook_url' => 300, 'instagram_url' => 300, 'hst_number' => 40, 'tax_rate' => 6, 'invoice_note' => 600, 'quote_note' => 600);
if ($a === 'settings' && !$post) { $need('settings'); $s = adm_read('settings'); $out = array(); foreach ($settings_fields as $k => $m) $out[$k] = isset($s[$k]) ? $s[$k] : ''; $out['comments_open'] = isset($s['comments_open']) ? (bool)$s['comments_open'] : true; rs_json(array('ok' => true, 'settings' => $out)); }
if ($a === 'settings') {
  $post_only(); $need('settings'); $new = array();
  foreach ($settings_fields as $k => $m) $new[$k] = in_array($k, array('hours', 'address', 'service_areas', 'invoice_note', 'quote_note'), true) ? rs_clean(isset($in[$k]) ? $in[$k] : '', $m) : rs_line(isset($in[$k]) ? $in[$k] : '', $m);
  foreach (array('email', 'notify_email', 'from_email') as $k) if ($new[$k] !== '' && !filter_var($new[$k], FILTER_VALIDATE_EMAIL)) adm_fail("“{$new[$k]}” is not a valid email address.", 422);
  foreach (array('google_reviews_url', 'facebook_url', 'instagram_url') as $k) if ($new[$k] !== '' && !preg_match('~^https://[^\s<>"\']+$~', $new[$k])) adm_fail('Links must start with https://', 422);
  if ($new['tax_rate'] !== '' && (!is_numeric($new['tax_rate']) || $new['tax_rate'] < 0 || $new['tax_rate'] > 30)) adm_fail('The tax rate must be a number between 0 and 30.', 422);
  $new['comments_open'] = !empty($in['comments_open']);
  adm_edit('settings', function(&$d) use ($new) { $d = $new; });
  adm_log($me['email'], 'settings saved'); rs_json(array('ok' => true));
}

// ---- my account ----
if ($a === 'password') {
  $post_only();
  if (!rs_rate('admin-pass', 6, 900)) adm_fail('Too many attempts. Try again later.', 429);
  $cur = isset($in['current']) ? (string)$in['current'] : ''; $new = isset($in['new']) ? (string)$in['new'] : '';
  if (!password_verify($cur, $me['pass'])) adm_fail('Your current password is not right.', 403);
  if (!adm_password_ok($new)) adm_fail('Use at least ' . RS_PASS_MIN . ' characters with letters and numbers.', 422);
  $pv = bin2hex(random_bytes(6));
  adm_edit('users', function(&$d) use ($me, $new, $pv) { foreach ($d['users'] as &$u) if ($u['id'] === $me['id']) { $u['pass'] = password_hash($new, PASSWORD_DEFAULT); $u['pv'] = $pv; } });
  $_SESSION['pv'] = $pv; session_regenerate_id(true); // other devices are signed out
  adm_log($me['email'], 'password changed'); rs_json(array('ok' => true));
}

// ---- members ----
if ($a === 'members') {
  $need('members'); $store = adm_read('users'); $inv = array();
  foreach (isset($store['invites']) ? $store['invites'] : array() as $i) if ($i['expires'] > time()) $inv[] = array('id' => substr($i['hash'], 0, 12), 'email' => $i['email'], 'name' => $i['name'], 'role' => $i['role'], 'expires' => date('c', $i['expires']));
  rs_json(array('ok' => true, 'members' => array_map('adm_public_user', $store['users']), 'invites' => $inv, 'roles' => RS_ROLES));
}
if ($a === 'invite') {
  $post_only(); $need('members');
  $email = strtolower(rs_line(isset($in['email']) ? $in['email'] : '', 120)); $name = rs_line(isset($in['name']) ? $in['name'] : '', 80); $role = isset($in['role']) ? $in['role'] : '';
  if (!filter_var($email, FILTER_VALIDATE_EMAIL) || !isset(RS_ROLES[$role])) adm_fail('Enter a valid email and pick a role.', 422);
  $token = bin2hex(random_bytes(24));
  $err = adm_edit('users', function(&$d) use ($email, $name, $role, $token) {
    foreach ($d['users'] as $u) if ($u['email'] === $email) return 'That email already has an account.';
    if (!isset($d['invites'])) $d['invites'] = array();
    $d['invites'] = array_values(array_filter($d['invites'], function($x) use ($email) { return $x['email'] !== $email && $x['expires'] > time(); }));
    if (count($d['invites']) >= 20) return 'Too many open invitations.';
    $d['invites'][] = array('hash' => hash('sha256', $token), 'email' => $email, 'name' => $name, 'role' => $role, 'expires' => time() + 7 * 86400); return null;
  });
  if ($err) adm_fail($err, 409);
  adm_log($me['email'], "invited $email as $role");
  rs_json(array('ok' => true, 'link' => adm_base() . '/admin/#invite=' . $token)); // shown once; only its hash is stored
}
if ($a === 'invite_cancel') {
  $post_only(); $need('members'); $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : '');
  adm_edit('users', function(&$d) use ($id) { $d['invites'] = array_values(array_filter(isset($d['invites']) ? $d['invites'] : array(), function($x) use ($id) { return substr($x['hash'], 0, 12) !== $id; })); });
  rs_json(array('ok' => true));
}
if ($a === 'member_update' || $a === 'member_delete') {
  $post_only(); $need('members'); $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : '');
  $err = adm_edit('users', function(&$d) use ($a, $id, $in, $me) {
    $idx = null; foreach ($d['users'] as $k => $u) if ($u['id'] === $id) $idx = $k; if ($idx === null) return 'Member not found.';
    $before = $d['users'];
    if ($a === 'member_delete') { if ($id === $me['id']) return 'You cannot remove your own account.'; array_splice($d['users'], $idx, 1); }
    else {
      if (isset($in['role'])) { if (!isset(RS_ROLES[$in['role']])) return 'Unknown role.'; $d['users'][$idx]['role'] = $in['role']; }
      if (isset($in['disabled'])) { if ($id === $me['id'] && $in['disabled']) return 'You cannot disable your own account.'; if ($in['disabled']) { $d['users'][$idx]['disabled'] = true; $d['users'][$idx]['pv'] = bin2hex(random_bytes(6)); } else unset($d['users'][$idx]['disabled']); }
    }
    if (adm_owner_count($d['users']) < 1) { $d['users'] = $before; return 'There must always be at least one active owner.'; }
    return null;
  });
  if ($err) adm_fail($err, 409);
  adm_log($me['email'], "$a $id"); rs_json(array('ok' => true));
}
if ($a === 'audit') {
  $need('members'); $f = adm_dir() . '/audit.jsonl'; $lines = is_file($f) ? array_slice(file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -60) : array();
  rs_json(array('ok' => true, 'log' => array_reverse(array_map(function($l) { return json_decode($l, true); }, $lines))));
}

// ---- quotes & invoices ----
if ($a === 'docs') {
  $need('billing'); $store = adm_read('docs'); $s = adm_read('settings'); $list = isset($store['docs']) ? $store['docs'] : array();
  $cust = array(); foreach (array_reverse($list) as $d) { $k = strtolower($d['customer']['name'] . '|' . $d['customer']['email']); if (!isset($cust[$k])) $cust[$k] = $d['customer']; }
  $g = function($k, $def = '') use ($s) { return isset($s[$k]) && $s[$k] !== '' ? $s[$k] : $def; };
  rs_json(array('ok' => true, 'docs' => array_reverse(array_map('doc_out', $list)), 'customers' => array_values($cust), 'tax_rate' => (float)$g('tax_rate', 13),
    'business' => array('name' => $g('business_name', 'Reliable Source Plumbing & Drains Ltd.'), 'address' => $g('address'), 'phone' => $g('phone', '289-233-7221'), 'email' => $g('email'), 'hst' => $g('hst_number')),
    'defaults' => array('notes' => 'Thank you for your business!', 'invoice_terms' => $g('invoice_note', 'Payment is due by the due date.'), 'quote_terms' => $g('quote_note', 'This quote is valid until the date shown. Prices are before any work not listed here.'))));
}
if ($a === 'doc_save') {
  $post_only(); $need('billing');
  $kind = isset($in['kind']) ? $in['kind'] : ''; if (!in_array($kind, array('quote', 'invoice'), true)) adm_fail('Bad request.', 422);
  $c = isset($in['customer']) && is_array($in['customer']) ? $in['customer'] : array(); $cv = function($k, $m) use ($c) { return rs_line(isset($c[$k]) ? $c[$k] : '', $m); };
  $cust = array('name' => $cv('name', 100), 'company' => $cv('company', 100), 'email' => $cv('email', 120), 'phone' => $cv('phone', 30), 'address' => rs_clean(isset($c['address']) ? $c['address'] : '', 300));
  if (strlen($cust['name']) < 2) adm_fail('Add the customer’s name.', 422);
  if ($cust['email'] !== '' && !filter_var($cust['email'], FILTER_VALIDATE_EMAIL)) adm_fail('The customer email does not look right.', 422);
  $items = array();
  foreach (isset($in['items']) && is_array($in['items']) ? array_slice($in['items'], 0, 40) : array() as $i) {
    $name = rs_line(isset($i['name']) ? $i['name'] : '', 120); $desc = rs_clean(isset($i['desc']) ? $i['desc'] : '', 600); $qty = isset($i['qty']) ? (float)$i['qty'] : 0; $price = isset($i['price']) ? (float)$i['price'] : 0;
    if ($name === '' && $desc === '' && !$price) continue;
    if ($name === '' || $qty <= 0 || $qty > 100000 || $price < -10000000 || $price > 10000000) adm_fail('Each line needs a product or service name, a quantity above 0 and a price.', 422);
    $items[] = array('name' => $name, 'desc' => $desc, 'qty' => round($qty, 2), 'price' => doc_money($price), 'taxed' => !isset($i['taxed']) || !empty($i['taxed']));
  }
  if (!$items) adm_fail('Add at least one line.', 422);
  $rate = isset($in['tax_rate']) ? (float)$in['tax_rate'] : 13; if ($rate < 0 || $rate > 30) adm_fail('The tax rate must be between 0 and 30.', 422);
  $isdate = function($v) { return is_string($v) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $v); };
  $date = $isdate(isset($in['date']) ? $in['date'] : '') ? $in['date'] : date('Y-m-d'); $due = $isdate(isset($in['due']) ? $in['due'] : '') ? $in['due'] : '';
  $terms_key = isset($in['payment_terms']) && in_array($in['payment_terms'], array('custom', 'receipt', 'net7', 'net15', 'net30', 'net45', 'net60'), true) ? $in['payment_terms'] : 'custom';
  $sched = array();
  foreach (isset($in['schedule']) && is_array($in['schedule']) ? array_slice($in['schedule'], 0, 6) : array() as $r) { $amt = doc_money(isset($r['amount']) ? $r['amount'] : 0); if ($amt <= 0) continue; $sched[] = array('label' => rs_line(isset($r['label']) ? $r['label'] : '', 60), 'amount' => $amt, 'due' => $isdate(isset($r['due']) ? $r['due'] : '') ? $r['due'] : ''); }
  $fields = array('customer' => $cust, 'title' => rs_line(isset($in['title']) ? $in['title'] : '', 120), 'items' => $items, 'tax_rate' => $rate, 'discount' => max(0, doc_money(isset($in['discount']) ? $in['discount'] : 0)), 'date' => $date, 'due' => $due, 'payment_terms' => $terms_key, 'sales_rep' => rs_line(isset($in['sales_rep']) ? $in['sales_rep'] : '', 60), 'schedule' => $sched, 'notes' => rs_clean(isset($in['notes']) ? $in['notes'] : '', 1500), 'terms' => rs_clean(isset($in['terms']) ? $in['terms'] : '', 1500));
  $tt = rs_doc_totals($fields + array('payments' => array())); if ($tt['total'] < 0) adm_fail('The total cannot be below zero.', 422);
  $ss = 0; foreach ($sched as $r) $ss += $r['amount']; if ($ss > $tt['total'] + 0.004) adm_fail('The payment schedule adds up to more than the total.', 422);
  $id = isset($in['id']) ? preg_replace('/[^a-f0-9]/', '', (string)$in['id']) : ''; $send = !empty($in['send']);
  $res = adm_edit('docs', function(&$d) use ($id, $kind, $fields, $me, $in, $send) {
    if (!isset($d['docs'])) $d['docs'] = array(); if (!isset($d['seq'])) $d['seq'] = array('quote' => 1000, 'invoice' => 1000);
    if ($id) { foreach ($d['docs'] as &$x) if ($x['id'] === $id) { if ($x['kind'] !== $kind) return 'Bad request.'; foreach ($fields as $k => $v) $x[$k] = $v; $x['updated'] = date('c'); if ($send && $x['status'] === 'draft') { $x['status'] = 'sent'; $x['sent_at'] = date('c'); } return $x; } return 'Not found.'; }
    $d['seq'][$kind]++;
    $doc = array('id' => bin2hex(random_bytes(8)), 'kind' => $kind, 'number' => sprintf('%07d', $d['seq'][$kind]), 'status' => $send ? 'sent' : 'draft', 'token' => bin2hex(random_bytes(20)), 'payments' => array(), 'created' => date('c'), 'by' => $me['name'], 'request' => isset($in['request']) ? preg_replace('/[^a-f0-9]/', '', (string)$in['request']) : '') + $fields;
    if ($send) $doc['sent_at'] = date('c');
    $d['docs'][] = $doc; return $doc;
  });
  if (is_string($res)) adm_fail($res, 404);
  adm_log($me['email'], ($id ? 'edited ' : 'created ') . $kind . ' ' . $res['number']); rs_json(array('ok' => true, 'doc' => doc_out($res)));
}
if ($a === 'doc_action') {
  $post_only(); $need('billing');
  $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : ''); $op = isset($in['op']) ? $in['op'] : '';
  $res = adm_edit('docs', function(&$d) use ($id, $op, $in, $me) {
    $idx = null; foreach (isset($d['docs']) ? $d['docs'] : array() as $k => $x) if ($x['id'] === $id) $idx = $k; if ($idx === null) return 'Not found.';
    $x = &$d['docs'][$idx];
    if ($op === 'status') { $ok = $x['kind'] === 'quote' ? array('draft', 'sent', 'accepted', 'declined') : array('draft', 'sent', 'void'); if (!in_array($in['status'], $ok, true)) return 'Bad status.'; $x['status'] = $in['status']; if ($in['status'] === 'sent' && empty($x['sent_at'])) $x['sent_at'] = date('c'); return $x; }
    if ($op === 'payment') {
      if ($x['kind'] !== 'invoice') return 'Payments go on invoices.'; $amt = doc_money(isset($in['amount']) ? $in['amount'] : 0); $t = doc_totals($x);
      if ($amt <= 0 || $amt > $t['balance'] + 0.004) return 'The amount must be above 0 and not more than the balance.';
      $x['payments'][] = array('id' => bin2hex(random_bytes(4)), 'date' => isset($in['date']) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $in['date']) ? $in['date'] : date('Y-m-d'), 'amount' => $amt, 'method' => rs_line(isset($in['method']) ? $in['method'] : '', 30), 'by' => $me['name']);
      if ($x['status'] === 'draft') $x['status'] = 'sent'; return $x;
    }
    if ($op === 'payment_remove') { $pid = isset($in['payment']) ? (string)$in['payment'] : ''; $x['payments'] = array_values(array_filter($x['payments'], function($p) use ($pid) { return $p['id'] !== $pid; })); return $x; }
    if ($op === 'to_invoice') {
      if ($x['kind'] !== 'quote') return 'Only a quote can become an invoice.'; if ($x['status'] === 'invoiced') return 'This quote already has an invoice.'; $d['seq']['invoice']++; $x['status'] = 'invoiced'; $x['invoice'] = sprintf('%07d', $d['seq']['invoice']);
      $new = $x; $new['id'] = bin2hex(random_bytes(8)); $new['kind'] = 'invoice'; $new['number'] = sprintf('%07d', $d['seq']['invoice']); unset($new['invoice'], $new['viewed'], $new['sent_at']); $new['status'] = 'draft'; $new['token'] = bin2hex(random_bytes(20)); $new['payments'] = array(); $new['date'] = date('Y-m-d'); $new['due'] = date('Y-m-d', time() + 30 * 86400); $new['payment_terms'] = 'net30'; $new['from_quote'] = $x['number']; $new['created'] = date('c'); $new['by'] = $me['name']; $new['terms'] = '';
      $d['docs'][] = $new; return $new;
    }
    if ($op === 'duplicate') {
      $d['seq'][$x['kind']]++; $new = $x; $new['id'] = bin2hex(random_bytes(8)); $new['number'] = sprintf('%07d', $d['seq'][$x['kind']]); $new['status'] = 'draft'; $new['token'] = bin2hex(random_bytes(20)); $new['payments'] = array(); $new['date'] = date('Y-m-d'); $new['created'] = date('c'); $new['by'] = $me['name'];
      unset($new['invoice'], $new['viewed'], $new['sent_at'], $new['from_quote']); $d['docs'][] = $new; return $new;
    }
    if ($op === 'delete') { if ($x['kind'] === 'invoice' && !empty($x['payments'])) return 'This invoice has payments. Mark it void instead.'; $gone = $x; unset($x); array_splice($d['docs'], $idx, 1); $gone['deleted'] = true; return $gone; }
    return 'Unknown action.';
  });
  if (is_string($res)) adm_fail($res, 409);
  adm_log($me['email'], "$op " . $res['number']); rs_json(array('ok' => true, 'doc' => empty($res['deleted']) ? doc_out($res) : null));
}

// ---- website editor ----
$ed_page = function($path) { $b = ed_base(); if (!is_string($path) || !isset($b['pages'][$path])) adm_fail('Unknown page.', 404); return $b['pages'][$path]; };
$ed_write = function($path, $fn, $logrow) use ($me) {
  $res = adm_edit('edits', function(&$e) use ($path, $fn, $logrow, $me) {
    $e += array('pages' => array(), 'log' => array(), 'applied' => ''); if (!isset($e['pages'][$path])) $e['pages'][$path] = array();
    $prev = $e['pages'][$path]; $groups = array('text' => array(), 'img' => array(), 'href' => array(), 'hidden' => array(), 'extra' => array());
    $o = $e['pages'][$path] + $groups; $fn($o);
    foreach (array_keys($groups) as $gk) if (!$o[$gk]) unset($o[$gk]);
    if (!ed_apply($path, $o + $groups)) return 'The page file could not be written.';
    if ($o) $e['pages'][$path] = $o; else unset($e['pages'][$path]);
    $b = ed_base(); $e['applied'] = $b['build'];
    if ($logrow) { array_unshift($e['log'], $logrow + array('time' => date('c'), 'by' => $me['name'], 'page' => $path, 'prev' => $prev)); $e['log'] = array_slice($e['log'], 0, 30); }
    return null;
  });
  if ($res) adm_fail($res, 500);
};
if ($a === 'ed_pages') {
  $need('editor'); $b = ed_base(); $e = ed_edits(); $out = array();
  foreach ($b['pages'] as $path => $pg) { $o = isset($e['pages'][$path]) ? $e['pages'][$path] : array(); $out[] = array('path' => $path, 'title' => isset($o['title']) ? $o['title'] : $pg['title'], 'changes' => count(isset($o['text']) ? $o['text'] : array()) + count(isset($o['img']) ? $o['img'] : array()) + count(isset($o['href']) ? $o['href'] : array()) + count(isset($o['hidden']) ? $o['hidden'] : array()) + count(isset($o['extra']) ? $o['extra'] : array()) + (isset($o['title']) ? 1 : 0) + (isset($o['desc']) ? 1 : 0)); }
  $log = array(); foreach (array_slice($e['log'], 0, 12) as $r) { unset($r['prev']); if (isset($r['new'])) $r['new'] = mb_substr(strip_tags((string)$r['new']), 0, 90); $log[] = $r; }
  rs_json(array('ok' => true, 'pages' => $out, 'log' => $log));
}
if ($a === 'ed_page') {
  $need('editor'); $path = isset($_GET['path']) ? (string)$_GET['path'] : ''; $pg = $ed_page($path); $e = ed_edits(); $o = isset($e['pages'][$path]) ? $e['pages'][$path] : array();
  $text = array(); foreach ($pg['text'] as $k => $v) { $text[$k] = array('html' => isset($o['text'][$k]) ? $o['text'][$k] : $v, 'changed' => isset($o['text'][$k]) || isset($o['href'][$k]), 'tag' => isset($pg['tag'][$k]) ? $pg['tag'][$k] : 'p', 'hidden' => !empty($o['hidden'][$k]), 'extra' => isset($o['extra'][$k]) ? $o['extra'][$k] : array()); if (isset($pg['link'][$k])) $text[$k]['href'] = isset($o['href'][$k]) ? $o['href'][$k] : $pg['link'][$k]; }
  $img = array(); foreach ($pg['img'] as $k => $v) $img[$k] = (isset($o['img'][$k]) ? $o['img'][$k] + $v : $v) + array('changed' => isset($o['img'][$k]));
  rs_json(array('ok' => true, 'text' => $text, 'img' => $img, 'title' => isset($o['title']) ? $o['title'] : $pg['title'], 'desc' => isset($o['desc']) ? $o['desc'] : $pg['desc'], 'title_changed' => isset($o['title']), 'desc_changed' => isset($o['desc'])));
}
if ($a === 'ed_save') {
  $post_only(); $need('editor'); $path = isset($in['path']) ? $in['path'] : ''; $pg = $ed_page($path); $type = isset($in['type']) ? $in['type'] : ''; $key = isset($in['key']) ? (string)$in['key'] : ''; $reset = !empty($in['reset']);
  $val = isset($in['value']) ? (string)$in['value'] : '';
  if ($type === 'text') {
    if (!isset($pg['text'][$key])) adm_fail('That text is not on this page any more. Reload the editor.', 404);
    $new = $reset ? $pg['text'][$key] : ed_clean_html($val); if (!$reset && trim(strip_tags($new)) === '') adm_fail('The text cannot be empty.', 422);
    $href = null; if (isset($pg['link'][$key])) { $href = $reset ? $pg['link'][$key] : (isset($in['href']) ? trim((string)$in['href']) : $pg['link'][$key]); if (!ed_url_ok($href)) adm_fail('A link starts with https://, /, tel: or mailto:', 422); }
    $ed_write($path, function(&$o) use ($key, $new, $pg, $href) { if ($new === $pg['text'][$key]) unset($o['text'][$key]); else $o['text'][$key] = $new; if ($href !== null) { if ($href === $pg['link'][$key]) unset($o['href'][$key]); else $o['href'][$key] = $href; } }, array('type' => 'text', 'key' => $key, 'new' => $new));
    rs_json(array('ok' => true, 'html' => $new));
  }
  if ($type === 'hide') {
    if (!isset($pg['text'][$key])) adm_fail('That item is not on this page any more. Reload the editor.', 404); $on = !empty($in['hidden']);
    if ($on && isset($pg['tag'][$key]) && $pg['tag'][$key] === 'h1') adm_fail('The main heading cannot be hidden. Every page needs one for Google.', 422);
    $ed_write($path, function(&$o) use ($key, $on) { if ($on) $o['hidden'][$key] = true; else unset($o['hidden'][$key]); }, array('type' => 'hide', 'key' => $key, 'new' => $on ? 'hidden' : 'shown again'));
    rs_json(array('ok' => true));
  }
  if ($type === 'extra') {
    if (!isset($pg['text'][$key])) adm_fail('That item is not on this page any more. Reload the editor.', 404);
    $base_tag = isset($pg['tag'][$key]) ? $pg['tag'][$key] : 'p'; $op = isset($in['op']) ? $in['op'] : ''; $xid = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : '');
    $tag = $base_tag === 'li' ? 'li' : (isset($in['tag']) && in_array($in['tag'], array('p', 'h2', 'h3'), true) ? $in['tag'] : 'p');
    if (in_array($base_tag, array('a', 'td', 'th', 'dt', 'dd', 'summary', 'figcaption'), true)) adm_fail('A block cannot be added after this kind of item.', 422);
    $new = $op === 'del' ? '' : ed_clean_html($val); if ($op !== 'del' && trim(strip_tags($new)) === '') adm_fail('The text cannot be empty.', 422);
    $newid = bin2hex(random_bytes(4)); $err = null;
    $ed_write($path, function(&$o) use ($key, $op, $xid, $tag, $new, $newid, &$err) {
      $list = isset($o['extra'][$key]) ? $o['extra'][$key] : array();
      if ($op === 'add') { if (count($list) >= 12) { $err = 'That is a lot of added blocks in one spot. Ask your web designer to restructure this section.'; return; } $list[] = array('id' => $newid, 'tag' => $tag, 'html' => $new); }
      elseif ($op === 'save') { foreach ($list as &$x) if ($x['id'] === $xid) $x['html'] = $new; unset($x); }
      elseif ($op === 'del') $list = array_values(array_filter($list, function($x) use ($xid) { return $x['id'] !== $xid; }));
      if ($list) $o['extra'][$key] = $list; else unset($o['extra'][$key]);
    }, array('type' => 'extra', 'key' => $key, 'new' => $op === 'del' ? 'removed an added block' : $new));
    if ($err) adm_fail($err, 422);
    rs_json(array('ok' => true, 'id' => $op === 'add' ? $newid : $xid));
  }
  if ($type === 'title' || $type === 'desc') {
    $max = $type === 'title' ? 120 : 320; $new = $reset ? $pg[$type] : rs_line($val, $max); if (strlen($new) < 5) adm_fail('That is too short.', 422);
    $ed_write($path, function(&$o) use ($type, $new, $pg) { if ($new === $pg[$type]) unset($o[$type]); else $o[$type] = $new; }, array('type' => $type, 'key' => '', 'new' => $new));
    rs_json(array('ok' => true, 'value' => $new));
  }
  if ($type === 'img') {
    if (!isset($pg['img'][$key])) adm_fail('That picture is not on this page any more. Reload the editor.', 404);
    $alt = rs_line($val, 200);
    $ed_write($path, function(&$o) use ($key, $alt, $pg, $reset) { if ($reset) { unset($o['img'][$key]); return; } $cur = isset($o['img'][$key]) ? $o['img'][$key] : array(); $cur['alt'] = $alt; if ($cur == array('alt' => $pg['img'][$key]['alt'])) unset($o['img'][$key]); else $o['img'][$key] = $cur; }, array('type' => 'img', 'key' => $key, 'new' => $reset ? 'original picture' : 'description: ' . $alt));
    rs_json(array('ok' => true));
  }
  adm_fail('Bad request.', 422);
}
if ($a === 'ed_undo') {
  $post_only(); $need('editor');
  $res = adm_edit('edits', function(&$e) {
    $e += array('pages' => array(), 'log' => array(), 'applied' => ''); if (!$e['log']) return 'There is nothing to undo.';
    $row = $e['log'][0]; $path = $row['page']; $b = ed_base(); if (!isset($b['pages'][$path]) || !array_key_exists('prev', $row)) return 'That change cannot be undone any more.';
    $prev = is_array($row['prev']) ? $row['prev'] : array(); $groups = array('text' => array(), 'img' => array(), 'href' => array(), 'hidden' => array(), 'extra' => array());
    if (!ed_apply($path, $prev + $groups)) return 'The page file could not be written.';
    if ($prev) $e['pages'][$path] = $prev; else unset($e['pages'][$path]);
    array_shift($e['log']); return array('page' => $path);
  });
  if (is_string($res)) adm_fail($res, 409);
  adm_log($me['email'], 'website editor: undo on ' . $res['page']); rs_json(array('ok' => true, 'page' => $res['page']));
}
if ($a === 'ed_image') {
  $post_only(); $need('editor'); $path = isset($_POST['path']) ? (string)$_POST['path'] : ''; $pg = $ed_page($path); $key = isset($_POST['key']) ? (string)$_POST['key'] : '';
  if (!isset($pg['img'][$key])) adm_fail('That picture is not on this page any more. Reload the editor.', 404);
  if (!rs_rate('ed-image', 40, 3600)) adm_fail('Too many uploads. Try again later.', 429);
  $r = ed_store_image(isset($_FILES['file']) ? $_FILES['file'] : array()); if (is_string($r)) adm_fail($r, 422);
  $ed_write($path, function(&$o) use ($key, $r, $pg) { $cur = isset($o['img'][$key]) ? $o['img'][$key] : array(); $o['img'][$key] = $r + $cur; }, array('type' => 'img', 'key' => $key, 'new' => 'new picture'));
  rs_json(array('ok' => true, 'img' => $r));
}

// ---- website members (customer accounts) and promotions ----
if ($a === 'customers') {
  $need('billing'); $f = adm_dir() . '/customers.json'; $j = is_file($f) ? json_decode(file_get_contents($f), true) : null; $out = array();
  foreach (is_array($j) && isset($j['customers']) ? array_reverse($j['customers']) : array() as $c) $out[] = array('id' => $c['id'], 'name' => $c['name'], 'email' => $c['email'], 'phone' => $c['phone'], 'verified' => !empty($c['verified']), 'marketing' => !empty($c['marketing']), 'disabled' => !empty($c['disabled']), 'created' => $c['created'], 'last_login' => isset($c['last_login']) ? $c['last_login'] : null);
  rs_json(array('ok' => true, 'customers' => $out));
}
if ($a === 'customer_update') {
  $post_only(); $need('billing'); $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : ''); $op = isset($in['op']) ? $in['op'] : '';
  if (!in_array($op, array('verify', 'disable', 'enable', 'delete'), true)) adm_fail('Bad request.', 422);
  adm_edit('customers', function(&$d) use ($id, $op) { if (!isset($d['customers'])) $d['customers'] = array(); foreach ($d['customers'] as $k => &$c) if ($c['id'] === $id) { if ($op === 'delete') { unset($d['customers'][$k]); } elseif ($op === 'verify') { $c['verified'] = true; unset($c['code'], $c['code_exp'], $c['code_tries']); } else { if ($op === 'disable') $c['disabled'] = true; else unset($c['disabled']); $c['pv'] = bin2hex(random_bytes(6)); } } unset($c); $d['customers'] = array_values($d['customers']); });
  adm_log($me['email'], "website member $id $op"); rs_json(array('ok' => true));
}
if ($a === 'promos' && !$post) { $need('billing'); rs_json(array('ok' => true, 'promos' => array_values(adm_read('promos')))); }
if ($a === 'promos') {
  $post_only(); $need('billing'); $op = isset($in['op']) ? $in['op'] : 'save'; $id = preg_replace('/[^a-f0-9]/', '', isset($in['id']) ? (string)$in['id'] : '');
  $isdate = function($v) { return is_string($v) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $v) ? $v : ''; };
  $row = array('id' => $id ? $id : bin2hex(random_bytes(6)), 'title' => rs_line(isset($in['title']) ? $in['title'] : '', 100), 'text' => rs_clean(isset($in['text']) ? $in['text'] : '', 800), 'code' => rs_line(isset($in['code']) ? $in['code'] : '', 30), 'starts' => $isdate(isset($in['starts']) ? $in['starts'] : ''), 'ends' => $isdate(isset($in['ends']) ? $in['ends'] : ''), 'active' => !empty($in['active']));
  if ($op !== 'delete' && strlen($row['title']) < 3) adm_fail('Give the promotion a title.', 422);
  adm_edit('promos', function(&$d) use ($op, $id, $row) { $d = array_values($d); foreach ($d as $k => $p) if ($p['id'] === $id) { if ($op === 'delete') unset($d[$k]); else $d[$k] = $row; $d = array_values($d); return; } if ($op !== 'delete' && count($d) < 50) array_unshift($d, $row); });
  adm_log($me['email'], 'promotion ' . ($op === 'delete' ? 'removed' : 'saved: ' . $row['title'])); rs_json(array('ok' => true));
}

// ---- monthly SEO report ----
function rep_month_stats($ym) {
  $f = rs_data('stats') . "/$ym.json"; $j = is_file($f) ? json_decode(file_get_contents($f), true) : array(); if (!is_array($j)) $j = array();
  $o = array('views' => 0, 'days' => 0, 'pages' => array(), 'refs' => array(), 'dev' => array(), 'search' => 0, 'daily' => array());
  foreach ($j as $day => $d) { if (substr($day, 0, 7) !== $ym) continue; $o['views'] += (int)$d['views']; $o['days']++; $o['daily'][$day] = (int)$d['views'];
    foreach (array('pages', 'refs', 'dev') as $k) foreach (isset($d[$k]) ? $d[$k] : array() as $n => $v) $o[$k][$n] = (isset($o[$k][$n]) ? $o[$k][$n] : 0) + $v; }
  foreach ($o['refs'] as $n => $v) if (preg_match('/(^|\.)(google|bing|duckduckgo|yahoo|ecosia|brave)\./', $n)) $o['search'] += $v;
  arsort($o['pages']); arsort($o['refs']); arsort($o['dev']); ksort($o['daily']); $o['pages'] = array_slice($o['pages'], 0, 10, true); $o['refs'] = array_slice($o['refs'], 0, 8, true);
  return $o;
}
function rep_month_leads($ym) {
  $o = array('requests' => 0, 'contact' => 0, 'estimate' => 0, 'quotes' => 0, 'invoices' => 0, 'members' => 0);
  $f = rs_data() . '/requests.jsonl';
  foreach (is_file($f) ? file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) : array() as $line) { $r = json_decode($line, true); if (is_array($r) && substr((string)$r['time'], 0, 7) === $ym) { $o['requests']++; $o[isset($r['type']) && $r['type'] === 'estimate' ? 'estimate' : 'contact']++; } }
  $d = adm_read('docs'); foreach (isset($d['docs']) ? $d['docs'] : array() as $x) if (substr($x['date'], 0, 7) === $ym && $x['status'] !== 'draft') $o[$x['kind'] === 'quote' ? 'quotes' : 'invoices']++;
  $c = adm_read('customers'); foreach (isset($c['customers']) ? $c['customers'] : array() as $x) if (substr($x['created'], 0, 7) === $ym) $o['members']++;
  return $o;
}
function rep_collect($ym) {
  $prev = date('Y-m', strtotime($ym . '-01 -1 month')); $b = ed_base();
  return array('month' => $ym, 'prev_month' => $prev, 'stats' => rep_month_stats($ym), 'prev_stats' => rep_month_stats($prev), 'leads' => rep_month_leads($ym), 'prev_leads' => rep_month_leads($prev), 'pages_live' => count($b['pages']));
}
if ($a === 'report' && !$post) {
  $need('stats'); $ym = isset($_GET['month']) && preg_match('/^\d{4}-(0[1-9]|1[0-2])$/', $_GET['month']) ? $_GET['month'] : date('Y-m'); $all = adm_read('reports');
  $saved = isset($all[$ym]) ? $all[$ym] : null; $months = array_keys($all); rsort($months);
  rs_json(array('ok' => true, 'auto' => rep_collect($ym), 'saved' => $saved, 'months' => $months, 'link' => $saved ? adm_base() . '/api/report.php?t=' . $saved['token'] : null));
}
if ($a === 'report') {
  $post_only(); $need('stats'); $ym = isset($in['month']) && preg_match('/^\d{4}-(0[1-9]|1[0-2])$/', $in['month']) ? $in['month'] : ''; if (!$ym) adm_fail('Pick a month.', 422);
  $num = function($k, $max = 100000000) use ($in) { return isset($in[$k]) && $in[$k] !== '' && is_numeric($in[$k]) ? max(0, min($max, (float)$in[$k])) : null; };
  $row = array('gsc_clicks' => $num('gsc_clicks'), 'gsc_impressions' => $num('gsc_impressions'), 'gsc_position' => $num('gsc_position', 200), 'gbp_views' => $num('gbp_views'), 'gbp_calls' => $num('gbp_calls'), 'gbp_directions' => $num('gbp_directions'), 'reviews' => $num('reviews'), 'rating' => $num('rating', 5), 'pages_indexed' => $num('pages_indexed'),
    'queries' => rs_clean(isset($in['queries']) ? $in['queries'] : '', 3000), 'work' => rs_clean(isset($in['work']) ? $in['work'] : '', 4000), 'plan' => rs_clean(isset($in['plan']) ? $in['plan'] : '', 3000), 'summary' => rs_clean(isset($in['summary']) ? $in['summary'] : '', 2000), 'audit' => null, 'saved' => date('c'), 'by' => $me['name']);
  if (isset($in['audit']) && is_array($in['audit'])) { $au = $in['audit']; $issues = array(); foreach (isset($au['issues']) && is_array($au['issues']) ? array_slice($au['issues'], 0, 40) : array() as $i) $issues[] = array('page' => rs_line(isset($i['page']) ? $i['page'] : '', 160), 'issue' => rs_line(isset($i['issue']) ? $i['issue'] : '', 200));
    $row['audit'] = array('pages' => (int)(isset($au['pages']) ? $au['pages'] : 0), 'ok' => (int)(isset($au['ok']) ? $au['ok'] : 0), 'issues' => $issues, 'at' => date('c')); }
  $row['frozen'] = rep_collect($ym); // the numbers as they stood when the report was saved
  $tok = adm_edit('reports', function(&$d) use ($ym, &$row) { $row['token'] = isset($d[$ym]['token']) ? $d[$ym]['token'] : bin2hex(random_bytes(20)); if ($row['audit'] === null && isset($d[$ym]['audit'])) $row['audit'] = $d[$ym]['audit']; $d[$ym] = $row; return $row['token']; });
  adm_log($me['email'], "SEO report saved for $ym"); rs_json(array('ok' => true, 'link' => adm_base() . '/api/report.php?t=' . $tok));
}
adm_fail('Unknown action.', 404);

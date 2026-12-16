<?php
require __DIR__ . '/lib.php'; $cfg = rs_settings(require __DIR__ . '/config.php');
$post = isset($_GET['post']) ? $_GET['post'] : '';
$in = array();
if ($_SERVER['REQUEST_METHOD'] === 'POST') { $in = rs_body(); $post = isset($in['post']) ? $in['post'] : ''; }
if (!in_array($post, $cfg['posts'], true)) rs_json(array('ok' => false, 'error' => 'Unknown post.'), 404);
$file = rs_data('comments') . "/$post.json";
$read = function() use ($file) { $j = is_file($file) ? json_decode(file_get_contents($file), true) : array(); return is_array($j) ? $j : array(); };

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
  $out = array(); foreach ($read() as $c) { if (empty($c['hidden'])) $out[] = array('name' => $c['name'], 'text' => $c['text'], 'time' => $c['time']); }
  rs_json(array('ok' => true, 'comments' => $out));
}
if (!$cfg['comments_open'] || !rs_same_origin()) rs_json(array('ok' => false, 'error' => 'Comments are closed.'), 403);
if (!empty($in['website']) || (isset($in['t']) && (int)$in['t'] < 3000)) rs_json(array('ok' => true)); // bots: pretend success
$name = rs_line(isset($in['name']) ? $in['name'] : '', 60); $text = rs_clean(isset($in['text']) ? $in['text'] : '', 1500); $email = rs_line(isset($in['email']) ? $in['email'] : '', 120);
if (strlen($name) < 2 || strlen($text) < 5) rs_json(array('ok' => false, 'error' => 'Please add your name and a comment.'), 422);
if (preg_match('~https?://|www\.|\.(com|ca|net|org|ru|xyz)\b~i', $name . ' ' . $text)) rs_json(array('ok' => false, 'error' => 'Links are not allowed in comments.'), 422);
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) rs_json(array('ok' => false, 'error' => 'That email address does not look right.'), 422);
if (!rs_rate('comment', 3, 600)) rs_json(array('ok' => false, 'error' => 'Too many comments in a short time. Please try again later.'), 429);
$h = fopen($file, 'c+'); flock($h, LOCK_EX); $all = json_decode(stream_get_contents($h), true); if (!is_array($all)) $all = array();
$all[] = array('id' => bin2hex(random_bytes(6)), 'name' => $name, 'text' => $text, 'email' => $email, 'time' => time());
ftruncate($h, 0); rewind($h); fwrite($h, json_encode($all, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); flock($h, LOCK_UN); fclose($h);
if ($cfg['notify_email'] && $cfg['from_email']) @mail($cfg['notify_email'], "New blog comment on $post", "$name wrote:\n\n$text", 'From: ' . $cfg['from_email']);
rs_json(array('ok' => true));

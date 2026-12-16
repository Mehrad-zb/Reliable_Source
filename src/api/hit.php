<?php
// Anonymous page-view counter for the admin dashboard. No cookies, no IP addresses stored.
require __DIR__ . '/lib.php';
require __DIR__ . '/editor.php';
ed_sync(); // puts saved website-editor changes back if the site files were just updated
if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !rs_same_origin()) rs_json(array('ok' => false), 405);
$ua = isset($_SERVER['HTTP_USER_AGENT']) ? $_SERVER['HTTP_USER_AGENT'] : '';
if ($ua === '' || preg_match('/bot|crawl|spider|slurp|preview|monitor|headless|lighthouse|curl|wget|python|scrapy/i', $ua)) rs_json(array('ok' => true));
if (!rs_rate('hit', 120, 600)) rs_json(array('ok' => true));
$in = rs_body();
$p = isset($in['p']) ? (string)$in['p'] : '/';
if (!preg_match('~^/[a-z0-9\-/]{0,120}$~', $p) || preg_match('~^/(admin|api|data)(/|$)~', $p)) rs_json(array('ok' => true));
$r = isset($in['r']) ? strtolower((string)parse_url((string)$in['r'], PHP_URL_HOST)) : '';
$self = strtolower(preg_replace('/:\d+$/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : ''));
$r = preg_replace('/^www\./', '', $r);
if ($r === '' || $r === preg_replace('/^www\./', '', $self)) $r = $r === '' ? 'Direct' : '';
elseif (!preg_match('/^[a-z0-9.\-]{3,80}$/', $r)) $r = '';
$dev = preg_match('/ipad|tablet/i', $ua) ? 'Tablet' : (preg_match('/mobi|iphone|android/i', $ua) ? 'Phone' : 'Computer');
$day = date('Y-m-d'); $f = rs_data('stats') . '/' . substr($day, 0, 7) . '.json';
$h = fopen($f, 'c+'); if (!$h) rs_json(array('ok' => true)); flock($h, LOCK_EX);
$all = json_decode(stream_get_contents($h), true); if (!is_array($all)) $all = array();
if (!isset($all[$day])) $all[$day] = array('views' => 0, 'pages' => array(), 'refs' => array(), 'dev' => array());
$d = &$all[$day]; $d['views']++;
if (isset($d['pages'][$p]) || count($d['pages']) < 200) $d['pages'][$p] = (isset($d['pages'][$p]) ? $d['pages'][$p] : 0) + 1;
if ($r !== '' && (isset($d['refs'][$r]) || count($d['refs']) < 100)) $d['refs'][$r] = (isset($d['refs'][$r]) ? $d['refs'][$r] : 0) + 1;
$d['dev'][$dev] = (isset($d['dev'][$dev]) ? $d['dev'][$dev] : 0) + 1;
ftruncate($h, 0); rewind($h); fwrite($h, json_encode($all)); flock($h, LOCK_UN); fclose($h);
rs_json(array('ok' => true));
